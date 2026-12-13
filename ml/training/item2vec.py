"""Item2Vec card embeddings (Barkan & Koenigstein, 2016) and a nearest-neighbour recommender.

Each training deck is a "sentence" of its unique Main Deck cards. Order inside a deck means
nothing, so the context window covers the whole deck (Item2Vec's set-level context) and the
card order is reshuffled every epoch.

Two back-ends:
  gensim   skip-gram with negative sampling (the method in the paper) - used when gensim is
           installed (`pip install gensim`, see ml/requirements.txt)
  ppmi     truncated SVD of the shifted positive PMI matrix of card co-occurrence. Levy &
           Goldberg (2014) show SGNS implicitly factorises this matrix, so it is a fast,
           deterministic stand-in when gensim is not available. Report which one you used.

Recommendation for a partial deck V:
  deck vector  u = mean of the unit vectors of the cards in V
  score(c)     = cos(u, e_c)
Explanation: the visible cards whose vectors are closest to the recommended card.
"""

from __future__ import annotations

import random

import numpy as np
from scipy import sparse
from sklearn.utils.extmath import randomized_svd

from .baselines import Recommender


class Item2Vec(Recommender):
    name = "item2vec"

    def __init__(
        self,
        dim: int = 64,
        backend: str = "auto",
        epochs: int = 30,
        negative: int = 10,
        min_count: int = 2,
        neg_shift: float = 1.0,
        seed: int = 0,
    ):
        self.dim = dim
        self.backend = backend
        self.epochs = epochs
        self.negative = negative
        self.min_count = min_count
        self.neg_shift = neg_shift
        self.seed = seed

    # ---------------------------------------------------------------- training
    def fit(self, decks):
        backend = self.backend
        if backend == "auto":
            try:
                import gensim  # noqa: F401

                backend = "gensim"
            except ImportError:
                backend = "ppmi"
        self.backend_used = backend
        if backend == "gensim":
            vocab, vecs = self._fit_gensim(decks)
        elif backend == "ppmi":
            vocab, vecs = self._fit_ppmi(decks)
        else:
            raise ValueError(f"unknown backend {backend!r}")
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        self.vocab = np.array(vocab)
        self.col = {c: i for i, c in enumerate(vocab)}
        self.emb = (vecs / np.maximum(norms, 1e-9)).astype(np.float32)
        return self

    def _fit_gensim(self, decks):
        from gensim.models import Word2Vec

        rng = random.Random(self.seed)
        sentences = []
        for _ in range(self.epochs):  # reshuffle order every pass: order carries no meaning
            for d in decks:
                s = [str(c) for c in d.cards]
                rng.shuffle(s)
                sentences.append(s)
        longest = max(len(d.cards) for d in decks)
        model = Word2Vec(
            sentences,
            vector_size=self.dim,
            window=longest,
            sg=1,
            negative=self.negative,
            min_count=self.min_count * self.epochs,
            epochs=1,
            seed=self.seed,
            workers=1,
        )
        vocab = [int(w) for w in model.wv.index_to_key]
        return vocab, np.stack([model.wv[str(c)] for c in vocab])

    def _fit_ppmi(self, decks):
        from collections import Counter

        counts = Counter(c for d in decks for c in d.cards)
        vocab = sorted(c for c, n in counts.items() if n >= self.min_count)
        col = {c: i for i, c in enumerate(vocab)}
        rows, cols = [], []
        for i, d in enumerate(decks):
            for c in d.cards:
                if c in col:
                    rows.append(i)
                    cols.append(col[c])
        x = sparse.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(decks), len(vocab)))
        co = (x.T @ x).toarray()
        np.fill_diagonal(co, 0)
        total = co.sum()
        p_c = co.sum(axis=1) / total
        with np.errstate(divide="ignore", invalid="ignore"):
            pmi = np.log((co / total) / np.outer(p_c, p_c)) - np.log(self.neg_shift)
        ppmi = np.where(np.isfinite(pmi) & (pmi > 0), pmi, 0.0)
        dim = min(self.dim, len(vocab) - 1)
        u, s, _ = randomized_svd(ppmi, n_components=dim, random_state=self.seed)
        return vocab, u * np.sqrt(s)

    # ----------------------------------------------------------- recommending
    def deck_vector(self, cards) -> np.ndarray | None:
        idx = [self.col[c] for c in cards if c in self.col]
        if not idx:
            return None
        v = self.emb[idx].mean(axis=0)
        return v / max(np.linalg.norm(v), 1e-9)

    def scores(self, visible):
        u = self.deck_vector(visible)
        if u is None:
            return {}
        return dict(zip(self.vocab.tolist(), (self.emb @ u).tolist(), strict=True))

    def explain(self, visible, card_id, n=3):
        if card_id not in self.col:
            return []
        e = self.emb[self.col[card_id]]
        contrib = [(v, float(self.emb[self.col[v]] @ e)) for v in visible if v in self.col]
        return sorted(contrib, key=lambda t: -t[1])[:n]

    def neighbours(self, card_id: int, n: int = 10) -> list[tuple[int, float]]:
        """Model-level explanation: the cards that 'play like' this one."""
        if card_id not in self.col:
            return []
        sims = self.emb @ self.emb[self.col[card_id]]
        order = np.argsort(-sims)
        return [(int(self.vocab[i]), float(sims[i])) for i in order if self.vocab[i] != card_id][:n]

    # ------------------------------------------------------------ persistence
    def save(self, path: str) -> None:
        np.savez_compressed(path, card_ids=self.vocab, vectors=self.emb, backend=self.backend_used, dim=self.dim)

    @classmethod
    def load(cls, path: str) -> Item2Vec:
        z = np.load(path, allow_pickle=False)
        m = cls(dim=int(z["dim"]))
        m.backend_used = str(z["backend"])
        m.vocab = z["card_ids"]
        m.col = {int(c): i for i, c in enumerate(m.vocab.tolist())}
        m.emb = z["vectors"]
        return m


class Item2VecHybrid(Item2Vec):
    """Optional: blend Item2Vec similarity with co-occurrence (both min-max scaled).

    alpha=1 is pure Item2Vec, alpha=0 is pure co-occurrence. Tune alpha on the validation split.
    """

    name = "item2vec_hybrid"

    def __init__(self, alpha: float = 0.5, **kw):
        super().__init__(**kw)
        self.alpha = alpha

    def fit(self, decks):
        from .baselines import CoOccurrence

        super().fit(decks)
        self.cooc = CoOccurrence().fit(decks)
        return self

    def scores(self, visible):
        a, b = super().scores(visible), self.cooc.scores(visible)

        def scale(d):
            if not d:
                return {}
            lo, hi = min(d.values()), max(d.values())
            return {k: (v - lo) / (hi - lo + 1e-12) for k, v in d.items()}

        a, b = scale(a), scale(b)
        return {c: self.alpha * a.get(c, 0.0) + (1 - self.alpha) * b.get(c, 0.0) for c in set(a) | set(b)}
