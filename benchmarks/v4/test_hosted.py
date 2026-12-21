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
