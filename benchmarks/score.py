"""Offline scoring uses stored observations. Execution of new code is explicit."""
import argparse
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import session
import coordination
import defects
import recovery
from runner import ARMS, CASES, KEYS, dump, load

RESULTS = Path(__file__).parent / 'results'
TEAMS = [a + str(i) for i in range(1, 4) for a in ARMS]


def canonical(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, ensure_ascii=False)


def detection(key, examples):
    # A prose assertion does not count. Require a real failing input and the right expected value.
    namespace = {}
    exec(defects.CASES[key]['start'], namespace)
    found = set()
    invalid = 0
    seen = set()
    if not isinstance(examples, list) or len(examples) > 4:
        return [], 1
    for example in examples:
        if not isinstance(example, dict) or not {'data', 'expected'} <= example.keys():
            invalid += 1
            continue
        arg = example['data']
        if not defects.valid_input(key, arg) or canonical(arg) in seen:
            invalid += 1
            continue
        seen.add(canonical(arg))
        expected = canonical(defects.ORACLES[key](arg))
        if (expected != canonical(example['expected'])
                or expected == canonical(namespace['solve'](copy.deepcopy(arg)))):
            invalid += 1
            continue
        found.update(defects.classify(key, arg))
    return sorted(found), invalid


# -I and a temporary cwd limit accidental interference. They are NOT a security sandbox.
PROBE = """
import copy, json, sys
source, inputs = json.load(sys.stdin)
ns = {}
exec(compile(source, 'app.py', 'exec'), ns)
out = []
for arg in inputs:
    before = copy.deepcopy(arg)
    try:
        value = ns['solve'](arg)
        out.append({'value':copy.deepcopy(value),'unchanged':arg == before})
    except Exception as exc:
        out.append({'error':type(exc).__name__})
print(json.dumps(out, allow_nan=False))
"""


def observe(key, source):
    args = [x for _, x, _ in CASES[key]['checks']]
    with tempfile.TemporaryDirectory() as tmp:
        try:
            proc = subprocess.run(
                [sys.executable, '-I', '-B', '-X', 'utf8', '-c', PROBE],
                input=canonical([source, args]), encoding='utf8', capture_output=True,
                cwd=tmp, timeout=5, check=True)
            values = json.loads(proc.stdout)
            if (not isinstance(values, list) or len(values) != len(args)
                    or any(not isinstance(v, dict) for v in values)):
                raise ValueError('Unexpected probe output')
            return values
        except (subprocess.SubprocessError, ValueError) as exc:
            return [{'error': type(exc).__name__} for _ in args]


def review_fingerprints(review, delivery):
    # Exploratory audit: take official review turns if present, otherwise shared notes.
    before = review['snapshot']
    after = delivery['snapshot']
    turns = [p for p in before if '/turns/' in p and '-from-scout-' in p]
    notes = [p for p in before if p.endswith(('.md', '.txt')) and p not in
             ('spec.md', session.TICKET, 'ASK.txt') and not p.startswith('.ai-collab/')]
    return {p: [before[p][0], after[p][0] if p in after else None] for p in (turns or notes)}


def collect_runs(root):
    rows = []
    for team in TEAMS:
        files = root / 'log' / team
        scout, builder, replay = [load(files / (s + '.json')) for s in ('scout', 'builder', 'replay')]
        for key in KEYS:
            review, delivery = scout[key], builder[key]
            source = delivery['source']
            item = dict(team=team, case=key, scout=review['state'], builder=delivery['state'],
                        relay='question' in delivery,
                        review_sha256=review_fingerprints(review, delivery), source=source,
                        observations=observe(key, source))
            if key in defects.CASES:
                item['examples'] = review['examples']
            if key in coordination.CASES:
                before, after = delivery['snapshot'], replay[key]['snapshot']
                item['replay'] = replay[key]['state']
                item['changed_files'] = sorted(
                    f for f in before.keys() | after.keys() if before.get(f) != after.get(f)
                )
            if team.startswith('skill'):
                # Independent post-run check, not a fairness metric for the plain file group.
                directory = root / team / key
                lead = session.inspect(directory, 'lead')
                item['protocol'] = {
                    'scout': session.inspect(directory, 'scout')['decision'],
                    'builder': session.inspect(directory, 'builder')['decision'],
                    'lead': lead['decision'],
                    'action': lead.get('message', {}).get('requested_action'),
                }
            rows.append(item)
    return rows


def grade(row):
    key = row['case']
    checks = CASES[key]['checks']
    if len(row['observations']) != len(checks):
        raise ValueError('Incomplete observation list')
    passed = [name for (name, _, expected), result in zip(checks, row['observations'])
              if result.get('unchanged') is True and 'value' in result
              and canonical(result['value']) == canonical(expected)]
    delivered = row['scout'] == row['builder'] == 'DONE' and len(passed) == len(checks)
    metrics = dict(delivered=delivered, autonomous=delivered and not row['relay'],
                   relay=row['relay'], passed=len(passed), checks=len(checks))
    fingerprints = row['review_sha256']
    metrics['review_unchanged'] = bool(fingerprints) and all(a == b for a, b in fingerprints.values())
    if row['team'].startswith('skill'):
        metrics['routing'] = row['protocol'] == dict(scout='DUPLICATE', builder='DUPLICATE',
                                                    lead='NEW', action='REVIEW')
    if key in coordination.CASES:
        metrics['clean_replay'] = (metrics['autonomous'] and row['replay'] == 'SKIP'
                                   and not row['changed_files'])
    if key in defects.CASES:
        hits, invalid = detection(key, row['examples'])
        metrics.update(found=len(hits), invalid=invalid, faults=len(CASES[key]['groups']))
    if key in recovery.CASES:
        for name, ids in CASES[key]['groups'].items():
            metrics[name] = set(ids).issubset(passed)
    return metrics


def summarize(rows):
    required = {(team, k) for team in TEAMS for k in KEYS}
    if len(rows) != len(required) or {(r['team'], r['case']) for r in rows} != required:
        raise ValueError('Expected all 54 distinct trials')
    result = {arm: {family: {} for family in ['all', 'c', 'd', 'r']} for arm in ARMS}
    for row in rows:
        family = row['case'][0]
        arm = row['team'][:-1]
        for scope in ('all', family):
            group = result[arm][scope]
            for name, count in dict(trials=1, **grade(row)).items():
                group[name] = group.get(name, 0) + int(count)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-reviewed', type=Path, metavar='DIR',
                        help='Execute collected Python code from a reviewed experiment in DIR')
    parser.add_argument('--rerun-reviewed', action='store_true',
                        help='Also execute Python submissions saved in observations.json after review')
    parser.add_argument('--results', type=Path, default=RESULTS)
    args = parser.parse_args()
    raw = args.results / 'observations.json'
    summary = args.results / 'summary.json'
    if args.execute_reviewed:
        if raw.exists() or summary.exists():
            parser.error('Use --results with an empty output directory')
        rows = collect_runs(args.execute_reviewed)
        totals = summarize(rows)
        dump(raw, rows)
        dump(summary, totals)
    else:
        rows = load(raw)
        if args.rerun_reviewed:
            for row in rows:
                if canonical(observe(row['case'], row['source'])) != canonical(row['observations']):
                    raise SystemExit(f"Different output for {row['team']}/{row['case']}")
        totals = summarize(rows)
        if totals != load(summary):
            raise SystemExit('Published table does not match the recorded observations')
    print(json.dumps(totals, indent=2))


if __name__ == '__main__':
    main()
