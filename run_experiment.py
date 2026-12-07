#!/usr/bin/env python3
"""
Topic 8 — Evolving cellular automata as multiobjective optimization.

Compares NSGA-II vs weighted-sum GA, saves plots/animations and a short stats report.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.evolution import objectives_matrix, run_nsga2, run_single_objective_ga
from src.genome import genome_to_rule_string
from src.stats_analysis import hypervolume_2d, summarize_runs
from src.visualize import animate_rule, plot_convergence, plot_pareto, save_grid_montage


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Evolve Life-like CA rules (Topic 8)")
    p.add_argument("--generations", type=int, default=30)
    p.add_argument("--pop-size", type=int, default=36)
    p.add_argument("--runs", type=int, default=5, help="Independent seeds per method")
    p.add_argument("--ca-size", type=int, default=28)
    p.add_argument("--ca-steps", type=int, default=45)
    p.add_argument("--quick", action="store_true", help="Tiny smoke-test settings")
    p.add_argument("--out", type=str, default="results")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if args.quick:
        args.generations = 8
        args.pop_size = 16
        args.runs = 3
        args.ca_size = 20
        args.ca_steps = 30

    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "gifs").mkdir(exist_ok=True)

    print("=" * 60)
    print("Evolutionary Cellular Automata — Topic 8")
    print(f"gens={args.generations}  pop={args.pop_size}  runs={args.runs}")
    print("=" * 60)

    nsga_results = []
    ga_results = []
    nsga_hv, ga_hv = [], []

    t0 = time.time()
    for r in range(args.runs):
        seed = 100 + r
        print(f"\n--- Run {r + 1}/{args.runs} (seed={seed}) ---")

        print("  NSGA-II...")
        nsga = run_nsga2(
            generations=args.generations,
            pop_size=args.pop_size,
            seed=seed,
            ca_size=args.ca_size,
            ca_steps=args.ca_steps,
        )
        nsga_results.append(nsga)
        hv = hypervolume_2d(objectives_matrix(nsga.pareto_front))
        nsga_hv.append(hv)
        print(f"    Pareto size={len(nsga.pareto_front)}  HV(2D)={hv:.4f}")

        print("  Weighted-GA...")
        ga = run_single_objective_ga(
            generations=args.generations,
            pop_size=args.pop_size,
            seed=seed,
            ca_size=args.ca_size,
            ca_steps=args.ca_steps,
        )
        ga_results.append(ga)
        hv = hypervolume_2d(objectives_matrix(ga.pareto_front))
        ga_hv.append(hv)
        print(f"    Front size={len(ga.pareto_front)}  HV(2D)={hv:.4f}")

    elapsed = time.time() - t0
    print(f"\nEvolution finished in {elapsed:.1f}s")

    # Plots
    plot_pareto(nsga_results + ga_results, out / "pareto_front.png")
    plot_convergence(nsga_results[:2] + ga_results[:2], out / "convergence.png")

    # Best NSGA individual by interestingness
    best = max(
        (ind for res in nsga_results for ind in res.pareto_front),
        key=lambda ind: float(ind.objectives[0]),
    )
    rule = genome_to_rule_string(best.genome)
    print(f"\nBest structure rule: {rule}  objs={best.objectives}")

    save_grid_montage(
        sorted(
            [ind for res in nsga_results for ind in res.pareto_front],
            key=lambda ind: float(ind.objectives[0]),
            reverse=True,
        ),
        out / "montage.png",
        n=6,
    )

    print("Saving animations...")
    animate_rule(
        best.genome,
        out / "gifs" / "best_rule.gif",
        size=56,
        steps=100,
        init="r_pentomino",
    )
    animate_rule(
        best.genome,
        out / "gifs" / "best_rule_gliders.gif",
        size=56,
        steps=70,
        init="gliders",
    )
    animate_rule(
        best.genome,
        out / "gifs" / "best_rule_noise.gif",
        size=48,
        steps=70,
        init="noise",
        density=0.18,
    )

    front = nsga_results[-1].pareto_front
    for i, name in enumerate(["structure", "active", "simple"]):
        pick = max(front, key=lambda ind: float(ind.objectives[i]))
        animate_rule(
            pick.genome,
            out / "gifs" / f"pareto_{name}.gif",
            size=52,
            steps=90,
            seed=42 + i,
            init="r_pentomino",
        )

    from src.genome import conway_genome

    conway = conway_genome()
    animate_rule(
        conway,
        out / "gifs" / "baseline_conway.gif",
        size=56,
        steps=100,
        init="r_pentomino",
        title="Baseline Conway B3/S23",
    )
    animate_rule(
        conway,
        out / "gifs" / "baseline_conway_glider.gif",
        size=48,
        steps=50,
        init="glider",
        title="Baseline Conway glider",
    )
    animate_rule(
        conway,
        out / "gifs" / "baseline_conway_pulsar.gif",
        size=40,
        steps=36,
        init="pulsar",
        title="Baseline Conway pulsar",
    )

    summary = summarize_runs(nsga_hv, ga_hv, out / "stats_report.txt")
    print("\n" + (out / "stats_report.txt").read_text(encoding="utf-8"))

    catalog = []
    for res in nsga_results:
        for ind in res.pareto_front:
            catalog.append(
                {
                    "method": res.method,
                    "seed": res.seed,
                    "rule": genome_to_rule_string(ind.genome),
                    "objectives": {
                        "structure": float(ind.objectives[0]),
                        "activity": float(ind.objectives[1]),
                        "simplicity": float(ind.objectives[2]),
                    },
                }
            )
    (out / "rules_catalog.json").write_text(
        json.dumps(catalog, indent=2), encoding="utf-8"
    )

    meta = {
        "generations": args.generations,
        "pop_size": args.pop_size,
        "runs": args.runs,
        "ca_size": args.ca_size,
        "ca_steps": args.ca_steps,
        "elapsed_sec": elapsed,
        "best_rule": rule,
        "best_objectives": best.objectives.tolist(),
        "nsga_hv": nsga_hv,
        "ga_hv": ga_hv,
        "stats": summary,
    }
    (out / "summary.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"\nAll outputs saved to: {out}")


if __name__ == "__main__":
    main()
