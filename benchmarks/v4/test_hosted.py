import sys
import contextlib
import csv
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import hosted
from review import KEY


class HostedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)/'results with spaces'
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.stack.enter_context(patch.dict(os.environ, OPENAI_API_KEY='fixture'))
        self.stack.enter_context(patch('hosted.shutil.which',return_value='claude'))
        self.send = self.stack.enter_context(patch('hosted.request'))

    def test_claude_order_resume_and_invalid(self):
        good = json.dumps(dict(result=json.dumps(KEY),modelUsage={'fixture':{}},total_cost_usd=0.1))
        self.send.side_effect = [good,json.dumps(dict(result='invalid'))]+[good]*4
        args = ('claude','fixture',self.folder)
        hosted.launch(*args)
        self.send.assert_not_called()
        hosted.launch(*args,execute=True,first=True)
        self.assertEqual(self.send.call_count,1)
        hosted.launch(*args,execute=True)
        hosted.launch(*args,execute=True)
        prompts = [call.args[2] for call in self.send.call_args_list]
        self.assertEqual(prompts,[(self.folder/(x[0]+'.txt')).read_text(encoding='utf-8')
                                  for x in ('A1','B1','B2','A2','A3','B3')])
        with (self.folder/'comparison.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r['status'] for r in rows],['complete','invalid']+['complete']*4)
        self.assertEqual(rows[0]['strict'],'25')
        with self.assertRaises(SystemExit):
            hosted.launch('claude','changed',self.folder,True)
        (self.folder/'A.txt').write_text('changed')
        with self.assertRaises(SystemExit):
            hosted.launch(*args,execute=True)

    def test_openai_response(self):
        self.send.return_value = json.dumps(dict(status='completed',model='sample',output=[
            dict(type='reasoning'),dict(type='message',role='assistant',
            content=[dict(type='output_text',text=json.dumps(KEY))])],
            usage={'output_tokens':90}))
        hosted.launch('openai','sample',self.folder,True)
        self.assertEqual(self.send.call_count,6)
        self.assertEqual(hosted.read(self.folder/'B3.score.json')['strict_pass'],25)
        self.assertIn('unknown',(self.folder/'report.md').read_text(encoding='utf-8'))

    def test_no_retry_after_transport_failure(self):
        self.send.side_effect = TimeoutError()
        args = ('openai','sample',self.folder,True)
        with self.assertRaises(TimeoutError):
            hosted.launch(*args)
        with self.assertRaises(SystemExit):
            hosted.launch(*args)
        self.send.assert_called_once()

    def test_reject_incomplete_or_refused(self):
        for raw in [dict(status='incomplete'),dict(status='completed',output=[
                dict(role='assistant',type='message',content=[dict(type='refusal')])])]:
            with self.assertRaises(ValueError):
                hosted.extract('openai',raw)


class CodexTests(unittest.TestCase):
    def test_api_auth_blocked(self):
        with patch('hosted.shutil.which',return_value='codex'), patch('hosted.subprocess.run') as cli:
            cli.return_value = hosted.subprocess.CompletedProcess([],0,'','Logged in using an API key')
            with self.assertRaises(SystemExit):
                hosted.check_chatgpt()
            self.assertEqual(cli.call_count,1)

    def test_subscription_and_no_key_inheritance(self):
        events = [dict(type='thread.started'),
                  dict(type='item.completed', item=dict(type='agent_message',text='intermediate')),
                  dict(type='item.completed', item=dict(type='agent_message',text=json.dumps(KEY))),
                  dict(type='turn.completed', usage=dict(input_tokens=42,output_tokens=28))]
        with patch.dict(os.environ,OPENAI_API_KEY='fake',CODEX_API_KEY='fake'), \
             patch('hosted.shutil.which',return_value='codex'),patch('hosted.subprocess.run') as cli:
            cli.side_effect = [hosted.subprocess.CompletedProcess([],0,'','Logged in using ChatGPT'),
                               hosted.subprocess.CompletedProcess([],0,'\n'.join(map(json.dumps,events)),'')]
            hosted.check_chatgpt()
            raw = json.loads(hosted.request('codex','test-model','example'))
            text,resolved,cost = hosted.extract('codex',raw)
            self.assertEqual(json.loads(text),KEY)
            self.assertEqual(raw['usage']['input_tokens'],42)
            self.assertIsNone(resolved)
            self.assertIsNone(cost)
            for call in cli.call_args_list:
                for key in ('OPENAI_API_KEY','CODEX_API_KEY'):
                    self.assertNotIn(key,call.kwargs['env'])
            self.assertIn('forced_login_method="chatgpt"',cli.call_args.args[0])
            self.assertEqual(cli.call_args.kwargs['input'],'example')

    def test_exclude_actions_and_failures(self):
        for event in [dict(type='turn.failed'),dict(type='item.started',item=dict(type='command_execution'))]:
            with self.assertRaises(ValueError):
                hosted.extract('codex',dict(events=[event,dict(type='turn.completed')]))


class ReasoningEffortTests(unittest.TestCase):
    def test_six_high_calls_and_locked_resume(self):
        events = [dict(type='item.completed', item=dict(type='agent_message',text=json.dumps(KEY))),
                  dict(type='turn.completed', usage=dict(input_tokens=42,output_tokens=28))]
        reply = hosted.subprocess.CompletedProcess([],0,'\n'.join(map(json.dumps,events)),'')
        real_run = hosted.subprocess.run
        sent = []

        def intercept(cmd, **kwargs):
            if cmd[0] != 'fake-codex':
                return real_run(cmd, **kwargs)
            if cmd[1]=='login':
                return hosted.subprocess.CompletedProcess([],0,'','Logged in using ChatGPT')
            sent.append(cmd)
            return reply

        with tempfile.TemporaryDirectory() as tmp, patch('hosted.shutil.which',return_value='fake-codex'), \
             patch('hosted.subprocess.run',side_effect=intercept), contextlib.redirect_stdout(io.StringIO()):
            folder = Path(tmp)/'sol'
            args = ('codex','gpt-6.2-sol',folder)
            hosted.launch(*args,effort='high')
            self.assertFalse(sent)
            hosted.launch(*args,execute=True,first=True,effort='high')
            for other in (None,'medium'):
                with self.assertRaises(SystemExit):
                    hosted.launch(*args,execute=True,effort=other)
            self.assertEqual(len(sent),1)
            hosted.launch(*args,execute=True,effort='high')
            self.assertEqual(len(sent),6)
            for cmd in sent:
                self.assertEqual(cmd[-3:],['-c','model_reasoning_effort="high"','-'])
            for filename in ('manifest.json','A1.meta.json','B3.meta.json'):
                self.assertEqual(hosted.read(folder/filename)['requested_effort'],'high')
            with (folder/'comparison.csv').open() as f:
                self.assertEqual([r['requested_effort'] for r in csv.DictReader(f)],['high']*6)
            self.assertIn('requested effort high',(folder/'report.md').read_text(encoding='utf-8'))

    def test_no_silent_effort_on_other_providers(self):
        for provider in ('claude','openai'):
            with self.assertRaises(SystemExit):
                hosted.launch(provider,'example',Path('unused'),effort='high')

    def test_cli_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'dry run'
            hosted.subprocess.run([sys.executable,str(hosted.HERE/'hosted.py'),
                                   'codex','gpt-6.2-sol',str(out),'--effort','high'],check=True)
            self.assertEqual(hosted.read(out/'manifest.json')['requested_effort'],'high')
            self.assertFalse((out/'A1.started.json').exists())
