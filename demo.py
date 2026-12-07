#!/usr/bin/env python3
"""Interactive demo — play Conway or a rule from results/rules_catalog.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.ca import KNOWN_RULES, parse_bs_rule
from src.genome import encode
from src.visualize import interactive_demo


def genome_from_rule(rule: str) -> np.ndarray:
    b, s = parse_bs_rule(rule)
    birth = np.array([i in b for i in range(9)], dtype=np.uint8)
    survive = np.array([i in s for i in range(9)], dtype=np.uint8)
    return encode(birth, survive)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--rule", type=str, default=None, help="e.g. B3/S23 or path key")
    p.add_argument("--known", type=str, default=None, choices=list(KNOWN_RULES))
    p.add_argument("--from-results", action="store_true", help="Use best from summary.json")
    args = p.parse_args()

    if args.from_results:
        summary = json.loads((ROOT / "results" / "summary.json").read_text(encoding="utf-8"))
        rule = summary["best_rule"]
        print(f"Playing evolved rule: {rule}")
        interactive_demo(genome_from_rule(rule))
    elif args.known:
        interactive_demo(genome_from_rule(KNOWN_RULES[args.known]))
    elif args.rule:
        interactive_demo(genome_from_rule(args.rule))
    else:
        print("Demo: Conway's Game of Life (pass --known / --rule / --from-results)")
        interactive_demo(genome_from_rule(KNOWN_RULES["conway"]))


if __name__ == "__main__":
    main()
