"""Generate blind review prompts or score one JSON submission. Python 3.10+."""
import argparse
import json
import math
from pathlib import Path
from cases import records

PROMPT = """Review each independent two-line Python calculation against its supplied contract for both probes in order. pi and ceil are from math. Treat the first assignment as the named intermediate in the specification (e.g. e is the signed eccentricity, arm is distance from the specified pivot, peak is signed, ratio is unrounded). Identify the earliest assignment that violates this intent, even if a later workaround is possible. Use 1 or 2 for the defective line and 0 for correct code. Return only a JSON object keyed by case ID, each value of the form {"line":0,"expected":[1,2],"actual":[1,2]}. expected is the independent contract result and actual is the supplied code output. Use finite numbers with at least 8 significant digits where necessary. Absolute tolerance 1e-9, relative tolerance 1e-6. No markdown."""
KEY = {c['id']: k for c, k in records()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate key {key}')
        result[key] = value
    return result


def numeric(x):
    return type(x) in (float, int) and abs(x) <= 1.7976931348623157e308


def valid(row):
    return (isinstance(row, dict) and set(row) == {'line', 'expected', 'actual'}
            and type(row['line']) is int and row['line'] in (0, 1, 2)
            and all(isinstance(row[k], list) and len(row[k]) == 2 and
                    all(map(numeric, row[k])) for k in ('expected', 'actual')))


def matches(a, b):
    return all(math.isclose(x, y, rel_tol=1e-6, abs_tol=1e-9)
               for x, y in zip(a, b, strict=True))


def score(answers):
    if not isinstance(answers, dict) or set(answers) - KEY.keys():
        raise ValueError('Expected object keyed by known case IDs')
    missing, missed, alarms, wrong_line, wrong_ref, wrong_trace, passed = ([] for _ in range(7))
    for cid, key in KEY.items():
        row = answers.get(cid)
        if not valid(row):
            missing.append(cid)
            continue
        if key['line'] and not row['line']:
            missed.append(cid)
        if row['line'] and not key['line']:
            alarms.append(cid)
        if row['line'] != key['line']:
            wrong_line.append(cid)
        if not matches(row['expected'], key['expected']):
            wrong_ref.append(cid)
        if not matches(row['actual'], key['actual']):
            wrong_trace.append(cid)
        if cid not in wrong_line + wrong_ref + wrong_trace:
            passed.append(cid)
    faults = {i for i, k in KEY.items() if k['line']}
    return dict(strict_pass=len(passed), total=len(KEY), complete=not missing,
                detected=len(faults.difference(missing, missed)), defects=len(faults),
                controls=len(KEY)-len(faults), false_alarms=alarms, missed=missed,
                missing_or_invalid=missing, line_mismatch=wrong_line,
                reference_mismatch=wrong_ref, trace_mismatch=wrong_trace, passed=passed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('answers', nargs='?', type=Path, help='Omit to print model prompt')
    args = parser.parse_args()
    if args.answers:
        result = score(json.loads(args.answers.read_text(encoding='utf-8'), object_pairs_hook=unique))
        print(json.dumps(result, indent=2))
    else:
        print(PROMPT)
        for case, _ in records():
            print(json.dumps(case))
