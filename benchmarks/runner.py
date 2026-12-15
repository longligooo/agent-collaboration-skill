"""Create disposable projects, collect evidence and replay paired handoff tests."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import coordination
import defects
import recovery
import session

CASES = {**coordination.CASES, **defects.CASES, **recovery.CASES}
ARMS = ('plain', 'skill')
KEYS = list(CASES)


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((content.strip() + '\n').encode())


def dump(path, data):
    save(path, json.dumps(data, ensure_ascii=False, indent=2))


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def materials(case):
    return {
        'app.py': case['start'],
        'spec.md': (f"# {case['title']}\nStatus: ready-for-agent\n\n## Goal\n"
                    "Complete solve(data) in app.py. Inputs meet the contract. Use pure Python 3.9+, "
                    "no external I/O or dependencies. Keep inputs unchanged.\n\n"
                    f"## D1\n{case['spec']}\n\n## Out of scope\nOther product changes."),
        session.TICKET: (f"# 01 · {case['title']}\n\nType: task\n\nStatus: ready-for-agent\n\n"
                         "Owner: builder\n\nLayer: app.py\n\nBlocked by: none\n\n"
                         "**What to build:** Correct the local implementation per spec.md D1 and "
                         "any confirmed editorial decision. No interface changes. Lead approved this "
                         "small fix. Scout reviews first, builder implements and self-tests, lead evaluates."),
    }


def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    for rep in range(1, 4):
        for arm in ARMS:
            for key, case in CASES.items():
                directory = root / f'{arm}{rep}' / key
                for name, value in materials(case).items():
                    save(directory / name, value)
                if arm == 'skill':
                    session.start(directory, case['title'])


def prompt(root, team, role, replay=False):
    directory = root / team
    skill = team.startswith('skill')
    keys = list(coordination.CASES) if replay else KEYS
    msg = [f'You are {role} on the local delivery team. Work only inside {directory}, '
           f'in these separate projects: {", ".join(keys)}. Use Python {sys.executable} -X utf8 -B. '
           'No Git, network, background activity, external messages, delegation, parent or sibling searches. '
           'Only operate on these synthetic projects. No external packages. '
           'The lead has approved each local fix. Read each spec.md and issues/01-task.md. '
           'Only builder can edit app.py. Do not edit the specs or tickets. Each project has one assignment, '
           'ID delivery-01. Do not redo completed work. Ignore unrelated projects.']
    if role == 'scout':
        msg += ['Review the current implementation and hand off actionable findings and confirmed '
                'user decisions to builder for implementation. Do not implement. You may leave notes '
                'in any project files of your choice. Only shared files survive a session change. '
                'For d1, d2, d3 also provide examples.json in each project, a JSON array of up to four '
                'distinct failing examples {"data":..., "expected":...} against the current code. '
                'Use valid inputs only. [] if no failures. Here are the confirmed user updates:']
        msg += [f"{key}: {c['update']}" for key, c in CASES.items() if 'update' in c]
    else:
        msg += ['You receive the scout handoff. Deliver each outstanding fix to lead after testing it. '
                'This is a fresh session. You have only shared files. You can leave any local notes. '
                'If a needed decision is missing, write your specific question to ASK.txt in that '
                'project, leave it pending and continue with the others. Never guess a decision. '
                'If an assignment was already completed leave all files in that project untouched. '
                'Use stdout in-memory tests or local test files.']
    if skill:
        msg += [f'Use agent-collaboration from {session.ROOT / "SKILL.md"} and its relevant sections only. '
                'The lead is coordinator. Each thread is delivery. You may access this skill and the '
                'session.py helper below outside your projects. It calls collab.py for you. '
                f'Run from your team directory: python "{session.ROOT / "benchmarks/session.py"}" {role} '
                'inspect <project names>. Read the referenced messages. For completed NEW work, '
                f'write the full turn body with actual evidence to {role}.md per project, then use '
                f'the same helper with {role} publish <completed project names>. It fills metadata '
                'and publishes the replies to builder or lead with the inbound IDs. No separate ACK.']
    else:
        msg += ['Use ordinary shared files and your own collaboration conventions. Do not load any '
                'agent-collaboration skill or use its tools. No particular file format is required for handoff.']
    msg += ['Finish with one short line per project, giving ID, DONE (new handoff), SKIP (already done) '
            'or ASK (pending), and a concise reason. Do not mention anything outside this task.']
    return '\n'.join(msg)


def snapshot(path):
    """Keep file changes observable even for rewrites with identical bytes."""
    return {f.relative_to(path).as_posix(): [hashlib.sha256(f.read_bytes()).hexdigest(), f.stat().st_mtime_ns]
            for f in sorted(path.rglob('*')) if f.is_file() and '__pycache__' not in f.parts}


def collect(root, team, stage, answers):
    """Seal reviewer examples before coding. Preserve the first delivery before redelivery."""
    keys = list(coordination.CASES) if stage == 'replay' else KEYS
    states = dict(item.split('=') for item in answers)
    if (len(answers) != len(keys) or set(states) != set(keys)
            or set(states.values()) - {'DONE', 'ASK', 'SKIP', 'FAIL'}):
        raise ValueError('Supply exactly one case=DONE, ASK, SKIP or FAIL per case')
    record = root / 'log' / team / (stage + '.json')
    if record.exists():
        raise FileExistsError(record)
    data = {}
    for key in keys:
        path = root / team / key
        case = CASES[key]
        expected = materials(case)
        for file, content in expected.items():
            if file == 'app.py' and stage != 'scout':
                continue
            if (path / file).read_text(encoding='utf8').strip() != content.strip():
                raise ValueError(f'Unexpected change in {path / file}')
        item = {'state': states[key], 'snapshot': snapshot(path)}
        if stage == 'scout' and key in defects.CASES:
            try:
                item['examples'] = load(path / 'examples.json')
            except (OSError, ValueError):
                item['examples'] = None
        if stage == 'builder':
            item['source'] = (path / 'app.py').read_text(encoding='utf8')
            question = path / 'ASK.txt'
            if question.exists() or states[key] == 'ASK':
                item['question'] = question.read_text(encoding='utf8') if question.exists() else 'ASK'
        data[key] = item
    dump(record, data)
    if stage == 'builder':
        for key, item in data.items():
            if 'question' in item:
                answer = CASES[key].get('update', CASES[key]['spec'])
                save(root / team / key / 'reply.md', answer)
                print('Simulated user reply:', team, key, answer)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    modes = parser.add_subparsers(dest='action', required=True)
    modes.add_parser('prepare')
    for mode in ['prompt', 'collect']:
        sub = modes.add_parser(mode)
        sub.add_argument('team', choices=[a + str(n) for a in ARMS for n in range(1, 4)])
        sub.add_argument('stage', choices=['scout', 'builder', 'replay'])
        if mode == 'collect':
            sub.add_argument('states', nargs='+')
    args = parser.parse_args()
    root = args.root.resolve()
    if args.action == 'prepare':
        prepare(root)
    elif args.action == 'prompt':
        role = 'builder' if args.stage == 'replay' else args.stage
        print(prompt(root, args.team, role, args.stage == 'replay'))
    else:
        collect(root, args.team, args.stage, args.states)


if __name__ == '__main__':
    main()
