"""Batch only the CLI mechanics. No benchmark questions, fixes or scoring here."""
import argparse
import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import collab

TICKET = 'issues/01-task.md'
THREAD = 'delivery'


def cli(path, operation, *args):
    output = io.StringIO()
    with redirect_stdout(output):
        rc = collab.main([operation, '--root', str(path), '--thread-id', THREAD, *args])
    if rc:
        raise ValueError(f'{path.name}: {operation} exited {rc}')
    return json.loads(output.getvalue())


def inspect(path, role):
    report = cli(path, 'inspect', '--agent', role)
    if not report['results']:
        return {'decision': report['decision']}
    return report['results'][0]


def publish(path, role, content):
    jobs = {
        'lead': ('coordinator', 'DECISION', 'OPEN', 'REVIEW', 'scout'),
        'scout': ('reviewer', 'REVIEW', 'NEEDS_CHANGES', 'REVISE', 'builder'),
        'builder': ('implementer', 'IMPLEMENTATION', 'READY', 'REVIEW', 'lead'),
    }
    duty, kind, status, action, target = jobs[role]
    if not content.strip():
        raise ValueError('A complete handoff is required')
    reply = []
    sources = ['--based-on', TICKET, '--based-on', 'spec.md']
    if role != 'lead':
        item = inspect(path, role)
        if item['decision'] != 'NEW':
            raise ValueError(f"{role} inbox is {item['decision']}")
        reply = ['--in-message-id', item['message']['message_id']]
        sources += ['--based-on', item['message']['document']]
    doc = cli(path, 'new-turn', '--author', role, '--role', duty, '--kind', kind,
              '--status', status, '--requested-action', action, '--title', path.name, *sources)
    file = path / doc['document']
    header = file.read_text(encoding='utf8').split('## Summary')[0]
    file.write_bytes((header + '## Summary\n\n' + content.strip() + '\n').encode())
    return cli(path, 'publish', '--agent', role, '--to', target, '--document', doc['document'],
               '--requested-action', action, *reply)


def start(path, title):
    cli(path, 'init', '--participants', 'lead', 'scout', 'builder',
        '--coordinator', 'lead', '--topic', title, '--objective', f'Deliver {TICKET}')
    publish(path, 'lead', 'Review spec.md and issues/01-task.md with the user updates in your brief. '
            'The local fixes are approved for builder. Pass your review to builder for repair and self-test.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=['scout', 'builder'])
    parser.add_argument('operation', choices=['inspect', 'publish'])
    parser.add_argument('paths', type=Path, nargs='+')
    args = parser.parse_args()
    for directory in args.paths:
        if args.operation == 'inspect':
            print(directory, json.dumps(inspect(directory, args.role)))
        else:
            body = (directory / (args.role + '.md')).read_text(encoding='utf8')
            print(directory, publish(directory, args.role, body))
