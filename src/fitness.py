"""Multiobjective fitness for evolved cellular automata (structure-oriented)."""

from __future__ import annotations

import numpy as np

from .ca import simulate
from .genome import decode, repair, simplicity


def _gauss(x: float, mu: float, sigma: float) -> float:
    return float(np.exp(-((x - mu) ** 2) / (2.0 * sigma**2)))


def edge_structure(grid: np.ndarray) -> float:
    live = int(grid.sum())
    if live == 0:
        return 0.0
    g = grid.astype(bool)
    dead_n = (
        (~np.roll(g, 1, 0))
        | (~np.roll(g, -1, 0))
        | (~np.roll(g, 1, 1))
        | (~np.roll(g, -1, 1))
    )
    border = g & dead_n
    ratio = float(border.sum()) / live
    return _gauss(ratio, 0.62, 0.2)


def component_score(grid: np.ndarray) -> float:
    """Prefer a handful of small/medium 4-connected blobs."""
    g = grid.astype(bool)
    if not g.any():
        return 0.0
    visited = np.zeros_like(g, dtype=bool)
    h, w = g.shape
    count = 0
    sizes: list[int] = []
    for y in range(h):
        for x in range(w):
            if not g[y, x] or visited[y, x]:
                continue
            count += 1
            stack = [(y, x)]
            visited[y, x] = True
            size = 0
            while stack:
                cy, cx = stack.pop()
                size += 1
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = (cy + dy) % h, (cx + dx) % w
                    if g[ny, nx] and not visited[ny, nx]:
                        visited[ny, nx] = True
                        stack.append((ny, nx))
            sizes.append(size)
    n_score = _gauss(float(count), 6.0, 5.0)
    mean_size = float(np.mean(sizes)) if sizes else 0.0
    size_score = _gauss(mean_size, 8.0, 8.0)
    # penalize giant percolating blob
    if max(sizes) > 0.45 * grid.size:
        return 0.15 * (0.55 * n_score + 0.45 * size_score)
    return 0.55 * n_score + 0.45 * size_score


def structure_score(history: np.ndarray) -> float:
    late = history[len(history) // 4 :]
    sample = late[:: max(1, len(late) // 6)]

    edges = [edge_structure(frame) for frame in sample]
    comps = [component_score(frame) for frame in sample]

    diffs = np.abs(np.diff(late.astype(np.float32), axis=0)).mean(axis=(1, 2))
    mean_flip = float(np.mean(diffs))
    flip_score = _gauss(mean_flip, 0.035, 0.028)
    if mean_flip > 0.15:
        flip_score *= 0.08
    if mean_flip < 1e-4:
        flip_score *= 0.25

    coherences = []
    for i in range(0, len(late) - 1, max(1, len(late) // 8)):
        a = late[i].astype(np.float32).ravel()
        b = late[i + 1].astype(np.float32).ravel()
        if a.std() < 1e-8 or b.std() < 1e-8:
            coherences.append(0.0)
            continue
        coherences.append(float(np.corrcoef(a, b)[0, 1]))
    coherence = float(np.mean(coherences)) if coherences else 0.0
    coherence_score = _gauss(max(0.0, coherence), 0.88, 0.14)

    densities = late.reshape(len(late), -1).mean(axis=1)
    mean_d = float(np.mean(densities))
    density_score = _gauss(mean_d, 0.12, 0.1)
    if mean_d > 0.45:
        density_score *= 0.05

    # settlement: variance of late density should be small-ish (not exploding)
    dens_std = float(np.std(densities))
    settle_score = _gauss(dens_std, 0.02, 0.04)

    return float(
        0.24 * float(np.mean(edges))
        + 0.22 * float(np.mean(comps))
        + 0.22 * flip_score
        + 0.14 * coherence_score
        + 0.12 * density_score
        + 0.06 * settle_score
    )


def activity_score(history: np.ndarray) -> float:
    densities = history.reshape(len(history), -1).mean(axis=1)
    mid = densities[len(densities) // 3 :]
    mean_d = float(np.mean(mid))
    density_ok = _gauss(mean_d, 0.14, 0.12)
    if mean_d > 0.4:
        density_ok *= 0.05

    diffs = np.abs(np.diff(history.astype(np.float32), axis=0)).mean(axis=(1, 2))
    late = diffs[len(diffs) // 3 :]
    change = float(np.mean(late))
    change_score = _gauss(change, 0.03, 0.025)
    if change > 0.12:
        change_score *= 0.08

    final_change = float(np.mean(diffs[-5:])) if len(diffs) >= 5 else float(diffs[-1])
    alive = 1.0 if 5e-5 < final_change < 0.12 else (0.2 if final_change >= 0.12 else 0.0)

    early = float(np.mean(densities[: max(1, len(densities) // 5)]))
    later = float(np.mean(mid))
    # mild growth OK; explosion bad
    growth = later - early
    if growth > 0.25:
        growth_score = 0.05
    else:
        growth_score = _gauss(growth, 0.05, 0.12)

    return float(0.30 * density_ok + 0.40 * change_score + 0.20 * alive + 0.10 * growth_score)


def _seed_pattern(size: int, kind: str, rng: np.random.Generator) -> np.ndarray:
    grid = np.zeros((size, size), dtype=np.uint8)
    cy, cx = size // 2, size // 2
    if kind == "noise":
        return (rng.random((size, size)) < 0.22).astype(np.uint8)
    if kind == "block":
        grid[cy - 1 : cy + 1, cx - 1 : cx + 1] = 1
    elif kind == "r_pentomino":
        coords = [(0, 1), (0, 2), (1, 0), (1, 1), (2, 1)]
        for dy, dx in coords:
            grid[cy + dy, cx + dx] = 1
    elif kind == "row":
        grid[cy, cx - 3 : cx + 4] = 1
    else:
        grid[cy - 2 : cy + 3, cx] = 1
        grid[cy, cx - 2 : cx + 3] = 1
    return grid


def evaluate_genome(
    genome: np.ndarray,
    size: int = 32,
    steps: int = 60,
    seeds: tuple[int, ...] = (0, 1, 2),
    density: float = 0.22,
) -> np.ndarray:
    """
    Objectives to MAXIMIZE: [structure, activity, simplicity].
    """
    genome = repair(genome)
    birth, survive = decode(genome)

    if not birth.any() and not survive.any():
        return np.array([0.0, 0.0, simplicity(genome)], dtype=float)

    # hard soft-caps already in repair; extra penalty if still dense rules slip through
    if int(birth.sum()) > 3 or int(survive.sum()) > 3:
        return np.array([0.02, 0.02, simplicity(genome)], dtype=float)

    structs, acts = [], []
    kinds = ("noise", "r_pentomino", "cross", "row")
    for i, s in enumerate(seeds):
        rng = np.random.default_rng(s)
        kind = kinds[i % len(kinds)]
        if kind == "noise":
            hist = simulate(
                birth, survive, size=size, steps=steps, density=density, seed=s
            )
        else:
            hist = simulate(
                birth,
                survive,
                size=size,
                steps=steps,
                seed=s,
                initial=_seed_pattern(size, kind, rng),
            )
        structs.append(structure_score(hist))
        acts.append(activity_score(hist))

    return np.array(
        [float(np.mean(structs)), float(np.mean(acts)), simplicity(genome)],
        dtype=float,
    )


OBJECTIVE_NAMES = ("structure", "activity", "simplicity")
