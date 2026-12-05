# ESA SpOC-3 – Interferometric Mission

A Python optimization study for the Design and Analysis of Algorithms course at the University of Prishtina, FIEK. The task is to choose the initial positions and velocities of a satellite formation to maximize its **worst-epoch interferometric coverage** across three orbital epochs. The pinned ESA evaluator returns the negative of that coverage. Lower fitness is better.

[Academic report in Albanian](docs/Dokumentimi.md) · [PDF](docs/Dokumentimi.pdf) · [Editable Word report](docs/Dokumentimi.docx)

## Verified candidates

| Instance | Satellites | Best ESA fitness | Source run | Evaluation budget |
|---|---:|---:|---|---:|
| Beginner | 5 | −0.14285714285714285 | SAGE pilot, seed 22 | 1,500 |
| Intermediate | 40 | −1.7233789411064842 | STM local, seed 606 | 50,000 |
| Hard | 40 | −1.3723973825104105 | STM local, seed 505 | 50,000 |

Each result agrees with the direct ESA call. Beginner attains the proven lower bound of −1/7 for the discrete evaluator. The other two results are the best observed candidates. The matched comparison uses **10,000 evaluations per run** for all eight methods, with three confirmation seeds. Across all search cohorts, the archive contains 171 runs and 1,182,000 search evaluations.

![Observed proportion of independent initial formations with negative fitness, by sampling method and instance](docs/figures/initialization-success.png)

## Search methods

The baselines are uniform random search, a real-coded genetic algorithm with satellite-coherent crossover, and DE/rand/1/bin. The informed solvers use state transition matrices (STMs) to generate formations inside the three observation windows. They include radial random search, satellite-aware GA, current-to-pbest DE, local search and SAGE (*STM-Aware Genetic Exploration*). The budget counts initialization, offspring, local proposals and restarts. Each run retains the best chromosome, seed, configuration and improvement history.

## Environment and usage

Use Git and Conda with access to conda-forge. Run commands from the repository root. The environment uses Python 3.12, NumPy 1.26.4, SciPy 1.14.1, Matplotlib 3.9.2, Pillow 10.4.0, heyoka.py 3.2.0 and pygmo 2.19.6. The heyoka version matches the official evaluator's propagation API.

~~~bash
conda env create -f environment.yml
conda activate interferometric-mission
python main.py --check-environment
python main.py --instance hard --evaluate --chromosome evidence/phase7/best/hard.best.json
python -m unittest discover -s tests -v
~~~

Recheck all 171 historical candidates and both evaluation routes for each of the three winners, then regenerate the analysis from saved runs. The first command uses 177 objective calls. The second uses zero. Choose a fresh output directory for each analysis run.

~~~bash
python -m src.final_verification --all-runs --output results/recheck.json
python -m src.final_analysis --output results/analysis-review --plots
~~~

To run a new, small equal-budget comparison:

~~~bash
python -m src.advanced_experiments --instances beginner --variants random-search ga de stm-random stm-ga stm-de stm-local sage --seeds 11 --budget 200 --population-size 40 --output results/beginner-demo
~~~

## Repository guide

| Path | Contents |
|---|---|
| [src](src), [tests](tests), [config](config) | Python implementation, regression tests and pinned instance definitions |
| [ESA reference](third_party/esa_spoc3) | Three original evaluators, notices and licenses |
| [Best chromosomes](evidence/phase7/best) | Flat vectors accepted by the official evaluator and associated diagnostics |
| [Run archive](evidence/phase7) | Baselines, pilots, matched confirmation, initialization and extended searches |
| [Analysis](evidence/phase8/analysis), [verification](evidence/phase8/verification) | CSV/JSON statistics, PNG/SVG figures and audit results |
| [Complexity](docs/phase8-complexity.md), [experimental analysis](docs/phase8-experiments.md), [phase reports](docs/reports) | Technical derivations and supporting reports |

**Attribution.** ESA provides the challenge definition, the orbital model and the unchanged evaluator sources. The pinned upstream revision is `b45d23bb1950212510fde3d7b6159e9f9f6fbad4`. The project implements the search algorithms, experimental harness and verification. Academic references and the disclosure of assistance are in the report. [ESA challenge](https://github.com/esa/SpOC3/tree/b45d23bb1950212510fde3d7b6159e9f9f6fbad4/Challenge%202%20Interferometric%20Mission) · [Local attribution and license notes](third_party/esa_spoc3/NOTICE.txt).
