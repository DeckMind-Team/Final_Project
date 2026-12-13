"""Error analysis for §6.4: where does each model miss hidden cards?

    python -m ml.evaluation.error_analysis --run ml/results/tcg_time \
        --clusters ml/results/clusters/assignments.csv --cards data/exports/cards_export.csv --k 20

Reads per_hidden.csv from a harness run and reports Recall@K (share of hidden cards found in
the top K) by slice:
  card_role    staple (played in >= --staple share of training decks) / regular / unseen in training
  card_kind    monster / spell / trap (needs --cards)
  cluster      deck cluster from cluster_decks.py (needs --clusters); -1 = noise / rogue decks
plus the most often missed cards per model. Writes error_analysis.csv and error_analysis.md
into the run folder.
"""

from __future__ import annotations

import argparse
import os

import pandas as pd


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, help="folder written by ml.evaluation.evaluate")
    ap.add_argument("--k", type=int, default=20)
    ap.add_argument("--staple", type=float, default=0.30)
    ap.add_argument("--clusters", help="assignments.csv from ml.clustering.cluster_decks")
    ap.add_argument("--cards", help="cards_export.csv (card_id, name, kind) for names and card kind")
    ap.add_argument("--top-missed", type=int, default=10)
    args = ap.parse_args(argv)

    h = pd.read_csv(os.path.join(args.run, "per_hidden.csv"))
    h["found"] = (h["rank"] > 0) & (h["rank"] <= args.k)
    h["card_role"] = "regular"
    h.loc[h.train_pop >= args.staple, "card_role"] = "staple"
    h.loc[h.train_pop == 0, "card_role"] = "unseen in training"

    names = {}
    if args.cards:
        cards = pd.read_csv(args.cards)
        names = dict(zip(cards.card_id, cards.name, strict=True))
        if "kind" in cards.columns:
            h = h.merge(cards[["card_id", "kind"]].rename(columns={"kind": "card_kind"}), on="card_id", how="left")
    if args.clusters:
        cl = pd.read_csv(args.clusters, usecols=["deck_id", "cluster"])
        h["deck_id"] = h["deck_id"].astype(str)
        cl["deck_id"] = cl["deck_id"].astype(str)
        h = h.merge(cl, on="deck_id", how="left")
        h["cluster"] = h["cluster"].fillna(-2).astype(int)   # -2 = deck not in the clustering run

    slices = [c for c in ("card_role", "card_kind", "cluster") if c in h.columns]
    out, lines = [], [f"Recall@{args.k} by slice (share of hidden cards found in the top {args.k}).", ""]
    for col in slices:
        t = h.groupby(["model", col]).agg(n_hidden=("found", "size"), recall=("found", "mean")).reset_index()
        t.insert(1, "slice", col)
        t = t.rename(columns={col: "value"})
        out.append(t)
        wide = t.pivot(index="value", columns="model", values="recall")
        counts = t.groupby("value")["n_hidden"].max()
        lines += [f"### By {col}", "", "| " + col + " | n hidden | " + " | ".join(wide.columns) + " |",
                  "| --- | --- | " + " | ".join("---" for _ in wide.columns) + " |"]
        for v, row in wide.iterrows():
            lines.append(f"| {v} | {counts[v]} | " + " | ".join(f"{x:.3f}" for x in row.values) + " |")
        lines.append("")

    lines += [f"### Most often missed hidden cards (not in top {args.k})", ""]
    for m, g in h[~h.found].groupby("model"):
        top = g.card_id.value_counts().head(args.top_missed)
        lines.append(f"- **{m}**: " + "; ".join(f"{names.get(c, c)} ({n}×)" for c, n in top.items()))
    pd.concat(out).to_csv(os.path.join(args.run, "error_analysis.csv"), index=False)
    with open(os.path.join(args.run, "error_analysis.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
