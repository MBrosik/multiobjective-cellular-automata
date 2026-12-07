#!/usr/bin/env python3
"""Generate presentation-friendly GIFs: oscillators, spaceships, evolved rules."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.genome import conway_genome, genome_to_rule_string, highlife_genome, repair
from src.visualize import animate_rule
import numpy as np


def genome_from_rule_string(rule: str):
    from src.ca import parse_bs_rule
    from src.genome import encode

    b, s = parse_bs_rule(rule)
    return encode(
        np.array([i in b for i in range(9)], dtype=np.uint8),
        np.array([i in s for i in range(9)], dtype=np.uint8),
    )


def main() -> None:
    out = ROOT / "results" / "gifs" / "pretty"
    out.mkdir(parents=True, exist_ok=True)

    demos = [
        ("conway_glider.gif", conway_genome(), "glider", 60, 50, "Conway glider B3/S23"),
        ("conway_gliders.gif", conway_genome(), "gliders", 70, 70, "Conway several gliders"),
        ("conway_pulsar.gif", conway_genome(), "pulsar", 45, 40, "Conway pulsar (period 3)"),
        ("conway_blinker_beacon.gif", conway_genome(), "mixed", 80, 60, "Conway mixed patterns"),
        ("conway_lwss.gif", conway_genome(), "lwss", 70, 55, "Conway LWSS spaceship"),
        ("conway_rpentomino.gif", conway_genome(), "r_pentomino", 100, 120, "Conway R-pentomino"),
        ("highlife_rpentomino.gif", highlife_genome(), "r_pentomino", 90, 100, "HighLife B36/S23"),
    ]

    print("Generating pretty baseline GIFs...")
    for fname, genome, init, size, steps, title in demos:
        path = out / fname
        animate_rule(
            genome,
            path,
            size=size,
            steps=steps,
            init=init,
            interval=140,
            title=title,
        )
        print(f"  saved {path.name}")

    # Best evolved rule from last experiment, if available
    summary_path = ROOT / "results" / "summary.json"
    catalog_path = ROOT / "results" / "rules_catalog.json"
    if summary_path.exists():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        rule = summary.get("best_rule")
        if rule:
            g = genome_from_rule_string(rule)
            for init, steps in (("glider", 60), ("r_pentomino", 100), ("pulsar", 45)):
                animate_rule(
                    g,
                    out / f"evolved_{genome_to_rule_string(g).replace('/', '-')}_{init}.gif",
                    size=64 if init != "pulsar" else 48,
                    steps=steps,
                    init=init,
                    interval=140,
                    title=f"Evolved {genome_to_rule_string(g)}",
                )
            print(f"  evolved demos for {rule}")

    if catalog_path.exists():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        # pick up to 3 unique high-structure rules
        seen = set()
        picked = []
        for row in sorted(catalog, key=lambda r: r["objectives"].get("structure", 0), reverse=True):
            if row["rule"] in seen:
                continue
            seen.add(row["rule"])
            picked.append(row)
            if len(picked) >= 3:
                break
        for i, row in enumerate(picked):
            g = repair(genome_from_rule_string(row["rule"]))
            animate_rule(
                g,
                out / f"evolved_top{i+1}_{row['rule'].replace('/', '-')}_gliders.gif",
                size=64,
                steps=70,
                init="gliders",
                interval=140,
                title=f"Evolved {row['rule']}",
            )
            print(f"  top evolved #{i+1}: {row['rule']}")

    print(f"\nDone. Open folder: {out}")


if __name__ == "__main__":
    main()
