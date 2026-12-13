"""Recommenders behind one small interface, so the harness can compare them fairly.

    model.fit(train_decks)                      # list[Deck]
    model.recommend(visible, k, exclude)        # -> ranked list of card ids
    model.explain(visible, card_id, n=3)        # -> [(visible card, contribution)]

Baselines (formal definitions in docs/reports/interim/sections/03_metrics_reut.md):
  popularity    global share of training decks that play the card
  cooccurrence  sum over visible cards v of #train decks containing both v and c
  archetype     popularity inside training decks of the partial deck's dominant archetype
"""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np
from scipy import sparse

from ml.preprocessing.decks import Deck


class Recommender:
    name = "base"

    def fit(self, decks: list[Deck]) -> Recommender:
        raise NotImplementedError

    def scores(self, visible: list[int]) -> dict[int, float]:
        raise NotImplementedError

    def recommend(self, visible: list[int], k: int, exclude: set[int] | None = None) -> list[int]:
        exclude = set(visible) | (exclude or set())
        s = self.scores(visible)
        ranked = sorted((c for c in s if c not in exclude), key=lambda c: (-s[c], c))
        return ranked[:k]

    def explain(self, visible: list[int], card_id: int, n: int = 3) -> list[tuple[int, float]]:
        return []


class Popularity(Recommender):
    name = "popularity"

    def fit(self, decks):
        n = len(decks)
        counts = Counter(c for d in decks for c in d.cards)
        self.pop = {c: v / n for c, v in counts.items()}
        return self

    def scores(self, visible):
        return self.pop


class CoOccurrence(Recommender):
    """score(c | V) = sum_{v in V} N(v, c), where N(v, c) = #train decks with both cards.

    normalize="cosine" divides N(v, c) by sqrt(N(v) N(c)) to damp staples (ablation only).
    """

    name = "cooccurrence"

    def __init__(self, normalize: str = "count"):
        self.normalize = normalize

    def fit(self, decks):
        vocab = sorted({c for d in decks for c in d.cards})
        self.col = {c: i for i, c in enumerate(vocab)}
        self.vocab = np.array(vocab)
        rows = [i for i, d in enumerate(decks) for _ in d.cards]
        cols = [self.col[c] for d in decks for c in d.cards]
        x = sparse.csr_matrix((np.ones(len(rows), dtype=np.float32), (rows, cols)), shape=(len(decks), len(vocab)))
        co = (x.T @ x).toarray()
        freq = np.diag(co).copy()
        np.fill_diagonal(co, 0)
        if self.normalize == "cosine":
            co = co / np.sqrt(np.outer(freq, freq) + 1e-9)
        self.co = co.astype(np.float32)
        self.freq = freq / max(len(decks), 1)
        return self

    def scores(self, visible):
        idx = [self.col[v] for v in visible if v in self.col]
        if not idx:  # nothing known: fall back to popularity
            return dict(zip(self.vocab.tolist(), self.freq.tolist(), strict=True))
        s = self.co[idx].sum(axis=0) + 1e-6 * self.freq  # popularity breaks ties
        return dict(zip(self.vocab.tolist(), s.tolist(), strict=True))

    def explain(self, visible, card_id, n=3):
        if card_id not in self.col:
            return []
        j = self.col[card_id]
        contrib = [(v, float(self.co[self.col[v], j])) for v in visible if v in self.col]
        return sorted(contrib, key=lambda t: -t[1])[:n]


class ArchetypePopularity(Recommender):
    """Popularity among training decks that share the partial deck's dominant card archetype.

    Uses only the visible cards' archetypes, so nothing about the hidden cards leaks in.
    Falls back to global popularity when no visible card has an archetype.
    """

    name = "archetype"

    def fit(self, decks):
        self.global_pop = Popularity().fit(decks).pop
        self.card_arch: dict[int, str] = {}
        by_arch: dict[str, list[Deck]] = defaultdict(list)
        for d in decks:
            self.card_arch.update(d.card_archetypes)
            a = d.dominant_archetype
            if a:
                by_arch[a].append(d)
        self.arch_pop = {a: Popularity().fit(ds).pop for a, ds in by_arch.items()}
        return self

    def scores(self, visible):
        arch = Counter(self.card_arch[v] for v in visible if v in self.card_arch)
        if not arch:
            return self.global_pop
        top = arch.most_common(1)[0][0]
        local = self.arch_pop.get(top)
        if not local:
            return self.global_pop
        # archetype share first, global popularity as a small tie-breaker
        return {c: local.get(c, 0.0) + 1e-3 * p for c, p in self.global_pop.items()}
