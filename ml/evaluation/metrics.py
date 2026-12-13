"""Offline metrics for hidden-card recovery. Formal definitions (LaTeX) are in
docs/reports/interim/sections/03_metrics_reut.md; keep the two in sync.

Notation for one test deck d: V_d visible cards, H_d hidden cards, R_d^K the top-K list.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence


def recall_at_k(ranked: Sequence[int], hidden: set[int], k: int) -> float:
    """|R^K ∩ H| / |H|."""
    if not hidden:
        return float("nan")
    return len(set(ranked[:k]) & hidden) / len(hidden)


def hit_at_k(ranked: Sequence[int], hidden: set[int], k: int) -> float:
    """1 if at least one hidden card is in the top K."""
    return float(bool(set(ranked[:k]) & hidden))


def ndcg_at_k(ranked: Sequence[int], hidden: set[int], k: int) -> float:
    """Binary-relevance NDCG: DCG = sum_i rel_i / log2(i + 1), i = 1..K; IDCG puts all
    min(|H|, K) hidden cards first."""
    if not hidden:
        return float("nan")
    dcg = sum(1.0 / math.log2(i + 2) for i, c in enumerate(ranked[:k]) if c in hidden)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(min(len(hidden), k)))
    return dcg / idcg


def legal_rate(ranked: Sequence[int], k: int, forbidden: set[int]) -> float:
    """Share of the top-K that may legally be added (here: not Forbidden on the event date).
    Measured on the *raw* model output, before the rule filter removes illegal cards."""
    top = ranked[:k]
    if not top:
        return float("nan")
    return sum(c not in forbidden for c in top) / len(top)


def catalog_coverage(all_lists: Iterable[Sequence[int]], k: int, catalog_size: int) -> float:
    """Distinct cards recommended across all test decks / cards that could be recommended."""
    seen: set[int] = set()
    for r in all_lists:
        seen.update(r[:k])
    return len(seen) / catalog_size if catalog_size else float("nan")


def mean_popularity(ranked: Sequence[int], k: int, pop: dict[int, float]) -> float:
    """Average training-deck share of the recommended cards (popularity bias, lower = less biased)."""
    top = ranked[:k]
    if not top:
        return float("nan")
    return sum(pop.get(c, 0.0) for c in top) / len(top)
