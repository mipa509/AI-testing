"""Prepare and score six blind v4 runs per model. No network calls."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from review import score, unique

ORDER = ('A1', 'B1', 'B2', 'A2', 'A3', 'B3')
PREFIX = ('Independently calculate both reference outputs before tracing the code. '
          'Then compare each assignment with the contract, check units and signs, '
          'and verify any suspected defect against both probes. Return only the requested JSON.')


def prepare(folder):
    prompt = subprocess.check_output(
        [sys.executable, '-X', 'utf8', str(Path(__file__).with_name('review.py'))],
        text=True, encoding='utf-8')
    folder.mkdir(parents=True, exist_ok=False)
    for name, body in [('A', prompt), ('B', PREFIX + '\n\n' + prompt)]:
        (folder / (name + '.txt')).write_text(body, encoding='utf-8')
    with (folder / 'log.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['run', 'model_id', 'runtime', 'settings', 'commit', 'date',
                         'seconds', 'cost', 'currency', 'human_minutes', 'notes'])
        for run in ORDER:
            writer.writerow([run] + [''] * 10)


def collect(folder):
    with (folder / 'summary.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['run', 'status', 'strict', 'detected', 'misses', 'false_alarms',
                         'wrong_line', 'wrong_reference', 'wrong_trace', 'invalid_rows'])
        for run in ORDER:
            raw = folder / (run + '.json')
            if not raw.exists():
                result = {'status': 'missing'}
            else:
                try:
                    result = score(json.loads(raw.read_text(encoding='utf-8'),
                                              object_pairs_hook=unique))
                    result['status'] = 'complete' if result['complete'] else 'incomplete'
                except (ValueError, OverflowError, RecursionError):
                    result = {'status': 'invalid'}
            (folder / (run + '.score.json')).write_text(json.dumps(result, indent=2),
                                                         encoding='utf-8')
            row = [run, result['status']]
            if 'strict_pass' in result:
                row.extend([result['strict_pass'], result['detected']])
                row.extend(len(result[k]) for k in ('missed', 'false_alarms', 'line_mismatch',
                                                    'reference_mismatch', 'trace_mismatch',
                                                    'missing_or_invalid'))
            writer.writerow(row + [''] * (10 - len(row)))
            print(*row)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'score'])
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    (prepare if args.action == 'prepare' else collect)(args.folder)
