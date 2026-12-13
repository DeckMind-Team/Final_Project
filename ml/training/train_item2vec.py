"""Train Item2Vec on all usable decks and save it for the backend engine.

    python -m ml.training.train_item2vec --decks data/exports/decks_export.csv \
        --out ml/models/item2vec.npz --dim 64

Use the hyper-parameters the harness picked on the validation split (results run_info.json,
"chosen_params"). The saved file is read by ml/engine/item2vec_engine.py.
"""

from __future__ import annotations

import argparse
import time

from ml.preprocessing.decks import load_decks
from ml.training.item2vec import Item2Vec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decks", required=True)
    ap.add_argument("--out", default="ml/models/item2vec.npz")
    ap.add_argument("--dim", type=int, default=64)
    ap.add_argument("--neg-shift", type=float, default=1.0)
    ap.add_argument("--backend", default="auto", choices=["auto", "gensim", "ppmi"])
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)
    decks = load_decks(args.decks)
    t0 = time.perf_counter()
    model = Item2Vec(dim=args.dim, neg_shift=args.neg_shift, backend=args.backend, seed=args.seed).fit(decks)
    print(f"trained on {len(decks)} decks, {len(model.vocab)} cards, backend={model.backend_used}, "
          f"{time.perf_counter() - t0:.1f}s")
    model.save(args.out)
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
