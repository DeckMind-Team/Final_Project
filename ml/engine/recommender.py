"""Stable entry point the backend calls for recommendations.

Points at the Item2Vec engine (ml/engine/item2vec_engine.py), which itself
falls back to the popularity/co-occurrence baseline (ml/engine/baseline.py)
per deck when ml/models/item2vec.npz is missing or none of the deck's known
cards are in the trained vocabulary. When the DAE (or any later model) is
ready, point this import at that instead — backend/app code never needs to
change, only this one line.
"""

from .item2vec_engine import recommend

__all__ = ["recommend"]
