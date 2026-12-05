"""Read-only Phase 7 integrity and direct ESA rechecks; no optimization.

Run: python -m src.final_verification --output results/phase8-verification.json
Six objective calls are made on success: wrapper and direct UDP per winner.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from src.chromosome import validate_chromosome
from src.evaluator import ESAEvaluator, ROOT, environment_details, load_instance
from src.experiments import write_json
from src.formation_diagnostics import observe_formation


PHASE7_COMMIT = '34f6364ca41ca04f05e82c0e2e6bfa14cb282e74'
EXPECTED = {
    'beginner': (-0.14285714285714285, '6dd366db48219ecc4bbdb366414250f26927e6efb3de51d7fa8159e52bfb5468'),
    'intermediate': (-1.7233789411064842, '0439f624e99cf11004ba763a6f18515fbf342da4a62f439d5e064a0169745438'),
    'hard': (-1.3723973825104105, '8ae728b547da0c2d56c76d676c94ade3272cba5acff7b234fcfc205569dea7b1'),
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def strict_json(path):
    """Reject duplicate object keys and JSON's nonstandard numeric constants."""
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result

    def constant(value):
        raise ValueError(f'Invalid JSON numeric constant: {value}')

    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=pairs,
                      parse_constant=constant)


def check_integrity(root=ROOT):
    """Compare protected bytes with the manifest captured before Phase 8 edits."""
    root = Path(root)
    manifest = strict_json(ROOT / 'config/phase7-integrity.json')
    errors = []
    for relative, expected in manifest['files'].items():
        path = root / relative
        if not path.is_file():
            errors.append(f'Missing protected file: {relative}')
        elif sha256(path) != expected:
            errors.append(f'Protected SHA256 mismatch: {relative}')
    return dict(passed=not errors, checked_files=len(manifest['files']), errors=errors,
                phase7_commit=manifest['phase7_commit'])


def load_winner(root, instance):
    directory = Path(root) / 'evidence/phase7'
    path = directory / 'best' / f'{instance}.best.json'
    vector = strict_json(path)
    config = load_instance(instance)
    validate_chromosome(vector, config['n_sat'])
    expected_score, expected_hash = EXPECTED[instance]
    if sha256(path) != expected_hash:
        raise ValueError(f'{instance}: candidate SHA256 mismatch.')
    record = strict_json(directory / 'best' / f'{instance}.json')
    if record['best_chromosome'] != vector or record['best_fitness'] != expected_score:
        raise ValueError(f'{instance}: stored winner disagrees with the preserved candidate.')
    source = (directory / record['selected_from']).resolve()
    if not source.is_relative_to(directory.resolve()):
        raise ValueError('Winner source must be inside Phase 7 evidence.')
    original = strict_json(source)
    if original['best_chromosome'] != vector or original['best_fitness'] != expected_score:
        raise ValueError(f'{instance}: selected source run disagrees with winner.')
    if strict_json(source.with_suffix('.best.json')) != vector:
        raise ValueError(f'{instance}: source vector export disagrees.')
    return vector, record


def verify(root=ROOT, *, all_runs=False):
    """Return a machine-readable report, including failures and actual call counts."""
    root = Path(root)
    integrity = check_integrity(root)
    report = dict(schema_version=1, timestamp_utc=datetime.now(timezone.utc).isoformat(),
                  phase7_commit=PHASE7_COMMIT, integrity=integrity, candidates=[],
                  objective_calls=0, optimization_calls=0, passed=False,
                  errors=list(integrity['errors']))
    if not integrity['passed']:
        return report
    report['environment'] = environment_details()
    evaluators = {}
    for instance, (expected, _) in EXPECTED.items():
        try:
            vector, record = load_winner(root, instance)
            evaluator = ESAEvaluator(instance)
            evaluators[instance] = evaluator
            report['objective_calls'] += 1
            wrapper = evaluator.evaluate(vector)
            report['objective_calls'] += 1
            direct = float(evaluator.udp.fitness(vector)[0])
            if not math.isfinite(direct) or wrapper != direct or direct != expected:
                raise ValueError(f'{instance}: official fitness mismatch ({wrapper}, {direct}).')
            observations = observe_formation(evaluator, vector)
            diagnostic = -min(o['sum_fill_factors'] for o in observations)
            if not math.isclose(diagnostic, direct, abs_tol=1e-14, rel_tol=0):
                raise ValueError(f'{instance}: independent support counts disagree.')
            report['candidates'].append(dict(
                instance=instance, dimension=len(vector), expected_fitness=expected,
                wrapper_fitness=wrapper, direct_esa_fitness=direct, exact_match=True,
                chromosome_sha256=EXPECTED[instance][1],
                source_run=record['selected_from'], solver=record['solver'], seed=record['seed'],
                search_evaluations=record['evaluations'], best_found_at=record['best_found_at'],
                support_counts=[o['support_counts'] for o in observations],
                survivors=[o['survivor_count'] for o in observations],
                observations=observations))
        except (ValueError, RuntimeError, OSError, KeyError, TypeError) as error:
            report['errors'].append(f'{instance}: {error}')
    if all_runs and not report['errors']:
        from src.final_analysis import STUDIES, load_study
        report['historical_runs'] = []
        for study in STUDIES:
            records, _ = load_study(root / 'evidence/phase7', study)
            for record in records:
                report['objective_calls'] += 1
                direct = float(evaluators[record['instance']].udp.fitness(record['best_chromosome'])[0])
                match = direct == record['best_fitness']
                report['historical_runs'].append(dict(source=record['_source'],
                    stored_fitness=record['best_fitness'], direct_esa_fitness=direct, exact_match=match))
                if not match:
                    report['errors'].append(f"Historical ESA mismatch: {record['_source']}")
    report['passed'] = not report['errors'] and len(report['candidates']) == 3
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=Path('results/phase8-verification.json'))
    parser.add_argument('--all-runs', action='store_true', help='Also recheck all 171 historical winners (no optimization).')
    args = parser.parse_args()
    if args.output.resolve().is_relative_to((args.root / 'evidence/phase7').resolve()):
        parser.error('Choose an output outside the preserved Phase 7 evidence.')
    try:
        report = verify(args.root, all_runs=args.all_runs)
        write_json(args.output, report)
    except (ValueError, RuntimeError, OSError) as error:
        parser.exit(2, f'Verification failed: {error}\n')
    print(json.dumps({k: report[k] for k in ('passed', 'objective_calls', 'errors')}, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
