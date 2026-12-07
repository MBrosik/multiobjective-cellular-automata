"""Plots and animations for evolved cellular automata."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import animation
from matplotlib.colors import ListedColormap

from .ca import simulate
from .evolution import Individual, RunResult
from .fitness import OBJECTIVE_NAMES
from .genome import decode, genome_to_rule_string


def plot_pareto(
    results: list[RunResult],
    out_path: Path,
    obj_x: int = 0,
    obj_y: int = 1,
) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    markers = {"NSGA-II": "o", "Weighted-GA": "s"}
    for res in results:
        pts = np.vstack([ind.objectives for ind in res.pareto_front])
        ax.scatter(
            pts[:, obj_x],
            pts[:, obj_y],
            label=f"{res.method} (seed {res.seed})",
            alpha=0.75,
            marker=markers.get(res.method, "o"),
            s=55,
        )
    ax.set_xlabel(OBJECTIVE_NAMES[obj_x])
    ax.set_ylabel(OBJECTIVE_NAMES[obj_y])
    ax.set_title("Pareto front — evolved CA rules")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_convergence(results: list[RunResult], out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    for res in results:
        ax.plot(res.history_best, label=f"{res.method} best (s{res.seed})", linewidth=2)
        ax.plot(
            res.history_mean,
            label=f"{res.method} mean (s{res.seed})",
            linestyle="--",
            alpha=0.7,
        )
    ax.set_xlabel("Generation")
    ax.set_ylabel("Tracked objective / scalar")
    ax.set_title("Convergence")
    ax.legend(fontsize=7, ncol=2)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def _demo_initial(size: int, mode: str, seed: int) -> np.ndarray | None:
    """Compact / pretty seeds for clearer GIFs."""
    if mode == "noise":
        return None
    from .patterns import make_scene

    pretty = {
        "r_pentomino",
        "glider",
        "gliders",
        "blinker",
        "toad",
        "beacon",
        "pulsar",
        "lwss",
        "mixed",
    }
    if mode in pretty:
        return make_scene(size, mode)

    rng = np.random.default_rng(seed)
    grid = np.zeros((size, size), dtype=np.uint8)
    cy, cx = size // 2, size // 2
    if mode == "row":
        grid[cy, cx - 4 : cx + 5] = 1
    else:  # cross
        grid[cy - 3 : cy + 4, cx] = 1
        grid[cy, cx - 3 : cx + 4] = 1
    for _ in range(3):
        grid[rng.integers(0, size // 4), rng.integers(0, size // 4)] = 1
    return grid


def animate_rule(
    genome: np.ndarray,
    out_path: Path,
    size: int = 48,
    steps: int = 80,
    seed: int = 42,
    interval: int = 120,
    init: str = "r_pentomino",
    density: float = 0.18,
    title: str | None = None,
) -> str:
    birth, survive = decode(genome)
    initial = _demo_initial(size, init, seed)
    history = simulate(
        birth,
        survive,
        size=size,
        steps=steps,
        seed=seed,
        density=density,
        initial=initial,
    )
    rule = genome_to_rule_string(genome)
    label = title or rule

    cmap = ListedColormap(["#0b1020", "#5eead4"])
    fig, ax = plt.subplots(figsize=(5, 5))
    im = ax.imshow(history[0], cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
    ax.set_title(label)
    ax.axis("off")

    def update(frame: int):
        im.set_data(history[frame])
        ax.set_title(f"{label}  t={frame}")
        return (im,)

    anim = animation.FuncAnimation(
        fig, update, frames=len(history), interval=interval, blit=True
    )
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    anim.save(str(out_path), writer="pillow", fps=max(1, 1000 // interval))
    plt.close(fig)
    return rule


def save_grid_montage(
    individuals: list[Individual],
    out_path: Path,
    n: int = 6,
    size: int = 40,
    steps: int = 50,
    seed: int = 7,
) -> None:
    """Show final CA state for top-n unique rules from a front."""
    uniq: list[Individual] = []
    seen: set[str] = set()
    for ind in individuals:
        r = genome_to_rule_string(ind.genome)
        if r in seen:
            continue
        seen.add(r)
        uniq.append(ind)
        if len(uniq) >= n:
            break
    picks = uniq

    cols = min(3, max(1, len(picks)))
    rows = int(np.ceil(len(picks) / cols)) if picks else 1
    fig, axes = plt.subplots(rows, cols, figsize=(3.2 * cols, 3.2 * rows))
    axes = np.array(axes).reshape(-1)
    cmap = ListedColormap(["#0b1020", "#fbbf24"])

    for ax, ind in zip(axes, picks):
        birth, survive = decode(ind.genome)
        initial = _demo_initial(size, "r_pentomino", seed)
        hist = simulate(
            birth, survive, size=size, steps=steps, seed=seed, initial=initial
        )
        ax.imshow(hist[-1], cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
        rule = genome_to_rule_string(ind.genome)
        objs = ", ".join(f"{v:.2f}" for v in ind.objectives)  # type: ignore[union-attr]
        ax.set_title(f"{rule}\n[{objs}]", fontsize=8)
        ax.axis("off")
    for ax in axes[len(picks) :]:
        ax.axis("off")
    fig.suptitle("Evolved rules — final grid snapshot (from R-pentomino)", fontsize=12)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def interactive_demo(genome: np.ndarray | None = None, size: int = 60, steps: int = 120) -> None:
    """Live matplotlib window playing an evolved (or Conway) rule."""
    from .ca import KNOWN_RULES, parse_bs_rule
    from .genome import encode

    if genome is None:
        b, s = parse_bs_rule(KNOWN_RULES["conway"])
        birth = np.array([i in b for i in range(9)], dtype=np.uint8)
        survive = np.array([i in s for i in range(9)], dtype=np.uint8)
        genome = encode(birth, survive)

    birth, survive = decode(genome)
    history = simulate(birth, survive, size=size, steps=steps, seed=123)
    rule = genome_to_rule_string(genome)

    fig, ax = plt.subplots(figsize=(6, 6))
    cmap = ListedColormap(["#111827", "#34d399"])
    im = ax.imshow(history[0], cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
    ax.set_title(rule)
    ax.axis("off")

    def update(frame: int):
        im.set_data(history[frame % len(history)])
        ax.set_title(f"{rule}  t={frame % len(history)}")
        return (im,)

    _ = animation.FuncAnimation(fig, update, frames=len(history), interval=60, blit=True)
    plt.show()
