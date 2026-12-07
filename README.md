# Topic 8 — Evolution of Cellular Automata (Multiobjective)

Project for **Evolutionary Algorithms**: evolve Life-like (B/S) cellular automata rules and treat it as a **multiobjective** problem.

## Idea

Each individual is an 18-bit genome encoding a Life-like rule `B…/S…` (birth and survival neighbor counts 0–8).

We optimize three objectives (**maximize**):

1. **Structure** — contours, connected blobs, temporal coherence (Life-like, not noise)  
2. **Activity** — gentle sustained dynamics (not dead, not frozen, not boiling chaos)  
3. **Simplicity** — fewer active rule bits  

Constraints: **B0/B1 are forbidden** (they cause spontaneous fill / explosive chaos).  
Animations prefer an **R-pentomino** seed so structured growth is visible.

Two methods are compared:

- **NSGA-II** (true multiobjective / Pareto front)
- **Weighted-sum GA** (scalarized baseline)

Statistical analysis: paired **Wilcoxon** + **sign test** on 2D hypervolume across independent runs.

## Setup

```bash
pip install -r requirements.txt
```

## Run experiments

Full-ish run (several minutes):

```bash
python run_experiment.py
```

Quick smoke test:

```bash
python run_experiment.py --quick
```

Outputs land in `results/`:

| File | What it is |
|------|------------|
| `pareto_front.png` | Pareto fronts of both methods |
| `convergence.png` | Progress over generations |
| `montage.png` | Final grids of top evolved rules |
| `gifs/*.gif` | Animations (great for presentations) |
| `stats_report.txt` | Statistical comparison |
| `rules_catalog.json` | All Pareto rules + scores |
| `summary.json` | Run metadata |

## Pretty GIFs (for presentations)

```bash
python make_pretty_gifs.py
```

Creates clean demos in `results/gifs/pretty/`:
glider, pulsar, LWSS, oscillators, plus evolved rules on the same seeds.

## Interactive demo

```bash
python demo.py                  # Conway
python demo.py --known highlife
python demo.py --from-results   # best evolved rule after an experiment
```

## Project structure

```
src/ca.py            # CA simulator (toroidal Life-like)
src/genome.py        # 18-bit encoding, mutate/crossover
src/fitness.py       # Multiobjective evaluation
src/evolution.py     # NSGA-II + weighted GA
src/visualize.py     # Plots & GIFs
src/stats_analysis.py
run_experiment.py
demo.py
docs/                # notes, topic reservation
docs/course/         # course rules and topic list (do not edit)
presentations/       # LaTeX slides (AGH template) + speaker scripts
```

## Presentation tips

1. **Progress talk:** genome encoding, objectives, NSGA-II vs weighted GA architecture  
2. **Final talk:** Pareto plots, GIF demos, stats report (even if p is not significant — analysis matters)

## Optional extensions

- More CA variants (elementary 1D, larger neighborhoods)
- Novelty search as an extra objective
- Compare against known rules (Conway, HighLife, Seeds)
