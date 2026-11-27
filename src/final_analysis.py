"""Validate and analyze preserved experiments without running an optimizer.

Run: python -m src.final_analysis --output results/phase8-analysis --plots
Studies with different budgets, seeds or implementations stay separate.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

from src.chromosome import validate_chromosome
from src.evaluator import ROOT, load_instance
from src.experiments import summarize_runs, write_json
from src.final_verification import check_integrity, sha256, strict_json


STUDIES = ('previous-baseline', 'pilot', 'confirmation', 'extended-intermediate', 'extended-hard')
# Retrospective descriptive targets, chosen for Phase 8, not stopping rules.
TARGETS = {'beginner': -1 / 7, 'intermediate': -1.6, 'hard': -1.3}
TIE_TOLERANCE = 1e-12


def finite(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{label} must be a finite number.')
    return value


def integer(value, label, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f'{label} must be an integer >= {minimum}.')
    return value


def validate_record(record, path):
    config = load_instance(record['instance'])
    budget = integer(record['evaluations'], 'evaluations', 1)
    if integer(record['max_evaluations'], 'max_evaluations', 1) != budget:
        raise ValueError(f'Incomplete or exceeded budget: {path}')
    integer(record['seed'], 'seed')
    if not 1 <= integer(record['best_found_at'], 'best_found_at', 1) <= budget:
        raise ValueError(f'Invalid best_found_at: {path}')
    if integer(record['zero_fitness_evaluations'], 'zero count') > budget:
        raise ValueError(f'Invalid zero count: {path}')
    if finite(record['elapsed_seconds'], 'elapsed_seconds') < 0:
        raise ValueError(f'Negative time: {path}')
    score = finite(record['best_fitness'], 'best_fitness')
    if record['objective_direction'] != 'minimize':
        raise ValueError(f'Unexpected objective direction: {path}')
    for key in ('source_commit', 'source_sha256', 'problem_id'):
        if record[key] != config[key]:
            raise ValueError(f'Official problem mismatch ({key}): {path}')
    vector = record['best_chromosome']
    validate_chromosome(vector, config['n_sat'])
    flat = strict_json(path.with_suffix('.best.json'))
    validate_chromosome(flat, config['n_sat'])
    if vector != flat:
        raise ValueError(f'Saved vector disagrees with run: {path}')
    history = record['history']
    if not history or history[0]['evaluations'] != 1 or history[-1]['evaluations'] != budget:
        raise ValueError(f'History must cover evaluations 1 through B: {path}')
    previous_index, previous_score = 0, math.inf
    for index, point in enumerate(history):
        evaluation = integer(point['evaluations'], 'history evaluation', 1)
        fitness = finite(point['best_fitness'], 'history fitness')
        terminal_tie = index == len(history) - 1 and evaluation == budget
        if (not previous_index < evaluation <= budget or fitness > previous_score or
                (fitness == previous_score and not terminal_tie)):
            raise ValueError(f'History is not strict improvements plus final evaluation: {path}')
        previous_index, previous_score = evaluation, fitness
    if previous_score != score:
        raise ValueError(f'Final history disagrees with winner: {path}')
    first_best = next(p['evaluations'] for p in history if p['best_fitness'] == score)
    if first_best != record['best_found_at']:
        raise ValueError(f'best_found_at disagrees with history: {path}')
    calls = integer(record['post_search_fitness_calls'], 'post-search calls')
    if calls and (record.get('official_verification_matches') is not True or
                  record.get('official_verification_fitness') != score):
        raise ValueError(f'Historical ESA verification disagrees: {path}')


def load_study(root, study):
    directory = Path(root) / study
    metadata = strict_json(directory / 'metadata.json')
    instances, seeds = metadata['instances'], metadata['seeds']
    solvers = metadata.get('variants', metadata.get('algorithms'))
    budget = metadata.get('search_budget_per_run', metadata.get('search_evaluations_per_run'))
    for label, values in (('instances', instances), ('seeds', seeds), ('solvers', solvers)):
        if not values or len(values) != len(set(values)):
            raise ValueError(f'Invalid metadata {label}: {study}')
    expected = set(itertools.product(instances, solvers, seeds))
    records, actual = [], set()
    for path in sorted(directory.glob('*budget*.json')):
        if path.name.endswith('.best.json'):
            continue
        record = strict_json(path)
        validate_record(record, path)
        key = (record['instance'], record['solver'], record['seed'])
        if key not in expected or key in actual or record['evaluations'] != budget:
            raise ValueError(f'Mixed, duplicate or undeclared run: {path}')
        if record.get('stage') != metadata.get('stage'):
            raise ValueError(f'Stage mismatch: {path}')
        actual.add(key)
        record['_study'] = study
        record['_source'] = path.relative_to(root).as_posix()
        record['_sha256'] = sha256(path)
        records.append(record)
    if actual != expected:
        raise ValueError(f'Missing study runs: {sorted(expected - actual)}')
    summarize_runs(records)  # Also checks parameters and source within each solver.
    if metadata.get('completed', True) is not True:
        raise ValueError(f'Study was not marked complete: {study}')
    return records, metadata


def history_average(record):
    """Discrete mean of the incumbent after calls 1..B, using sparse segments."""
    history, budget = record['history'], record['evaluations']
    return sum(p['best_fitness'] * ((history[i + 1]['evaluations'] if i + 1 < len(history)
                                    else budget + 1) - p['evaluations'])
               for i, p in enumerate(history)) / budget


def first_hit(record, target):
    return next((p['evaluations'] for p in record['history']
                 if p['best_fitness'] <= target + TIE_TOLERANCE), None)


def fitness_at(record, evaluations):
    """Incumbent after a recorded evaluation, including an improvement there."""
    integer(evaluations, 'checkpoint', 1)
    if evaluations > record['evaluations']:
        raise ValueError('Checkpoint exceeds the observed budget.')
    return next(p['best_fitness'] for p in reversed(record['history'])
                if p['evaluations'] <= evaluations)


def paired_gains(records, reference, candidate):
    """Pairs require the same study, instance, seed and budget, not just an index."""
    groups = {name: {} for name in (reference, candidate)}
    for record in records:
        if record['solver'] in groups:
            key = (record['_study'], record['instance'], record['seed'], record['evaluations'])
            if key in groups[record['solver']]:
                raise ValueError('Duplicate paired run.')
            groups[record['solver']][key] = record
    if not groups[reference] or groups[reference].keys() != groups[candidate].keys():
        raise ValueError('Paired comparison requires exactly matched study/instance/seed/budget.')
    rows = []
    for (study, instance, seed, budget), base in sorted(groups[reference].items()):
        other = groups[candidate][(study, instance, seed, budget)]
        gain = base['best_fitness'] - other['best_fitness']
        rows.append(dict(study=study, instance=instance, seed=seed, budget=budget,
                         reference=reference, candidate=candidate,
                         reference_fitness=base['best_fitness'], candidate_fitness=other['best_fitness'],
                         absolute_gain=gain,
                         relative_gain_percent=(100 * gain / abs(base['best_fitness'])
                                                if base['best_fitness'] else None),
                         outcome='tie' if abs(gain) <= TIE_TOLERANCE else ('win' if gain > 0 else 'loss')))
    return rows


def write_table(output, name, rows):
    write_json(output / (name + '.json'), rows)
    with (output / (name + '.csv')).open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in r.items()}
                         for r in rows)


def initialization_rows(root):
    directory = Path(root) / 'initialization'
    meta = strict_json(directory / 'metadata.json')
    with (directory / 'samples.csv').open(encoding='utf-8', newline='') as file:
        rows = list(csv.DictReader(file))
    expected = set(itertools.product(('beginner', 'intermediate', 'hard'), ('uniform', 'stm'),
                                    meta['seeds'], range(meta['samples_per_seed_method_instance'])))
    seen, groups = set(), defaultdict(list)
    for row in rows:
        key = (row['instance'], row['method'], int(row['seed']), int(row['sample']))
        if key not in expected or key in seen:
            raise ValueError('Initialization sample keys disagree with metadata.')
        seen.add(key)
        row['fitness'] = finite(float(row['fitness']), 'sample fitness')
        n = load_instance(row['instance'])['n_sat']
        for t in range(3):
            row[f'survivors_t{t}'] = int(row[f'survivors_t{t}'])
            if not 0 <= row[f'survivors_t{t}'] <= n:
                raise ValueError('Invalid satellite survival count.')
        groups[key[:2]].append(row)
    if seen != expected or len(rows) != meta['objective_evaluations']:
        raise ValueError('Incomplete initialization study.')
    summary = []
    for (instance, method), group in sorted(groups.items()):
        scores = [r['fitness'] for r in group]
        n = load_instance(instance)['n_sat']
        summary.append(dict(instance=instance, method=method, samples=len(group), seeds=meta['seeds'],
                            negative_count=sum(s < 0 for s in scores),
                            negative_fraction=sum(s < 0 for s in scores) / len(group),
                            best=min(scores), mean=statistics.mean(scores), median=statistics.median(scores),
                            sample_std=statistics.stdev(scores),
                            mean_survivors=[statistics.mean(r[f'survivors_t{t}'] for r in group) for t in range(3)],
                            all_survive_count=sum(all(r[f'survivors_t{t}'] == n for t in range(3)) for r in group)))
    return summary


def analyze(root, output, *, plots=False):
    root, output = Path(root).resolve(), Path(output).resolve()
    if output == root or output.is_relative_to(root):
        raise ValueError('Analysis output must be outside preserved Phase 7 evidence.')
    if output.exists():
        raise ValueError('Output already exists; choose a new directory.')
    integrity = check_integrity(root.parent.parent)
    if not integrity['passed']:
        raise ValueError('; '.join(integrity['errors']))
    records, metadata, summary, runs = [], {}, [], []
    for study in STUDIES:
        selected, meta = load_study(root, study)
        records.extend(selected)
        metadata[study] = meta
        for item in summarize_runs(selected):
            group = [r for r in selected if (r['instance'], r['solver']) == (item['instance'], item['solver'])]
            hits = [first_hit(r, TARGETS[r['instance']]) for r in group]
            reached = [hit for hit in hits if hit is not None]
            summary.append(dict(study=study, **item, seeds=sorted(r['seed'] for r in group),
                                parameters=group[0]['parameters'],
                                median_seconds=statistics.median(r['elapsed_seconds'] for r in group),
                                mean_history_fitness=statistics.mean(history_average(r) for r in group),
                                descriptive_target=TARGETS[item['instance']], target_hits=len(reached),
                                target_censored=len(hits) - len(reached),
                                median_calls_to_target_among_hits=statistics.median(reached) if reached else None))
        for r in selected:
            runs.append(dict(study=study, instance=r['instance'], solver=r['solver'], seed=r['seed'],
                             budget=r['evaluations'], best=r['best_fitness'], best_found_at=r['best_found_at'],
                             mean_history_fitness=history_average(r),
                             descriptive_target=TARGETS[r['instance']],
                             first_target_call=first_hit(r, TARGETS[r['instance']]),
                             target_censored=first_hit(r, TARGETS[r['instance']]) is None,
                             elapsed_seconds=r['elapsed_seconds'],
                             post_search_calls=r['post_search_fitness_calls'],
                             source=r['_source'], source_sha256=r['_sha256']))
    confirmation = [r for r in records if r['_study'] == 'confirmation']
    gains = []
    for base in ('random-search', 'ga', 'de'):
        for candidate in ('stm-random', 'stm-ga', 'stm-de', 'sage', 'stm-local'):
            gains.extend(paired_gains(confirmation, base, candidate))
    ablations = []
    pilot = [r for r in records if r['_study'] == 'pilot']
    for base, candidate in (('stm-ga-blend', 'stm-ga'), ('stm-de-fixed', 'stm-de'),
                            ('stm-mixed', 'stm-random'), ('sage', 'stm-local')):
        ablations.extend(paired_gains(pilot, base, candidate))
    init = initialization_rows(root)
    checkpoints, extended = [], []
    for record in records:
        for call in sorted({1, 100, 1000, 2000, 5000, 10000, 25000, record['evaluations']}):
            if call <= record['evaluations']:
                checkpoints.append(dict(study=record['_study'], instance=record['instance'],
                    solver=record['solver'], seed=record['seed'], budget=record['evaluations'],
                    checkpoint=call, best_fitness=fitness_at(record, call)))
        if record['_study'].startswith('extended-'):
            prefix = fitness_at(record, 10000)
            gain = prefix - record['best_fitness']
            extended.append(dict(study=record['_study'], instance=record['instance'],
                solver=record['solver'], seed=record['seed'], prefix_budget=10000,
                final_budget=record['evaluations'], prefix_fitness=prefix,
                final_fitness=record['best_fitness'], additional_calls=record['evaluations'] - 10000,
                absolute_gain=gain, substantive_gain=gain > TIE_TOLERANCE,
                source=record['_source']))
    provenance = dict(schema_version=1, phase7_commit=integrity['phase7_commit'],
                      input_integrity=integrity, optimization_runs=len(records),
                      historical_search_calls=sum(r['evaluations'] for r in records),
                      historical_run_recheck_calls=sum(r['post_search_fitness_calls'] for r in records),
                      historical_initialization_calls=sum(r['samples'] for r in init),
                      new_objective_calls=0, tie_tolerance=TIE_TOLERANCE,
                      statistics='Sample SD (n-1). Mean history is the discrete average over evaluations 1..B.',
                      targets='Retrospective Phase 8 descriptive targets, not optimization stopping rules. Unreached runs are censored at B.',
                      timing='Historical Linux wall times; advanced includes geometry setup; excludes ESA initialization and post-search checks. No Windows speed claim.',
                      limitations=['3 confirmation seeds; 2 pilot seeds; descriptive evidence, no significance claim.',
                                   'Extended and confirmation use different seeds. Extended-prefix comparisons pair checkpoints within each extended trajectory only.',
                                   'GA/DE advanced variants change operators as well as initialization.',
                                   'STM random vs uniform random isolates the sampling strategy.',
                                   'Lifetime RSS is not per-run memory; no RSS algorithm ranking.',
                                   'Previous baseline stays in its own 2000-call cohort.'],
                      studies={name: dict(instances=m['instances'], seeds=m['seeds'],
                                          budget=m.get('search_budget_per_run', m.get('search_evaluations_per_run')),
                                          metadata_sha256=sha256(root / name / 'metadata.json'),
                                          environment=m['environment']) for name, m in metadata.items()})
    output.mkdir(parents=True)
    for name, data in (('runs', runs), ('summary', summary), ('paired-gains', gains),
                       ('pilot-ablations', ablations), ('initialization', init),
                       ('convergence-checkpoints', checkpoints), ('extended-prefix', extended)):
        write_table(output, name, data)
    write_json(output / 'provenance.json', provenance)
    if plots:
        from src.final_plots import make_plots
        make_plots(root, output / 'plots', records, gains, init)
    return provenance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT / 'evidence/phase7')
    parser.add_argument('--output', type=Path, default=Path('results/phase8-analysis'))
    parser.add_argument('--plots', action='store_true')
    args = parser.parse_args()
    try:
        result = analyze(args.root, args.output, plots=args.plots)
    except (ValueError, RuntimeError, OSError, KeyError, TypeError) as error:
        parser.exit(2, f'Analysis failed: {error}\n')
    print(json.dumps({k: result[k] for k in ('optimization_runs', 'historical_search_calls', 'new_objective_calls')}, indent=2))


if __name__ == '__main__':
    main()
