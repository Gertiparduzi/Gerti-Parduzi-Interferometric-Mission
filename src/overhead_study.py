"""Small synthetic optimizer-overhead study, explicitly NOT ESA quality results.

Each repetition runs in a fresh process. Search time excludes imports and
geometry setup. Peak RSS includes those costs and is not an allocation delta.
The objective is sum(x*x); STM matrices are identities, not orbital dynamics.
Run: python -m src.overhead_study --output results/phase8-overhead
"""

import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
from pathlib import Path
from time import perf_counter

import numpy as np

from src.advanced_optimization import (informed_differential_evolution,
                                     informed_genetic_algorithm, informed_random_search)
from src.chromosome import chromosome_bounds
from src.differential_evolution import differential_evolution
from src.experiments import write_json
from src.genetic_algorithm import genetic_algorithm
from src.hybrid_optimization import sage_hybrid
from src.optimization import integer_parameter
from src.random_search import random_search
from src.stm_initialization import STMGeometry


SOLVERS = ('random-search', 'ga', 'de', 'stm-random', 'stm-ga', 'stm-de', 'sage', 'stm-local')


def worker(solver, n, budget, seed):
    geometry = STMGeometry(np.array([np.eye(6)] * 3), n, 1.23)
    calls = 0

    def objective(x):
        nonlocal calls
        calls += 1
        return float(x @ x)

    functions = dict(zip(SOLVERS, (random_search, genetic_algorithm, differential_evolution,
                                   informed_random_search, informed_genetic_algorithm,
                                   informed_differential_evolution, sage_hybrid, sage_hybrid)))
    parameters = dict(seed=seed)
    if solver not in ('random-search', 'stm-random'):
        parameters['population_size'] = 40
    if solver == 'ga':
        parameters['n_satellites'] = n
    if solver == 'stm-local':
        parameters['genetic_fraction'] = 0.
    started = perf_counter()
    result = functions[solver](objective, chromosome_bounds(n) if solver in SOLVERS[:3] else geometry,
                               budget, **parameters)
    elapsed = perf_counter() - started
    if calls != budget or result.evaluations != budget:
        raise RuntimeError('Synthetic objective call count mismatch.')
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        rss /= 1024 ** 2 if platform.system() == 'Darwin' else 1024
    except ImportError:
        rss = None
    return dict(solver=solver, n_satellites=n, dimension=6 * n, population_size=40,
                budget=budget, seed=seed, synthetic_calls=calls, search_seconds=elapsed,
                microseconds_per_call=elapsed * 1e6 / calls, fresh_process_peak_rss_mib=rss)


def study(output, budget=400):
    from src.final_analysis import write_table
    budget = integer_parameter(budget, 'budget')
    output = Path(output)
    if output.exists():
        raise ValueError('Output already exists; choose a new directory.')
    rows = []
    environment = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    for n in (5, 40):
        for solver in SOLVERS:
            for seed in (801, 802, 803):
                child = subprocess.run([sys.executable, '-m', 'src.overhead_study', '--worker', solver,
                                        '--n', str(n), '--budget', str(budget), '--seed', str(seed)],
                                       check=True, text=True, capture_output=True, env=environment)
                rows.append(json.loads(child.stdout))
    summary = []
    for n in (5, 40):
        for solver in SOLVERS:
            group = [r for r in rows if r['n_satellites'] == n and r['solver'] == solver]
            rss = [r['fresh_process_peak_rss_mib'] for r in group if r['fresh_process_peak_rss_mib'] is not None]
            summary.append(dict(solver=solver, n_satellites=n, dimension=6 * n, budget=budget,
                                repetitions=3,
                                median_seconds=statistics.median(r['search_seconds'] for r in group),
                                mean_seconds=statistics.mean(r['search_seconds'] for r in group),
                                sample_std_seconds=statistics.stdev(r['search_seconds'] for r in group),
                                maximum_fresh_process_rss_mib=max(rss) if rss else None))
    output.mkdir(parents=True)
    write_table(output, 'runs', rows)
    write_table(output, 'summary', summary)
    write_json(output / 'metadata.json', dict(
        kind='synthetic optimizer overhead, not ESA fitness or orbital performance',
        objective='sum(x*x)', stms='three identity 6x6 matrices', budget=budget,
        seeds=[801, 802, 803], n_satellites=[5, 40], numpy=np.__version__,
        python=platform.python_version(), platform=platform.platform(),
        fresh_subprocess_per_repetition=True, thread_limits=dict(OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1),
        total_synthetic_calls=sum(r['synthetic_calls'] for r in rows), official_esa_calls=0,
        timing='Search only, including validation and synthetic objective; imports/setup excluded.',
        memory='Peak whole fresh-process RSS including NumPy/imports/setup, not optimizer allocations. Null on Windows.',
        interpretation='Two dimensions and small budgets illustrate overhead, not proof of asymptotic order or Windows speed.'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('results/phase8-overhead'))
    parser.add_argument('--budget', type=int, default=400)
    parser.add_argument('--worker', choices=SOLVERS, help=argparse.SUPPRESS)
    parser.add_argument('--n', type=int, default=5, help=argparse.SUPPRESS)
    parser.add_argument('--seed', type=int, default=801, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(args.worker, args.n, args.budget, args.seed), allow_nan=False))
    else:
        study(args.output, args.budget)


if __name__ == '__main__':
    main()
