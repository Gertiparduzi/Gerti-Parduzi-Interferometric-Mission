"""Regressions for preserved winners, strict JSON and read-only verification."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from src.evaluator import ROOT
from src.final_verification import EXPECTED, check_integrity, load_winner, strict_json, verify


class TestFinalVerification(unittest.TestCase):
    def test_all_preserved_winners_match_direct_esa_without_changing_files(self):
        before = check_integrity()
        report = verify()
        self.assertTrue(report['passed'], report['errors'])
        self.assertEqual(report['objective_calls'], 6)
        self.assertEqual(report['optimization_calls'], 0)
        self.assertEqual(check_integrity(), before)
        self.assertEqual({r['instance']: r['direct_esa_fitness'] for r in report['candidates']},
                         {name: values[0] for name, values in EXPECTED.items()})

    def test_strict_json_rejects_duplicate_keys_and_nonfinite_constants(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'sample.json'
            for text in ('{"fitness":1,"fitness":2}', '[NaN]', '[Infinity]', '[-Infinity]'):
                path.write_text(text)
                with self.subTest(text=text), self.assertRaises(ValueError):
                    strict_json(path)

    def test_modified_candidate_is_rejected_before_any_esa_call(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copytree(ROOT / 'evidence/phase7/best', root / 'evidence/phase7/best')
            path = root / 'evidence/phase7/best/beginner.best.json'
            original = strict_json(path)
            for bad in ([True] + original[1:], original[:-1], [2.] + original[1:],
                        [float('inf')] + original[1:], [0.] + original[1:]):
                path.write_text(json.dumps(bad))
                with self.subTest(first=bad[0]), self.assertRaises(ValueError):
                    load_winner(root, 'beginner')
            report = verify(root)
            self.assertFalse(report['passed'])
            self.assertEqual(report['objective_calls'], 0)

    def test_changed_stored_score_is_not_treated_as_new_truth(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copytree(ROOT / 'evidence/phase7/best', root / 'evidence/phase7/best')
            path = root / 'evidence/phase7/best/hard.json'
            record = strict_json(path)
            record['best_fitness'] = -3.
            path.write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, 'stored winner'):
                load_winner(root, 'hard')


if __name__ == '__main__':
    unittest.main()
