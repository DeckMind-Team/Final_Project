"""Paired significance tests between two models on the same test decks and masks.

Both models are scored on identical (deck, seed, mask) cases, so differences are paired.
  wilcoxon          paired Wilcoxon signed-rank test on per-deck differences
  paired_bootstrap  95% CI of the mean difference, resampling decks with replacement
  holm              Holm-Bonferroni adjustment across several K values (or metrics)
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def wilcoxon(a: np.ndarray, b: np.ndarray) -> float:
    """Two-sided p-value for H0: median(a - b) = 0. Returns 1.0 if all differences are zero."""
    diff = np.asarray(a, float) - np.asarray(b, float)
    diff = diff[~np.isnan(diff)]
    if diff.size == 0 or np.all(diff == 0):
        return 1.0
    return float(stats.wilcoxon(diff, zero_method="wilcox", alternative="two-sided").pvalue)


def paired_bootstrap(
    a: np.ndarray, b: np.ndarray, n_boot: int = 10_000, seed: int = 0, level: float = 0.95
) -> tuple[float, float, float]:
    """(mean difference a - b, lower, upper) with a percentile bootstrap CI over decks."""
    diff = np.asarray(a, float) - np.asarray(b, float)
    diff = diff[~np.isnan(diff)]
    if diff.size == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, diff.size, size=(n_boot, diff.size))
    boots = diff[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return float(diff.mean()), float(lo), float(hi)


def holm(pvalues: list[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, same order as the input."""
    m = len(pvalues)
    order = np.argsort(pvalues)
    adjusted = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvalues[i])
        adjusted[i] = min(1.0, running)
    return adjusted.tolist()


def mean_ci(values: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    """Mean and half-width of a t-based CI (used across seeds)."""
    v = np.asarray(values, float)
    v = v[~np.isnan(v)]
    if v.size < 2:
        return (float(v.mean()) if v.size else float("nan")), float("nan")
    half = stats.t.ppf((1 + level) / 2, v.size - 1) * v.std(ddof=1) / np.sqrt(v.size)
    return float(v.mean()), float(half)
