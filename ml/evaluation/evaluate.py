"""Repeatable evaluation harness: hidden-card recovery over several seeds.

    python -m ml.evaluation.evaluate --decks data/exports/decks_export.csv \
        --split grouped --seeds 5 --k 10 20 --out ml/results/hf_grouped
    python -m ml.evaluation.evaluate --decks data/exports/decks_export.csv \
        --banlist data/raw/banlists.csv --split time --seeds 5 --tune --out ml/results/tcg_time

For every seed: split by near-duplicate group (or by date), hide --mask-frac of each test
deck's unique Main Deck cards, ask every model for a ranked list from the visible cards,
drop Forbidden cards (rule filter), and score the list. All models see exactly the same
splits and masks, so per-deck results are paired.

Outputs in --out:
  per_deck.csv       one row per model x seed x test deck x K
  per_hidden.csv     one row per model x seed x hidden card: its rank (0 = not found) - for error analysis
  summary.csv        mean and 95% CI across seeds per model / K / metric
  significance.csv   each model vs --baseline: mean diff, bootstrap CI, Wilcoxon p, Holm p
  tuning.csv         validation scores of the hyper-parameter grid (with --tune)
  results_table.md   the table to paste into the report
  run_info.json      data, split sizes, machine, run times
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from ml.evaluation import metrics as M
from ml.evaluation.significance import holm, mean_ci, paired_bootstrap, wilcoxon
from ml.preprocessing.decks import Deck, forbidden_at, load_banlists, load_decks
from ml.preprocessing.splits import grouped_split, jaccard_groups, mask_deck, time_split
from ml.training.baselines import ArchetypePopularity, CoOccurrence, Popularity
from ml.training.item2vec import Item2Vec, Item2VecHybrid

METRICS = ["recall", "ndcg", "hit", "legal_raw", "popularity"]

# validation grid used with --tune (kept small: the data is small)
GRID = {
    "cooccurrence": [{"normalize": "count"}, {"normalize": "cosine"}],
    "item2vec": [{"dim": d, "neg_shift": s} for d in (32, 64, 128) for s in (1.0, 5.0)],
    "item2vec_hybrid": [{"alpha": a} for a in (0.25, 0.5, 0.75)],
}


def build(name: str, params: dict, seed: int, backend: str):
    if name == "popularity":
        return Popularity()
    if name == "cooccurrence":
        return CoOccurrence(**params)
    if name == "archetype":
        return ArchetypePopularity()
    if name == "item2vec":
        return Item2Vec(seed=seed, backend=backend, **params)
    if name == "item2vec_hybrid":
        return Item2VecHybrid(seed=seed, backend=backend, **params)
    raise ValueError(f"unknown model {name}")


def file_sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def case_rng(seed: int, deck_id: str) -> random.Random:
    """Same mask for a deck under a given seed, whatever the model or run order."""
    h = hashlib.sha256(f"{seed}:{deck_id}".encode()).hexdigest()
    return random.Random(int(h[:16], 16))


def score_model(model, train: list[Deck], cases, ks, banlists, pop, depth):
    """Fit on train, score every (deck, visible, hidden) case.

    Returns per-deck rows, fit seconds, ms per deck, the final lists, and one row per hidden card
    (rank in the final list, 0 = not in the first `depth`) for error analysis."""
    t0 = time.perf_counter()
    model.fit(train)
    fit_s = time.perf_counter() - t0
    rows, lists, hidden_rows = [], [], []
    t1 = time.perf_counter()
    for deck, visible, hidden in cases:
        forbidden = forbidden_at(banlists, deck.event_date)
        raw = model.recommend(visible, depth)
        final = [c for c in raw if c not in forbidden]
        lists.append(final)
        h = set(hidden)
        pos = {c: i + 1 for i, c in enumerate(final)}
        for c in hidden:
            hidden_rows.append({"deck_id": deck.deck_id, "card_id": c, "rank": pos.get(c, 0),
                                "train_pop": pop.get(c, 0.0)})
        for k in ks:
            rows.append(
                {
                    "deck_id": deck.deck_id,
                    "k": k,
                    "n_visible": len(visible),
                    "n_hidden": len(hidden),
                    "recall": M.recall_at_k(final, h, k),
                    "ndcg": M.ndcg_at_k(final, h, k),
                    "hit": M.hit_at_k(final, h, k),
                    "legal_raw": M.legal_rate(raw, k, forbidden) if banlists else float("nan"),
                    "popularity": M.mean_popularity(final, k, pop),
                }
            )
    ms_per_deck = 1000 * (time.perf_counter() - t1) / max(len(cases), 1)
    return rows, fit_s, ms_per_deck, lists, hidden_rows


def make_cases(decks, idx, seed, frac):
    out = []
    for i in idx:
        visible, hidden = mask_deck(decks[i].cards, frac, case_rng(seed, decks[i].deck_id))
        out.append((decks[i], visible, hidden))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decks", required=True, help="CSV from etl/loaders/export_decks.py")
    ap.add_argument("--banlist", help="ban-list history CSV (format,effective_date,card_id,card_name,status)")
    ap.add_argument("--source", action="append", help="keep only this source (repeatable)")
    ap.add_argument("--split", choices=["grouped", "time"], default="grouped")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--k", type=int, nargs="+", default=[10, 20])
    ap.add_argument("--mask-frac", type=float, default=0.20)
    ap.add_argument("--jaccard", type=float, default=0.70)
    ap.add_argument("--models", nargs="+", default=["popularity", "cooccurrence", "archetype", "item2vec"])
    ap.add_argument("--baseline", default="cooccurrence", help="model the others are tested against")
    ap.add_argument("--item2vec-backend", default="auto", choices=["auto", "gensim", "ppmi"])
    ap.add_argument("--tune", action="store_true", help="pick hyper-parameters on the validation split (seed 0)")
    ap.add_argument("--include-illegal", action="store_true", help="keep decks flagged is_legal=false")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    decks = load_decks(args.decks, legal_only=not args.include_illegal, sources=set(args.source) if args.source else None)
    if len(decks) < 20:
        sys.exit(f"only {len(decks)} usable decks in {args.decks}; need at least 20")
    banlists = load_banlists(args.banlist) if args.banlist else []
    groups = jaccard_groups(decks, args.jaccard)
    ks, depth = sorted(args.k), max(args.k) + 60
    print(f"{len(decks)} decks, {len(set(groups.tolist()))} near-duplicate groups, split={args.split}")

    def get_split(seed):
        return grouped_split(groups, seed=seed) if args.split == "grouped" else time_split(decks, groups)

    # ------------------------------------------------------------- tuning
    chosen = {m: {} for m in args.models}
    tuning_rows = []
    if args.tune:
        sp = get_split(0)
        train = [decks[i] for i in sp.train]
        train_pop = Popularity().fit(train).pop
        val_cases = make_cases(decks, sp.val, 0, args.mask_frac)
        for m in args.models:
            for params in GRID.get(m, []):
                rows, *_ = score_model(build(m, params, 0, args.item2vec_backend), train, val_cases, [20], banlists, train_pop, depth)
                r = float(np.nanmean([x["recall"] for x in rows]))
                tuning_rows.append({"model": m, "params": json.dumps(params), "val_recall@20": r})
                print(f"  tune {m} {params}: val Recall@20 = {r:.4f}")
            if GRID.get(m):
                best = max((t for t in tuning_rows if t["model"] == m), key=lambda t: t["val_recall@20"])
                chosen[m] = json.loads(best["params"])
        pd.DataFrame(tuning_rows).to_csv(os.path.join(args.out, "tuning.csv"), index=False)

    # ---------------------------------------------------------- main loop
    per_deck, per_hidden, extra_rows, timing, split_info = [], [], [], defaultdict(list), []
    backend_used = None
    for seed in range(args.seeds):
        sp = get_split(seed)
        train = [decks[i] for i in sp.train]
        train_pop = Popularity().fit(train).pop
        catalog = len(train_pop)
        cases = make_cases(decks, sp.test, seed, args.mask_frac)
        split_info.append({"seed": seed, "train": len(sp.train), "val": len(sp.val), "test": len(sp.test), "note": sp.note})
        for m in args.models:
            model = build(m, chosen[m], seed, args.item2vec_backend)
            rows, fit_s, ms, lists, hidden_rows = score_model(model, train, cases, ks, banlists, train_pop, depth)
            backend_used = getattr(model, "backend_used", backend_used)
            timing[m].append((fit_s, ms))
            for r in rows:
                r.update(model=m, seed=seed)
            for r in hidden_rows:
                r.update(model=m, seed=seed)
            per_deck.extend(rows)
            per_hidden.extend(hidden_rows)
            for k in ks:
                extra_rows.append({"model": m, "seed": seed, "k": k, "coverage": M.catalog_coverage(lists, k, catalog)})
        print(f"seed {seed}: train {len(sp.train)} / val {len(sp.val)} / test {len(sp.test)}  {sp.note}")

    df = pd.DataFrame(per_deck)
    df.to_csv(os.path.join(args.out, "per_deck.csv"), index=False)
    pd.DataFrame(per_hidden).to_csv(os.path.join(args.out, "per_hidden.csv"), index=False)
    cov = pd.DataFrame(extra_rows)

    # ------------------------------------------------------------ summary
    seed_means = df.groupby(["model", "k", "seed"])[METRICS].mean().reset_index().merge(cov, on=["model", "k", "seed"])
    summary = []
    for (m, k), g in seed_means.groupby(["model", "k"]):
        row = {"model": m, "k": k}
        for metric in [*METRICS, "coverage"]:
            mean, half = mean_ci(g[metric].values)
            row[metric] = mean
            row[f"{metric}_ci95"] = half
        summary.append(row)
    summary = pd.DataFrame(summary)
    summary.to_csv(os.path.join(args.out, "summary.csv"), index=False)

    # ------------------------------------------------------- significance
    # per deck, average over the seeds in which it was a test deck (same for all models)
    deck_avg = df.groupby(["model", "k", "deck_id"])[["recall", "ndcg"]].mean().reset_index()
    sig = []
    if args.baseline in args.models:
        base = deck_avg[deck_avg.model == args.baseline].set_index(["k", "deck_id"])
        for m in args.models:
            if m == args.baseline:
                continue
            for metric in ["recall", "ndcg"]:
                block = []
                for k in ks:
                    other = deck_avg[(deck_avg.model == m) & (deck_avg.k == k)].set_index(["k", "deck_id"])
                    j = other.join(base, lsuffix="_m", rsuffix="_b", how="inner")
                    a, b = j[f"{metric}_m"].values, j[f"{metric}_b"].values
                    diff, lo, hi = paired_bootstrap(a, b)
                    block.append(
                        {
                            "model": m, "vs": args.baseline, "metric": metric, "k": k, "n_decks": len(j),
                            "mean_diff": diff, "ci_low": lo, "ci_high": hi,
                            "rel_diff_pct": 100 * diff / b.mean() if b.mean() else float("nan"),
                            "p_wilcoxon": wilcoxon(a, b),
                        }
                    )
                for row, p_adj in zip(block, holm([r["p_wilcoxon"] for r in block]), strict=True):
                    row["p_holm"] = p_adj
                sig.extend(block)
    sig = pd.DataFrame(sig)
    sig.to_csv(os.path.join(args.out, "significance.csv"), index=False)

    # ------------------------------------------------------ report table
    lines = [
        (
            f"Hidden-card recovery, {args.split} split, {args.seeds} seeds, {int(args.mask_frac * 100)}% of unique "
            f"Main Deck cards hidden; mean ± 95% CI across seeds. Data: {len(decks)} decks."
        ),
        "",
        "| Model | K | Recall@K | NDCG@K | Hit@K | Legal (raw) | Coverage | Mean popularity |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for _, r in summary.sort_values(["k", "recall"], ascending=[True, False]).iterrows():
        def f(name, row=r):
            v, h = row[name], row[f"{name}_ci95"]
            if pd.isna(v):
                return "n/a"
            return f"{v:.3f}" if pd.isna(h) else f"{v:.3f} ± {h:.3f}"
        lines.append(
            f"| {r.model} | {r.k} | {f('recall')} | {f('ndcg')} | {f('hit')} | {f('legal_raw')} | {f('coverage')} | {f('popularity')} |"
        )
    if len(sig):
        lines += [
            "",
            f"Paired tests vs {args.baseline} (per-deck, averaged over seeds):",
            "",
            "| Model | Metric | K | Δ mean | 95% bootstrap CI | Relative | Wilcoxon p | Holm p |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for _, r in sig.iterrows():
            lines.append(
                f"| {r.model} | {r.metric} | {r.k} | {r.mean_diff:+.4f} | [{r.ci_low:+.4f}, {r.ci_high:+.4f}] | "
                f"{r.rel_diff_pct:+.1f}% | {r.p_wilcoxon:.3g} | {r.p_holm:.3g} |"
            )
    lines += ["", "| Model | Fit time (s, mean) | Inference (ms / deck) |", "| --- | --- | --- |"]
    for m, t in timing.items():
        lines.append(f"| {m} | {np.mean([x[0] for x in t]):.2f} | {np.mean([x[1] for x in t]):.2f} |")
    with open(os.path.join(args.out, "results_table.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    info = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "args": vars(args),
        "decks_file_sha256": file_sha256(args.decks),
        "n_decks": len(decks),
        "n_groups": len(set(groups.tolist())),
        "n_cards": len({c for d in decks for c in d.cards}),
        "sources": dict(Counter(d.source for d in decks)),
        "date_range": [str(min((d.event_date for d in decks if d.event_date), default=None)),
                       str(max((d.event_date for d in decks if d.event_date), default=None))],
        "splits": split_info,
        "chosen_params": chosen,
        "item2vec_backend": backend_used,
        "timing": {m: {"fit_s_mean": float(np.mean([x[0] for x in t])), "ms_per_deck": float(np.mean([x[1] for x in t]))}
                   for m, t in timing.items()},
        "machine": {"platform": platform.platform(), "processor": platform.processor(), "cpus": os.cpu_count(),
                    "python": platform.python_version()},
    }
    with open(os.path.join(args.out, "run_info.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=2, default=str)
    print("\n".join(lines))
    print(f"\nWrote results to {args.out}")


if __name__ == "__main__":
    main()
