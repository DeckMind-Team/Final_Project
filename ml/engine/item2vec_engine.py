"""Item2Vec recommender with the same signature as engine/baseline.py, for the backend.

To switch the API to it, change one line in ml/engine/recommender.py:
    from .item2vec_engine import recommend
It needs ml/models/item2vec.npz (python -m ml.training.train_item2vec ...). If the file is
missing or none of the deck's cards are in the model, it falls back to the SQL baseline.
"""

from __future__ import annotations

import os
from functools import lru_cache

from ml.training.item2vec import Item2Vec

from . import baseline

MODEL_PATH = os.environ.get("DECKMIND_ITEM2VEC", os.path.join(os.path.dirname(__file__), "..", "models", "item2vec.npz"))


@lru_cache(maxsize=1)
def _model(path: str = MODEL_PATH) -> Item2Vec | None:
    return Item2Vec.load(path) if os.path.exists(path) else None


def recommend(conn, known_main_ids: list[int], exclude_ids: set[int], limit: int) -> list[dict]:
    model = _model()
    if model is None or model.deck_vector(known_main_ids) is None:
        return baseline.recommend(conn, known_main_ids, exclude_ids, limit)
    ranked = model.recommend(known_main_ids, limit, exclude=set(exclude_ids))
    scores = model.scores(known_main_ids)
    drivers = {c: [v for v, _ in model.explain(known_main_ids, c, n=2)] for c in ranked}
    ids = sorted({*ranked, *(v for vs in drivers.values() for v in vs)})
    with conn.cursor() as cur:
        cur.execute("SELECT card_id, name FROM cards WHERE card_id = ANY(%s)", (ids,))
        names = {r["card_id"]: r["name"] for r in cur.fetchall()}
    out = []
    for c in ranked:
        because = " and ".join(names.get(v, str(v)) for v in drivers[c])
        out.append({
            "card_id": c,
            "name": names.get(c, str(c)),
            "score": round(float(scores[c]), 4),
            "reason": f"Plays like {because} in your deck (Item2Vec similarity {scores[c]:.2f}).",
        })
    return out
