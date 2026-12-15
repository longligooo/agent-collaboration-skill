"""Show how a second process can distinguish an old assignment from new work."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import session


def demo():
    with tempfile.TemporaryDirectory(prefix='collab-demo-') as name:
        root = Path(name)
        os.environ['COLLAB_UI_HOME'] = str(root / 'home')
        (root / 'issues').mkdir()
        (root / 'spec.md').write_text('# D1\nKeep the first spelling of each unique label.\n', encoding='utf8')
        (root / session.TICKET).write_text(
            '# 01 · Labels\n\nType: task\n\nStatus: ready-for-agent\n\nOwner: builder\n\n'
            'Blocked by: none\n\n**What to build:** Implement spec.md D1 in labels.py.\n', encoding='utf8')
        (root / 'labels.py').write_text('def unique(labels):\n    return sorted(set(labels))\n', encoding='utf8')
        session.start(root, 'Label order')
        review = session.inspect(root, 'scout')
        print('lead -> scout     ', review['decision'])
        session.publish(root, 'scout', 'R1: sorted(set(labels)) changes input order. '
                        'For ["b", "a", "b"], keep ["b", "a"]. Please fix and retest.')
        change = session.inspect(root, 'builder')
        print('scout -> builder  ', change['decision'])
        (root / 'labels.py').write_text(
            'def unique(labels):\n    return list(dict.fromkeys(labels))\n', encoding='utf8')
        subprocess.run([sys.executable, '-B', '-c',
                        'from labels import unique\nif unique(["b","a","b"]) != ["b","a"]: raise SystemExit(1)'],
                       cwd=root, check=True)
        session.publish(root, 'builder', 'R1 fixed. The order regression check passed. Please review.')
        cmd = [sys.executable, '-B', str(session.ROOT / 'scripts' / 'collab.py'), 'inspect',
               '--root', str(root), '--thread-id', session.THREAD, '--agent', 'builder']
        second = json.loads(subprocess.check_output(cmd, cwd=root))
        pending = session.inspect(root, 'lead')
        print('builder restarts  ', second['decision'])
        print('lead inbox        ', pending['decision'], pending['message']['requested_action'])
        if (review['decision'], change['decision'], second['decision'], pending['decision'],
                pending['message']['requested_action']) != ('NEW', 'NEW', 'DUPLICATE', 'NEW', 'REVIEW'):
            raise SystemExit('Unexpected handoff state')


if __name__ == '__main__':
    demo()
