"""PNG/SVG figures from validated historical data; no fitness calls."""

from pathlib import Path

import numpy as np

from src.final_verification import strict_json
from src.phase7_reporting import LABELS, COLORS


def convergence_values(records):
    """Evaluate sparse step functions only at their combined change points."""
    x = np.unique([p['evaluations'] for r in records for p in r['history']])
    curves = []
    for r in records:
        indexes = np.array([p['evaluations'] for p in r['history']])
        values = np.array([p['best_fitness'] for p in r['history']])
        curves.append(values[np.searchsorted(indexes, x, side='right') - 1])
    return x, np.asarray(curves)


def make_plots(root, output, records, gains, initialization):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt

    root, output = Path(root), Path(output)
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'svg.fonttype': 'none', 'svg.hashsalt': 'mission-phase8'})

    def save(figure, name):
        for extension in ('png', 'svg'):
            figure.savefig(output / f'{name}.{extension}', dpi=180, bbox_inches='tight',
                           metadata={'Date': None} if extension == 'svg' else {})
        plt.close(figure)

    confirmation = [r for r in records if r['_study'] == 'confirmation']
    for instance in ('beginner', 'intermediate', 'hard'):
        selected = [r for r in confirmation if r['instance'] == instance]
        seeds = sorted({r['seed'] for r in selected})
        budget = selected[0]['evaluations']
        caption = f"{budget:,} calls per run; seeds {', '.join(map(str, seeds))}"
        figure, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
        for variant in LABELS:
            group = [r for r in selected if r['solver'] == variant]
            x, curves = convergence_values(group)
            for panel, ax in enumerate(axes):
                if panel == 1 and variant not in ('stm-ga', 'stm-de', 'sage', 'stm-local'):
                    continue
                ax.step(x, np.median(curves, axis=0), where='post', label=LABELS[variant],
                        color=COLORS[variant], lw=1.6,
                        linestyle='--' if variant in ('random-search', 'ga', 'de') else '-')
                if panel == 1:
                    ax.fill_between(x, curves.min(axis=0), curves.max(axis=0), step='post',
                                    color=COLORS[variant], alpha=.09)
        for ax in axes:
            ax.set_ylabel('Best ESA fitness (more negative is better)')
            ax.grid(alpha=.2)
        axes[0].set_title('All methods: median incumbent', loc='left')
        axes[1].set_title('Advanced methods: median and observed seed range', loc='left')
        axes[0].legend(ncol=4, fontsize=9, frameon=False, loc='center right')
        axes[1].legend(ncol=4, fontsize=9, frameon=False, loc='upper right')
        axes[1].set_xlabel('Objective evaluations (initialization and restarts included)')
        figure.suptitle(f'{instance.capitalize()} — confirmation convergence\n{caption}')
        figure.tight_layout(rect=(0, 0, 1, .94))
        save(figure, f'convergence-{instance}')

        figure, ax = plt.subplots(figsize=(11, 5.7))
        for index, variant in enumerate(LABELS):
            group = sorted((r for r in selected if r['solver'] == variant), key=lambda r: r['seed'])
            values = [r['best_fitness'] for r in group]
            for j, (record, offset) in enumerate(zip(group, np.linspace(-.15, .15, len(group)))):
                ax.scatter(index + offset, record['best_fitness'], marker=('o', 's', '^')[j],
                           color=COLORS[variant], s=44, label=f"Seed {record['seed']}" if index == 0 else None)
            ax.plot([index - .25, index + .25], [np.median(values)] * 2, color='black', lw=1.6)
        ax.set_xticks(range(len(LABELS)), LABELS.values(), rotation=25, ha='right')
        ax.set_ylabel('Final ESA fitness (more negative is better)')
        ax.set_title(f'{instance.capitalize()} — every confirmation seed\n{caption}; black bars: medians')
        ax.legend(frameon=False, ncol=3)
        ax.grid(axis='y', alpha=.2)
        figure.tight_layout()
        save(figure, f'seed-scores-{instance}')

        figure, ax = plt.subplots(figsize=(10, 5))
        variants = ('stm-random', 'stm-ga', 'stm-de', 'sage', 'stm-local')
        for index, variant in enumerate(variants):
            group = [r for r in gains if r['instance'] == instance and r['reference'] == 'ga'
                     and r['candidate'] == variant]
            values = [r['absolute_gain'] for r in group]
            ax.scatter(index + np.linspace(-.12, .12, len(values)), values, color=COLORS[variant], s=45)
            ax.plot([index - .23, index + .23], [np.median(values)] * 2, color='black', lw=1.8)
        ax.axhline(0, color='#777777', lw=.8)
        ax.set_xticks(range(len(variants)), [LABELS[v] for v in variants])
        ax.set_ylabel('Baseline GA fitness − candidate fitness\nPositive = improvement')
        ax.set_title(f'{instance.capitalize()} — paired gains against baseline GA\n{caption}; dots: matched seeds; bars: medians')
        ax.grid(axis='y', alpha=.2)
        figure.tight_layout()
        save(figure, f'baseline-gains-{instance}')

        record = strict_json(root / 'best' / f'{instance}.json')
        grid = 11 if instance == 'beginner' else 21
        figure, axes = plt.subplots(3, 3, figsize=(10.5, 10))
        for row, observation in enumerate(record['observations']):
            cells = np.asarray(observation['cells']).reshape(-1, 3)
            for col, (first, second, label) in enumerate(((0, 1, 'XY'), (0, 2, 'XZ'), (1, 2, 'YZ'))):
                ax = axes[row, col]
                ax.scatter(cells[:, first], cells[:, second], s=30, marker='s', color='#0072b2')
                ax.set(xlim=(-.5, grid - .5), ylim=(-.5, grid - .5), aspect='equal',
                       xlabel=f'{label[0]} grid cell', ylabel=f'{label[1]} grid cell',
                       title=f"t={row}T, {label}: {observation['support_counts'][col]} support cells")
                ax.grid(alpha=.16)
        figure.suptitle(f"{instance.capitalize()} — preserved best: {record['best_fitness']:.12f}\n"
                       'Occupied projection cells; titles count autocorrelation support')
        figure.tight_layout(rect=(0, 0, 1, .94))
        save(figure, f'projections-{instance}')

        figure = plt.figure(figsize=(13, 4.6))
        for col, observation in enumerate(record['observations']):
            ax = figure.add_subplot(1, 3, col + 1, projection='3d')
            xyz = np.asarray(observation['positions'])
            ax.scatter(*xyz.T, c=np.arange(len(xyz)), cmap='viridis', s=28)
            ax.scatter([0], [0], [0], marker='x', color='black', s=40)
            ax.set(xlim=(-1, 1), ylim=(-1, 1), zlim=(-1, 1), xlabel='X', ylabel='Y', zlabel='Z',
                   title=f"t={col}T: {observation['survivor_count']}/{len(xyz)} survive")
            ax.set_box_aspect((1, 1, 1))
            ax.set_xticks([-1, 0, 1]); ax.set_yticks([-1, 0, 1]); ax.set_zticks([-1, 0, 1])
        figure.suptitle(f'{instance.capitalize()} — normalized observation coordinates\n'
                       'Saved best formation; later epochs include the single ESA inflation factor')
        figure.tight_layout(rect=(0, 0, 1, .86))
        save(figure, f'formation-{instance}')

    figure, axes = plt.subplots(1, 3, figsize=(12, 4.5), sharey=True)
    for ax, instance in zip(axes, ('beginner', 'intermediate', 'hard')):
        selected = sorted((r for r in initialization if r['instance'] == instance), key=lambda r: r['method'], reverse=True)
        ax.bar(['Uniform', 'STM radial'], [r['negative_fraction'] * 100 for r in selected],
               color=['#909090', '#0072b2'], width=.55)
        for i, r in enumerate(selected):
            ax.text(i, r['negative_fraction'] * 100 + 2, f"{r['negative_count']}/{r['samples']}", ha='center')
        ax.set(title=instance.capitalize(), ylim=(0, 113))
        ax.grid(axis='y', alpha=.2)
    axes[0].set_ylabel('Samples with negative ESA fitness (%)')
    count = initialization[0]['samples']
    init_seeds = ', '.join(map(str, initialization[0]['seeds']))
    figure.suptitle('Initialization alone — observed frequencies, not universal probabilities\n'
                   f'{count} samples per method and instance; seeds {init_seeds}; no optimization')
    figure.tight_layout(rect=(0, 0, 1, .87))
    save(figure, 'initialization-success')
