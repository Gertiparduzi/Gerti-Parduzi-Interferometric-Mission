"""Fair cohorts, sparse convergence, integrity failures and corrected guards."""

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.evaluator import ROOT
from src.experiments import compare, comparison_design, history_curve, summarize_runs
from src.final_analysis import (STUDIES, first_hit, fitness_at, history_average, initialization_rows,
                                load_study, paired_gains, validate_record)
from src.final_plots import convergence_values
from src.final_verification import strict_json
from src.stm_initialization import STMGeometry


class TestFinalAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = ROOT / 'evidence/phase7'
        cls.records, cls.metadata = load_study(cls.root, 'confirmation')

    def test_all_historical_studies_are_complete_and_separate(self):
        groups = [load_study(self.root, study)[0] for study in STUDIES]
        self.assertEqual([len(g) for g in groups], [45, 48, 72, 3, 3])
        self.assertEqual(sum(r['evaluations'] for g in groups for r in g), 1182000)
        self.assertEqual(comparison_design(self.records), (10000, (101, 202, 303)))

    def test_summary_rejects_mixed_budget_parameters_stage_and_duplicate_seed(self):
        first = self.records[0]
        for field, value in (('evaluations', 2000), ('parameters', {'changed': True}),
                             ('stage', 'pilot')):
            second = copy.deepcopy(first)
            second.update(seed=999)
            second[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'Mixed'):
                summarize_runs([first, second])
        with self.assertRaisesRegex(ValueError, 'Duplicate seed'):
            summarize_runs([first, first])

    def test_comparison_rejects_unmatched_seeds_across_methods(self):
        selected = [copy.deepcopy(r) for r in self.records if r['instance'] == 'beginner']
        selected[0]['seed'] = 999
        with self.assertRaisesRegex(ValueError, 'matched seeds'):
            comparison_design(selected)

    def test_missing_run_is_not_silently_dropped(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copytree(self.root / 'extended-hard', root / 'extended-hard')
            next(p for p in (root / 'extended-hard').glob('*budget*.json')
                 if not p.name.endswith('.best.json')).unlink()
            with self.assertRaisesRegex(ValueError, 'Missing study runs'):
                load_study(root, 'extended-hard')

    def test_history_corruption_and_vector_mismatch_are_rejected(self):
        original = self.records[0]
        path = self.root / original['_source']
        for change in ('start', 'end', 'nonmonotone', 'best', 'nan', 'boolean_index', 'overbudget', 'vector'):
            record = copy.deepcopy(original)
            if change == 'start': record['history'][0]['evaluations'] = 2
            if change == 'end': record['history'][-1]['evaluations'] -= 1
            if change == 'nonmonotone': record['history'][-1]['best_fitness'] = 1.
            if change == 'best': record['best_found_at'] = 10000
            if change == 'nan': record['history'][0]['best_fitness'] = float('nan')
            if change == 'boolean_index': record['history'][0]['evaluations'] = True
            if change == 'overbudget': record['evaluations'] += 1
            if change == 'vector': record['best_chromosome'][0] = 0.
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_record(record, path)

    def test_sparse_average_and_plot_steps_match_dense_history(self):
        group = [r for r in self.records if r['instance'] == 'intermediate' and r['solver'] == 'stm-local']
        x, curves = convergence_values(group)
        for row, record in zip(curves, group):
            dense = history_curve(record)
            self.assertAlmostEqual(history_average(record), float(np.mean(dense)))
            np.testing.assert_array_equal(row, dense[x - 1])

    def test_target_censoring_and_first_hit_do_not_count_terminal_duplicate(self):
        record = dict(history=[dict(evaluations=1, best_fitness=0.),
                               dict(evaluations=7, best_fitness=-1.),
                               dict(evaluations=10, best_fitness=-1.)], evaluations=10)
        self.assertEqual(first_hit(record, -.9), 7)
        self.assertIsNone(first_hit(record, -2.))
        self.assertAlmostEqual(history_average(record), -.4)
        self.assertEqual([fitness_at(record, n) for n in (1, 6, 7, 10)], [0., 0., -1., -1.])
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            fitness_at(record, 11)

    def test_pairing_uses_seed_keys_and_rejects_missing_pair(self):
        gains = paired_gains(self.records, 'ga', 'stm-local')
        self.assertEqual(len(gains), 9)
        self.assertTrue(all(r['absolute_gain'] > 0 for r in gains))
        self.assertEqual(gains, paired_gains(list(reversed(self.records)), 'ga', 'stm-local'))
        removed = next(r for r in self.records if r['solver'] == 'stm-local')
        with self.assertRaisesRegex(ValueError, 'exactly matched'):
            paired_gains([r for r in self.records if r is not removed], 'ga', 'stm-local')

    def test_ulp_scale_difference_is_reported_as_a_tie(self):
        base = dict(_study='example', instance='hard', seed=1, evaluations=10,
                    solver='a', best_fitness=-1.3723973825104103)
        other = dict(base, solver='b', best_fitness=-1.3723973825104105)
        self.assertEqual(paired_gains([base, other], 'a', 'b')[0]['outcome'], 'tie')

    def test_initialization_statistics_come_from_all_1800_samples(self):
        rows = initialization_rows(self.root)
        self.assertEqual(sum(r['samples'] for r in rows), 1800)
        self.assertEqual({r['instance']: r['negative_count'] for r in rows if r['method'] == 'uniform'},
                         dict(beginner=0, intermediate=4, hard=0))
        self.assertTrue(all(r['all_survive_count'] == 300 for r in rows if r['method'] == 'stm'))

    def test_baseline_runner_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            (path / 'metadata.json').write_text('{"keep":true}')
            with self.assertRaisesRegex(ValueError, 'already contains'):
                compare(['beginner'], [1], ['ga'], 1, path)
            self.assertEqual((path / 'metadata.json').read_text(), '{"keep":true}')

    def test_stm_rejects_mixed_booleans_before_numeric_coercion(self):
        stms = np.array([np.eye(6)] * 3).tolist()
        stms[0][0][0] = True
        with self.assertRaises(ValueError):
            STMGeometry(stms, 5, 1.23)
        geometry = STMGeometry(np.array([np.eye(6)] * 3), 5, 1.23)
        rows = np.zeros((5, 6)).tolist()
        rows[0][0] = True
        for operation in (geometry.repair, geometry.to_chromosome):
            with self.assertRaises(ValueError):
                operation(rows)


if __name__ == '__main__':
    unittest.main()
