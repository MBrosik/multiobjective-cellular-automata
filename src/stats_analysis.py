"""Simple statistical comparison between methods (as required by the course)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import stats


def hypervolume_2d(points: np.ndarray, ref: tuple[float, float] = (0.0, 0.0)) -> float:
    """
    2D hypervolume for maximization w.r.t. a dominated reference point.
    Uses first two objectives.
    """
    pts = points[:, :2].copy()
    keep = []
    for i, p in enumerate(pts):
        dominated = False
        for j, q in enumerate(pts):
            if i == j:
                continue
            if np.all(q >= p) and np.any(q > p):
                dominated = True
                break
        if not dominated:
            keep.append(p)
    if not keep:
        return 0.0
    pts = np.array(keep)
    order = np.argsort(pts[:, 0])
    pts = pts[order]
    hv = 0.0
    x_prev = ref[0]
    for i in range(len(pts)):
        max_y = float(np.max(pts[i:, 1]))
        width = max(0.0, float(pts[i, 0]) - x_prev)
        height = max(0.0, max_y - ref[1])
        hv += width * height
        x_prev = float(pts[i, 0])
    return float(hv)


def summarize_runs(
    nsga_scores: list[float],
    ga_scores: list[float],
    out_path: Path | None = None,
) -> dict:
    """
    Compare NSGA-II vs Weighted-GA using paired Wilcoxon / sign-test style analysis.
    scores: one scalar per independent run (e.g. hypervolume or best interestingness).
    """
    a = np.asarray(nsga_scores, dtype=float)
    b = np.asarray(ga_scores, dtype=float)
    assert len(a) == len(b) and len(a) >= 2

    diff = a - b
    # Wilcoxon signed-rank (paired); falls back gracefully on ties
    try:
        w_stat, w_p = stats.wilcoxon(a, b, alternative="two-sided", zero_method="wilcox")
    except ValueError:
        w_stat, w_p = float("nan"), float("nan")

    # Sign test: count +/− differences
    pos = int(np.sum(diff > 0))
    neg = int(np.sum(diff < 0))
    ties = int(np.sum(diff == 0))
    n_eff = pos + neg
    if n_eff > 0:
        sign_p = float(stats.binomtest(pos, n_eff, 0.5).pvalue)
    else:
        sign_p = float("nan")

    summary = {
        "nsga_mean": float(np.mean(a)),
        "nsga_std": float(np.std(a, ddof=1)),
        "ga_mean": float(np.mean(b)),
        "ga_std": float(np.std(b, ddof=1)),
        "wilcoxon_stat": float(w_stat),
        "wilcoxon_p": float(w_p),
        "sign_pos": pos,
        "sign_neg": neg,
        "sign_ties": ties,
        "sign_p": sign_p,
    }

    lines = [
        "Statistical comparison: NSGA-II vs Weighted-GA",
        "=" * 50,
        f"NSGA-II:     mean={summary['nsga_mean']:.4f}  std={summary['nsga_std']:.4f}",
        f"Weighted-GA: mean={summary['ga_mean']:.4f}  std={summary['ga_std']:.4f}",
        "",
        f"Wilcoxon signed-rank: stat={summary['wilcoxon_stat']:.4f}, p={summary['wilcoxon_p']:.4g}",
        f"Sign test: +{pos} / -{neg} (ties={ties}), p={summary['sign_p']:.4g}",
        "",
        "Note: the goal is a correct, simple analysis — not necessarily a significant effect.",
    ]
    text = "\n".join(lines)
    if out_path is not None:
        out_path.write_text(text, encoding="utf-8")
    return summary
