"""Binary genome encoding Life-like B/S rules (18 bits)."""

from __future__ import annotations

import numpy as np

from .ca import rule_to_string


GENOME_LENGTH = 18  # birth[0..8] + survive[0..8]

FORBIDDEN_BIRTH = (0, 1, 7, 8)
FORBIDDEN_SURVIVE = (0, 1, 7, 8)
MAX_BIRTH = 2
MAX_SURVIVE = 3


def _trim_to_max(bits: np.ndarray, max_on: int, rng: np.random.Generator | None) -> None:
    on = np.flatnonzero(bits)
    if len(on) <= max_on:
        return
    if rng is None:
        drop = on[max_on:]
    else:
        drop = rng.choice(on, size=len(on) - max_on, replace=False)
    bits[drop] = 0


def repair(genome: np.ndarray, rng: np.random.Generator | None = None) -> np.ndarray:
    """Conway-like regime: always B3, sparse S, no explosive extremes."""
    g = genome.astype(np.uint8).copy()
    birth, survive = g[:9], g[9:]

    for i in FORBIDDEN_BIRTH:
        birth[i] = 0
    for i in FORBIDDEN_SURVIVE:
        survive[i] = 0

    birth[3] = 1  # B3 is almost universal among structured Life-like rules
    _trim_to_max(birth, MAX_BIRTH, rng)
    birth[3] = 1  # ensure B3 survived trimming
    _trim_to_max(survive, MAX_SURVIVE, rng)

    if not survive.any():
        survive[2] = 1
        survive[3] = 1

    g[:9], g[9:] = birth, survive
    return g


def conway_genome() -> np.ndarray:
    g = np.zeros(GENOME_LENGTH, dtype=np.uint8)
    g[3] = 1
    g[9 + 2] = 1
    g[9 + 3] = 1
    return g


def highlife_genome() -> np.ndarray:
    g = conway_genome()
    g[6] = 1  # B36/S23
    return g


def random_genome(rng: np.random.Generator, p: float = 0.12) -> np.ndarray:
    """Mostly mutations around Conway / HighLife."""
    r = rng.random()
    if r < 0.35:
        g = conway_genome()
    elif r < 0.5:
        g = highlife_genome()
    else:
        g = (rng.random(GENOME_LENGTH) < p).astype(np.uint8)
        g[3] = 1
        if rng.random() < 0.75:
            g[9 + 2] = 1
        if rng.random() < 0.75:
            g[9 + 3] = 1
    # small jitter
    flips = rng.random(GENOME_LENGTH) < 0.05
    g[flips] = 1 - g[flips]
    return repair(g, rng)


def decode(genome: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    g = genome.astype(bool)
    return g[:9].copy(), g[9:].copy()


def encode(birth: np.ndarray, survive: np.ndarray) -> np.ndarray:
    return repair(np.concatenate([birth.astype(np.uint8), survive.astype(np.uint8)]))


def genome_to_rule_string(genome: np.ndarray) -> str:
    birth, survive = decode(repair(genome))
    return rule_to_string(birth, survive)


def mutate(genome: np.ndarray, rng: np.random.Generator, rate: float = 0.06) -> np.ndarray:
    child = genome.copy()
    flips = rng.random(GENOME_LENGTH) < rate
    child[flips] = 1 - child[flips]
    return repair(child, rng)


def crossover(
    a: np.ndarray, b: np.ndarray, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    mask = rng.random(GENOME_LENGTH) < 0.5
    c1 = repair(np.where(mask, a, b).astype(np.uint8), rng)
    c2 = repair(np.where(mask, b, a).astype(np.uint8), rng)
    return c1, c2


def simplicity(genome: np.ndarray) -> float:
    g = repair(genome)
    # prefer Conway sparsity; still [0,1]-ish
    return 1.0 - float(np.mean(g))
