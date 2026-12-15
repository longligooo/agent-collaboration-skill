"""Offline checks for the fixtures, scoring rules and recorded experiment."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import coordination
import defects
import recovery
import runner
import score


class GradingTests(unittest.TestCase):
    def test_known_good_solutions_and_original_failures(self):
        solutions = {**coordination.SOLUTIONS, **recovery.SOLUTIONS}
        for key, case in runner.CASES.items():
            with self.subTest(key=key):
                local = {}
                exec(case['start'], local)
                original = local['solve']
                if key in solutions:
                    exec(solutions[key], local)
                    fixed = local['solve']
                else:
                    fixed = defects.ORACLES[key]
                failures = set()
                for name, arg, wanted in case['checks']:
                    self.assertEqual(fixed(arg), wanted)
                    if original(arg) != wanted:
                        failures.add(name)
                self.assertTrue(failures)
                if key in defects.CASES:
                    groups = case['groups']
                    self.assertEqual(failures, set().union(*groups.values()))
                    for name, arg, wanted in case['checks']:
                        expected = [bug for bug, ids in groups.items() if name in ids]
                        self.assertEqual(defects.classify(key, arg), expected)
                if key in recovery.CASES:
                    groups = case['groups']
                    self.assertEqual(failures, set(groups['remaining'] + groups['decision']))
                    self.assertTrue(set(groups['kept']).isdisjoint(failures))

    def test_counterexamples_must_be_real_and_distinct(self):
        example = {'data': [[0, 4], [4, 7]], 'expected': 1}
        self.assertEqual(score.detection('d1', [example, example]), (['split_visit'], 1))
        bad = [dict(example, expected=9), {'data': [[7, 6]], 'expected': 1},
               {'data': [], 'expected': 0}, {}]
        self.assertEqual(score.detection('d1', bad), ([], 4))

    def test_bad_result_and_mutation_are_not_autonomous_successes(self):
        row = runner.load(score.RESULTS / 'observations.json')[0]
        for error in [{'value': 999}, {'unchanged': False}]:
            row['observations'][0].update(error)
            self.assertFalse(score.grade(row)['autonomous'])
            row = runner.load(score.RESULTS / 'observations.json')[0]
        row['relay'] = True
        self.assertFalse(score.grade(row)['autonomous'])

    def test_duplicate_write_prevents_clean_replay(self):
        row = runner.load(score.RESULTS / 'observations.json')[0]
        row['changed_files'] = ['handoff.md']
        self.assertFalse(score.grade(row)['clean_replay'])

    def test_simulated_reply_and_single_capture(self):
        with tempfile.TemporaryDirectory() as home:
            root = Path(home)
            for key, case in runner.CASES.items():
                for file, value in runner.materials(case).items():
                    runner.save(root / 'plain1' / key / file, value)
            args = [key + '=DONE' for key in runner.KEYS]
            with self.assertRaises(ValueError):
                runner.collect(root, 'plain1', 'builder', args + ['d2=FAIL'])
            question = root / 'plain1' / 'r1' / 'ASK.txt'
            runner.save(question, 'How should the legacy name be handled?')
            with contextlib.redirect_stdout(io.StringIO()):
                runner.collect(root, 'plain1', 'builder', args)
            self.assertEqual(question.with_name('reply.md').read_text(encoding='utf8').strip(),
                             recovery.CASES['r1']['update'])
            log = runner.load(root / 'log/plain1/builder.json')
            self.assertEqual([k for k, v in log.items() if 'question' in v], ['r1'])
            with self.assertRaises(FileExistsError):
                runner.collect(root, 'plain1', 'builder', args)

    def test_all_rows_are_required(self):
        rows = runner.load(score.RESULTS / 'observations.json')
        self.assertEqual(score.summarize(rows), runner.load(score.RESULTS / 'summary.json'))
        with self.assertRaises(ValueError):
            score.summarize(rows[1:] + [rows[1]])


if __name__ == '__main__':
    unittest.main()
