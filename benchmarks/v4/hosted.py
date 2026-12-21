"""One-command V4 hosted evaluation. No model requests without --execute."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import tempfile
import time
import urllib.request

from experiment import ORDER, collect, prepare

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(obj, stream, indent=2, ensure_ascii=False)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def revision():
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=HERE,
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return 'unknown'


def codex_command():
    exe = shutil.which('codex')
    if not exe:
        raise SystemExit('Install Codex CLI, run codex login and choose ChatGPT.')
    env = os.environ.copy()
    for key in ('OPENAI_API_KEY', 'CODEX_API_KEY', 'OPENAI_BASE_URL',
                'OPENAI_API_BASE', 'OPENAI_ACCESS_TOKEN', 'CODEX_ACCESS_TOKEN'):
        env.pop(key, None)
    return exe, env


def check_chatgpt():
    exe, env = codex_command()
    with tempfile.TemporaryDirectory() as work:
        status = subprocess.run([exe, 'login', 'status'], cwd=work, env=env,
                                capture_output=True, encoding='utf-8', timeout=30)
    text = (status.stdout + '\n' + status.stderr).lower()
    if (status.returncode or not re.search(r'logged in (using|with) chatgpt\b', text)
            or re.search(r'api[ _-]?key|access token', text)):
        raise SystemExit('ChatGPT sign-in unconfirmed. Check codex login status. No run started.')


def codex_request(model, prompt, effort=None):
    exe, env = codex_command()
    with tempfile.TemporaryDirectory() as work:
        command = [exe, 'exec', '--model', model, '--json', '--ephemeral',
                   '--ignore-user-config', '--skip-git-repo-check', '--sandbox', 'read-only',
                   '--disable', 'shell_tool', '--disable', 'unified_exec',
                   '-c', 'forced_login_method="chatgpt"', '-c', 'web_search="disabled"', '-']
        if effort:
            command[-1:-1] = ['-c', f'model_reasoning_effort="{effort}"']
        proc = subprocess.run(command, cwd=work, env=env, input=prompt, timeout=1200,
                              capture_output=True, encoding='utf-8')
    if proc.returncode:
        raise RuntimeError(f'Codex exited {proc.returncode}. Check version, model, login and usage limits.')
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    return json.dumps({'events': events, 'usage': next(
        (e.get('usage') for e in events if e.get('type') == 'turn.completed'), {})})


def codex_answer(raw):
    events = raw['events']
    completed = [e for e in events if e.get('type') == 'turn.completed']
    if len(completed) != 1 or any(e.get('type') in ('error','turn.failed') for e in events):
        raise ValueError('Expected a single successful Codex turn. Inspect the event log.')
    messages = []
    for event in events:
        if not event.get('type','').startswith('item.'):
            continue
        item = event['item']
        if item['type'] not in ('agent_message','reasoning'):
            raise ValueError('Unexpected Codex action. Exclude this attempt and inspect the event log.')
        if event['type'] == 'item.completed' and item['type'] == 'agent_message':
            messages.append(item['text'])
    if not messages:
        raise ValueError('No final Codex answer.')
    return messages[-1], completed[0].get('model'), None


def request(provider, model, prompt, effort=None):
    if provider == 'codex':
        return codex_request(model, prompt, effort)
    if provider == 'claude':
        command = [shutil.which('claude'), '-p', '--model', model, '--safe-mode',
                   '--tools', '', '--strict-mcp-config', '--disallowedTools', 'mcp__*',
                   '--no-session-persistence', '--output-format', 'json']
        with tempfile.TemporaryDirectory() as work:
            result = subprocess.run(command, cwd=work, input=prompt, capture_output=True,
                                    encoding='utf-8', timeout=1200)
        if result.returncode:
            raise RuntimeError(f'Claude exited {result.returncode}. Check sign-in and CLI version.')
        return result.stdout
    payload = dict(model=model, input=prompt, store=False, tools=[])
    req = urllib.request.Request('https://api.openai.com/v1/responses',
        data=json.dumps(payload).encode(),
        headers={'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'],
                 'Content-Type': 'application/json'})
    # Do not forward credentials to a redirect target.
    class Direct(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None
    with urllib.request.build_opener(Direct()).open(req, timeout=1200) as response:
        return response.read().decode('utf-8')


def extract(provider, raw):
    if provider == 'codex':
        return codex_answer(raw)
    if provider == 'claude':
        if raw.get('is_error') or not isinstance(raw.get('result'), str):
            raise ValueError('Claude reported an error or missing answer. Inspect raw output.')
        return raw['result'], ','.join((raw.get('modelUsage') or {}).keys()), raw.get('total_cost_usd')
    if raw.get('status') != 'completed':
        raise ValueError('OpenAI response did not complete. Inspect raw output.')
    messages = [item for item in raw['output'] if item.get('type') == 'message'
                and item.get('role') == 'assistant']
    if len(messages) != 1 or any(part['type'] != 'output_text' for part in messages[0]['content']):
        raise ValueError('Expected one final text answer. Inspect raw output.')
    return ''.join(part['text'] for part in messages[0]['content']), raw.get('model'), None


def report(folder):
    collect(folder)
    fields = 'run status strict detected misses false_alarms wrong_line wrong_reference wrong_trace invalid_rows'
    fields += ' provider requested resolved requested_effort wall_s input_tokens output_tokens cache_read cache_write reasoning_tokens reported_usd'
    config = read(folder/'manifest.json')
    with (folder/'summary.csv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        meta = folder/(row['run']+'.meta.json')
        data = read(meta) if meta.exists() else {}
        usage = data.get('usage') or {}
        row.update(requested_effort=config.get('requested_effort'),
                   provider=config['provider'], requested=config['model'], resolved=data.get('resolved'),
                   wall_s=data.get('wall_s'), input_tokens=usage.get('input_tokens'),
                   output_tokens=usage.get('output_tokens'),
                   cache_read=usage.get('cached_input_tokens', usage.get('cache_read_input_tokens',(usage.get('input_tokens_details') or {}).get('cached_tokens'))),
                   cache_write=usage.get('cache_creation_input_tokens'),
                   reasoning_tokens=(usage.get('output_tokens_details') or {}).get('reasoning_tokens',
                                   (usage.get('output_tokens_details') or {}).get('thinking_tokens')),
                   reported_usd=data.get('reported_usd'))
    with (folder/'comparison.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields.split())
        writer.writeheader()
        writer.writerows(rows)
    heading = '# V4 · ' + config['model']
    if config.get('requested_effort'):
        heading += ' · requested effort ' + config['requested_effort']
    lines = [heading, '', 'Strict scores count only complete reports. Time includes failed submissions with recorded timing.', '',
             '| Prompt | Complete | Strict passes | Median wall time (s) | Reported USD |',
             '|---|---:|---:|---:|---:|']
    for letter in 'AB':
        subset = [r for r in rows if r['run'][0]==letter and r['wall_s'] is not None]
        valid = [r for r in subset if r['status']=='complete']
        if not subset:
            continue
        cost = [r['reported_usd'] for r in subset]
        usd = f'{sum(cost):.5f}' if None not in cost else 'unknown'
        seconds = statistics.median(r['wall_s'] for r in subset)
        passes = sum(int(r['strict']) for r in valid)
        score = f'{passes}/{25*len(valid)}' if valid else 'unscored'
        lines.append(f'| {letter} | {len(valid)}/3 | {score} | {seconds:.2f} | {usd} |')
    lines += ['', 'Check comparison.csv for model IDs and failed attempts. Missing prices are unknown.']
    (folder/'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')


EFFORTS = ('low', 'medium', 'high', 'xhigh')


def launch(provider, model, folder, execute=False, first=False, effort=None):
    if effort is not None and (provider != 'codex' or effort not in EFFORTS):
        raise SystemExit('Choose a supported Codex effort level or omit --effort.')
    folder = folder.resolve()
    repo = next((p for p in HERE.parents if (p/'.git').exists()), HERE)
    if folder.is_relative_to(repo):
        raise SystemExit('Choose a results directory outside the benchmark checkout.')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:-]*',model):
        raise SystemExit('Use a provider model ID, without spaces.')
    config = dict(provider=provider, model=model, commit=revision(),
                  files={f:sha(HERE/f) for f in ('experiment.py','review.py','cases.py','hosted.py')})
    if provider == 'codex':
        config['requested_effort'] = effort or 'default'
    with tempfile.TemporaryDirectory() as d:
        template = Path(d)/'prompts'
        prepare(template)
        config['prompts'] = {k:sha(template/(k+'.txt')) for k in 'AB'}
        if not folder.exists():
            (template/"log.csv").unlink()  # manual workflow only
            shutil.copytree(template, folder)
            write(folder/'manifest.json', config)
    if not (folder/'manifest.json').exists() or read(folder/'manifest.json') != config:
        raise SystemExit('Folder belongs to another configuration or revision. Use a new folder.')
    for k in 'AB':
        if sha(folder/(k+'.txt')) != config['prompts'][k]:
            raise SystemExit('Prompt changed. Use a new folder.')
    print(provider, model, folder)
    if not execute:
        print('Dry run. Prompts prepared. No requests sent.')
        return
    if provider == 'codex':
        check_chatgpt()
    if provider=='openai' and not os.environ.get('OPENAI_API_KEY'):
        raise SystemExit('Set OPENAI_API_KEY in this session first.')
    if provider=='claude' and not shutil.which('claude'):
        raise SystemExit('Claude Code was not found on PATH.')
    report(folder)
    for label in (ORDER[:1] if first else ORDER):
        meta = folder/(label+'.meta.json')
        answer = folder/(label+'.json')
        marker = folder/(label+'.started.json')
        if meta.exists() and answer.exists() and read(meta)['sha256']==sha(answer):
            continue
        if any(f.exists() for f in (marker,meta,answer,folder/(label+'.raw.json'))):
            raise SystemExit(f'{label} interrupted or changed. Inspect the files. No automatic retry.')
        prompt = (folder/(label[0]+'.txt')).read_text(encoding='utf-8')
        write(marker, {'started_utc':datetime.now(timezone.utc).isoformat()})
        print('Requesting',label,flush=True)
        start = time.perf_counter()
        envelope = request(provider, model, prompt, effort) if effort else request(provider, model, prompt)
        elapsed = round(time.perf_counter()-start,3)
        with (folder/(label+'.raw.json')).open('x', encoding='utf-8', newline='') as f:
            f.write(envelope)
        raw = json.loads(envelope)
        content, resolved, cost = extract(provider,raw)
        with answer.open('x', encoding='utf-8',newline='') as f:
            f.write(content)
        write(meta, dict(requested_effort=config.get("requested_effort"), resolved=resolved,wall_s=elapsed,reported_usd=cost,
                         usage=raw.get('usage'),sha256=sha(answer)))
        report(folder)
    print('Review',folder/'report.md')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('provider',choices=['claude','codex','openai'])
    parser.add_argument('model')
    parser.add_argument('folder',type=Path)
    parser.add_argument('--execute',action='store_true',help='Send up to six requests using the selected provider')
    parser.add_argument('--first',action='store_true',help='Limit to A1')
    parser.add_argument('--effort', choices=EFFORTS, help='Codex only. Omit for the CLI default.')
    args=parser.parse_args()
    launch(args.provider,args.model,args.folder,args.execute,args.first,args.effort)
