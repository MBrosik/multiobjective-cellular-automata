"""Hand-crafted seeds that look good in demos / presentations."""

from __future__ import annotations

import numpy as np


def blank(size: int) -> np.ndarray:
    return np.zeros((size, size), dtype=np.uint8)


def place(grid: np.ndarray, pattern: np.ndarray, y: int, x: int) -> None:
    h, w = pattern.shape
    gh, gw = grid.shape
    for i in range(h):
        for j in range(w):
            if pattern[i, j]:
                grid[(y + i) % gh, (x + j) % gw] = 1


def glider() -> np.ndarray:
    return np.array(
        [
            [0, 1, 0],
            [0, 0, 1],
            [1, 1, 1],
        ],
        dtype=np.uint8,
    )


def blinker() -> np.ndarray:
    return np.array([[1, 1, 1]], dtype=np.uint8)


def toad() -> np.ndarray:
    return np.array(
        [
            [0, 1, 1, 1],
            [1, 1, 1, 0],
        ],
        dtype=np.uint8,
    )


def beacon() -> np.ndarray:
    return np.array(
        [
            [1, 1, 0, 0],
            [1, 1, 0, 0],
            [0, 0, 1, 1],
            [0, 0, 1, 1],
        ],
        dtype=np.uint8,
    )


def pulsar() -> np.ndarray:
    """Classic period-3 pulsar."""
    p = np.zeros((15, 15), dtype=np.uint8)
    for y, xs in (
        (0, (2, 3, 4, 8, 9, 10)),
        (5, (2, 3, 4, 8, 9, 10)),
        (7, (2, 3, 4, 8, 9, 10)),
        (12, (2, 3, 4, 8, 9, 10)),
    ):
        for x in xs:
            p[y, x] = 1
    for x, ys in (
        (0, (2, 3, 4, 8, 9, 10)),
        (5, (2, 3, 4, 8, 9, 10)),
        (7, (2, 3, 4, 8, 9, 10)),
        (12, (2, 3, 4, 8, 9, 10)),
    ):
        for y in ys:
            p[y, x] = 1
    return p


def r_pentomino() -> np.ndarray:
    return np.array(
        [
            [0, 1, 1],
            [1, 1, 0],
            [0, 1, 0],
        ],
        dtype=np.uint8,
    )


def lwss() -> np.ndarray:
    """Lightweight spaceship."""
    return np.array(
        [
            [0, 1, 0, 0, 1],
            [1, 0, 0, 0, 0],
            [1, 0, 0, 0, 1],
            [1, 1, 1, 1, 0],
        ],
        dtype=np.uint8,
    )


def make_scene(size: int, name: str) -> np.ndarray:
    grid = blank(size)
    cy, cx = size // 2, size // 2
    if name == "glider":
        place(grid, glider(), cy - 1, cx - 1)
    elif name == "gliders":
        place(grid, glider(), 5, 5)
        place(grid, glider(), 5, size // 2)
        place(grid, glider(), size // 2, 5)
    elif name == "blinker":
        place(grid, blinker(), cy, cx - 1)
    elif name == "toad":
        place(grid, toad(), cy, cx - 2)
    elif name == "beacon":
        place(grid, beacon(), cy - 2, cx - 2)
    elif name == "pulsar":
        place(grid, pulsar(), cy - 7, cx - 7)
    elif name == "r_pentomino":
        place(grid, r_pentomino(), cy - 1, cx - 1)
    elif name == "lwss":
        place(grid, lwss(), cy - 2, 4)
    elif name == "mixed":
        place(grid, glider(), 4, 4)
        place(grid, blinker(), 8, size - 10)
        place(grid, beacon(), size - 12, 6)
        place(grid, lwss(), size // 2, 3)
    else:
        place(grid, r_pentomino(), cy - 1, cx - 1)
    return grid
