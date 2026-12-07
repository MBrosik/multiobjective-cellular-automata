"""2D outer-totalistic cellular automata (Life-like B/S rules)."""

from __future__ import annotations

import numpy as np


def parse_bs_rule(rule: str) -> tuple[set[int], set[int]]:
    """Parse a Bxxx/Sxxx rule string into birth and survive sets."""
    rule = rule.strip().upper().replace(" ", "")
    if "/" not in rule:
        raise ValueError(f"Invalid rule: {rule}")
    birth_part, survive_part = rule.split("/", 1)
    if not birth_part.startswith("B") or not survive_part.startswith("S"):
        raise ValueError(f"Invalid rule: {rule}")
    birth = {int(c) for c in birth_part[1:] if c.isdigit()}
    survive = {int(c) for c in survive_part[1:] if c.isdigit()}
    return birth, survive


def rule_to_string(birth: set[int] | np.ndarray, survive: set[int] | np.ndarray) -> str:
    if isinstance(birth, np.ndarray):
        birth = {i for i, v in enumerate(birth) if v}
    if isinstance(survive, np.ndarray):
        survive = {i for i, v in enumerate(survive) if v}
    b = "".join(str(i) for i in sorted(birth))
    s = "".join(str(i) for i in sorted(survive))
    return f"B{b}/S{s}"


def neighbor_counts(grid: np.ndarray) -> np.ndarray:
    """Sum of 8-neighbors with toroidal wrap."""
    return (
        np.roll(grid, 1, 0)
        + np.roll(grid, -1, 0)
        + np.roll(grid, 1, 1)
        + np.roll(grid, -1, 1)
        + np.roll(np.roll(grid, 1, 0), 1, 1)
        + np.roll(np.roll(grid, 1, 0), -1, 1)
        + np.roll(np.roll(grid, -1, 0), 1, 1)
        + np.roll(np.roll(grid, -1, 0), -1, 1)
    )


def step(grid: np.ndarray, birth: np.ndarray, survive: np.ndarray) -> np.ndarray:
    """
    Advance one CA step.

    birth/survive: boolean arrays of length 9 (index = neighbor count 0..8).
    """
    counts = neighbor_counts(grid)
    born = (~grid.astype(bool)) & birth[counts]
    lived = grid.astype(bool) & survive[counts]
    return (born | lived).astype(np.uint8)


def simulate(
    birth: np.ndarray,
    survive: np.ndarray,
    size: int = 32,
    steps: int = 80,
    density: float = 0.35,
    seed: int | None = None,
    initial: np.ndarray | None = None,
) -> np.ndarray:
    """
    Run a CA simulation.

    Returns history of shape (steps + 1, size, size).
    """
    rng = np.random.default_rng(seed)
    if initial is not None:
        grid = initial.astype(np.uint8).copy()
    else:
        grid = (rng.random((size, size)) < density).astype(np.uint8)

    history = np.empty((steps + 1, size, size), dtype=np.uint8)
    history[0] = grid
    for t in range(steps):
        grid = step(grid, birth, survive)
        history[t + 1] = grid
    return history


# Well-known Life-like rules for baselines / demos
KNOWN_RULES = {
    "conway": "B3/S23",
    "highlife": "B36/S23",
    "seeds": "B2/S",
    "day_and_night": "B3678/S34678",
    "maze": "B3/S12345",
    "coral": "B3/S45678",
}
