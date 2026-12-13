"""Cluster decks (meta / archetype discovery): deck vectors -> UMAP -> HDBSCAN.

    python -m ml.clustering.cluster_decks --decks data/exports/decks_export.csv \
        --out ml/results/clusters --min-cluster-size 5

Deck vector = mean of its cards' Item2Vec vectors (trained here on all decks: clustering is
descriptive, not part of the hidden-card test). UMAP is used when `umap-learn` is installed,
otherwise PCA (say which in the report). HDBSCAN comes from scikit-learn >= 1.3.

Outputs in --out:
  assignments.csv     deck_id, cluster (-1 = noise), source archetype label, 2-D coordinates
  profiles.csv        per cluster: size, top label, the cards most specific to it (lift)
  cluster_metrics.json  n_clusters, noise share, silhouette, DBCV (if `hdbscan` installed),
                        ARI / NMI against source archetype labels (when labels exist)
  clusters_2d.png     the 2-D map for the report
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.cluster import HDBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import (
    adjusted_rand_score,
    normalized_mutual_info_score,
    silhouette_score,
)

from ml.preprocessing.decks import load_decks
from ml.training.item2vec import Item2Vec


def reduce(x: np.ndarray, n: int, seed: int) -> tuple[np.ndarray, str]:
    try:
        import umap

        r = umap.UMAP(n_components=n, n_neighbors=15, min_dist=0.0, metric="cosine", random_state=seed)
        return r.fit_transform(x), "umap"
    except ImportError:
        return PCA(n_components=min(n, x.shape[1]), random_state=seed).fit_transform(x), "pca"


def dbcv(x: np.ndarray, labels: np.ndarray) -> float | None:
    try:
        from hdbscan.validity import validity_index

        mask = labels >= 0
        if len(set(labels[mask])) < 2:
            return None
        return float(validity_index(x[mask].astype(np.float64), labels[mask]))
    except (ImportError, ValueError):  # package missing or degenerate input
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decks", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-cluster-size", type=int, default=5)
    ap.add_argument("--dims", type=int, default=10, help="dimensions UMAP/PCA reduces to before HDBSCAN")
    ap.add_argument("--item2vec-backend", default="auto", choices=["auto", "gensim", "ppmi"])
    ap.add_argument("--card-names", help="cards_export.csv, to put card names in profiles.csv")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)
    os.makedirs(args.out, exist_ok=True)

    decks = load_decks(args.decks)
    model = Item2Vec(backend=args.item2vec_backend, seed=args.seed).fit(decks)
    keep = [d for d in decks if model.deck_vector(d.cards) is not None]
    x = np.stack([model.deck_vector(d.cards) for d in keep])

    z, method = reduce(x, args.dims, args.seed)
    labels = HDBSCAN(min_cluster_size=args.min_cluster_size, copy=True).fit_predict(z)
    xy, _ = reduce(x, 2, args.seed)

    names = {}
    if args.card_names:
        cards = pd.read_csv(args.card_names, usecols=["card_id", "name"])
        names = dict(zip(cards.card_id, cards.name, strict=True))

    # ---- metrics
    mask = labels >= 0
    n_clusters = len(set(labels[mask]))
    m = {
        "n_decks": len(keep),
        "reduction": method,
        "item2vec_backend": model.backend_used,
        "min_cluster_size": args.min_cluster_size,
        "n_clusters": n_clusters,
        "noise_share": float(1 - mask.mean()),
        "silhouette_non_noise": float(silhouette_score(z[mask], labels[mask])) if n_clusters >= 2 else None,
        "dbcv": dbcv(z, labels),
    }
    gold = [d.archetype_label for d in keep]
    if sum(g is not None for g in gold) >= 0.5 * len(keep):
        idx = [i for i, g in enumerate(gold) if g is not None]
        m["ari_vs_source_labels"] = float(adjusted_rand_score([gold[i] for i in idx], labels[idx]))
        m["nmi_vs_source_labels"] = float(normalized_mutual_info_score([gold[i] for i in idx], labels[idx]))

    # ---- assignments and profiles (model-level explanation of each cluster)
    pd.DataFrame({
        "deck_id": [d.deck_id for d in keep], "cluster": labels, "source_label": gold,
        "dominant_card_archetype": [d.dominant_archetype for d in keep], "x": xy[:, 0], "y": xy[:, 1],
    }).to_csv(os.path.join(args.out, "assignments.csv"), index=False)

    n = len(keep)
    global_freq = Counter(c for d in keep for c in d.cards)
    profiles = []
    for c_id in sorted(set(labels.tolist())):
        members = [d for d, lab in zip(keep, labels, strict=True) if lab == c_id]
        freq = Counter(c for d in members for c in d.cards)
        lift = {c: (f / len(members)) / (global_freq[c] / n) for c, f in freq.items() if f / len(members) >= 0.5}
        top = sorted(lift, key=lambda c: (-lift[c], -freq[c]))[:8]
        labels_here = Counter(d.archetype_label or d.dominant_archetype for d in members).most_common(1)
        profiles.append({
            "cluster": c_id, "size": len(members), "top_label": labels_here[0][0] if labels_here else None,
            "signature_cards": "; ".join(f"{names.get(c, c)} ({freq[c] / len(members):.0%}, lift {lift[c]:.1f})" for c in top),
        })
    pd.DataFrame(profiles).to_csv(os.path.join(args.out, "profiles.csv"), index=False)
    with open(os.path.join(args.out, "cluster_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(m, f, indent=2)

    # ---- figure
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 5.5), dpi=150)
    ax.scatter(xy[~mask, 0], xy[~mask, 1], s=8, c="#bbbbbb", label="noise", linewidths=0)
    cmap = plt.get_cmap("tab20")
    for i, c_id in enumerate(sorted(set(labels[mask].tolist()))):
        sel = labels == c_id
        ax.scatter(xy[sel, 0], xy[sel, 1], s=12, color=cmap(i % 20), linewidths=0, label=f"cluster {c_id}")
    ax.set_title(f"Deck clusters ({method.upper()} + HDBSCAN): {n_clusters} clusters, "
                 f"{m['noise_share']:.0%} noise")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if n_clusters <= 12:
        ax.legend(fontsize=7, frameon=False, loc="best")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "clusters_2d.png"))
    print(json.dumps(m, indent=2))


if __name__ == "__main__":
    main()
