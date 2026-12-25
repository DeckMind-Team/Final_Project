"""Read frozen exports locally. Publish aggregate tables only."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

here = Path(__file__).resolve().parent
root = here.parents[3]
results = root / "ml/results/hf_grouped"
exports = root / "data/exports"
csv.field_size_limit(10**7)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def hits(rows):
    return sum(1 <= int(r["rank"]) <= 20 for r in rows)


def ratio(rows):
    return f"{hits(rows)}/{len(rows)} ({hits(rows)/len(rows):.1%})" if rows else "—"


out = ["# Recovery and card mix | 25 December 2026", "",
       "## Grouped HF run of 22 December", "",
       "Five seeds, 30 test decks per seed, 112 distinct test decks. The first three metrics are seed means at 20. One missing Item2Vec popularity value is excluded within its seed. MeanPop measures training prevalence of recommended cards. Coverage uses the training catalogue and is taken from the summary because full recommendation lists are unavailable. ± denotes the reported 95% half-width in percentage points for Recall.", "",
       "| Model | Deck Recall | MeanPop | Coverage | Staple hits | Other seen hits | Unseen hits | All hidden |",
       "|---|---:|---:|---:|---:|---:|---:|---:|"]
decks = read(results / "per_deck.csv")
hidden = read(results / "per_hidden.csv")
errors = read(results / "error_analysis.csv")
summary = [r for r in read(results / "summary.csv") if r["k"] == "20"]
assert len(summary) == 5
masks = None
for s in sorted(summary, key=lambda r: -float(r["recall"])):
    model = s["model"]
    d = [r for r in decks if r["model"] == model and r["k"] == "20"]
    h = [r for r in hidden if r["model"] == model]
    assert len(d) == 150 and len({r["deck_id"] for r in d}) == 112
    assert sorted(Counter(r["seed"] for r in d).values()) == [30]*5
    for key in ("recall", "popularity", "hit", "ndcg"):
        seeds = {r["seed"] for r in d}
        observed = mean(mean(float(r[key]) for r in d if r["seed"] == seed and r[key]) for seed in seeds)
        assert abs(observed - float(s[key])) < 1e-8
        if any(not r[key] for r in d):
            print(model, key, sum(not r[key] for r in d), "missing values excluded within seeds")
    keys = Counter(tuple(r[k] for k in ("seed", "deck_id", "card_id", "train_pop")) for r in h)
    assert masks is None or masks == keys
    masks = keys
    slices = defaultdict(list)
    for r in h:
        pop = float(r["train_pop"])
        slices["staple" if pop >= .30 else "regular" if pop else "unseen in training"].append(r)
    assert [len(slices[k]) for k in ("staple", "regular", "unseen in training")] == [19, 433, 230]
    for k, rows in slices.items():
        ref, = [r for r in errors if r["model"] == model and r["slice"] == "card_role" and r["value"] == k]
        assert len(rows) == int(ref["n_hidden"]) and abs(hits(rows)/len(rows)-float(ref["recall"])) < 1e-8
    out.append(f"| {model} | {float(s['recall']):.2%} ± {100*float(s['recall_ci95']):.2f} | {float(s['popularity']):.2%} | {float(s['coverage']):.2%} | " +
               " | ".join(map(ratio, [slices["staple"], slices["regular"], slices["unseen in training"], h])) + " |")

out.extend(["", "Each model faced the same 682 hidden occurrences. A staple occurs in ≥30% of that seed’s training decks. One staple hit changes its rate by 5.26 points. For co-occurrence the seen-only rate is 240/452 (53.1%). The 230 unseen occurrences (33.7%) account for 230/442 misses (52.0%). All five scored zero on them. This is a diagnostic of catalogue exposure, not a reason to remove hard cases from the headline metric. Deck Recall weights decks equally, while the hit fractions weight masks equally.", "",
            "## Co-occurrence by exploratory cluster", "",
            "Labels describe the full 206-deck sample. They are neither verified archetypes nor training features. The same deck may appear in several seeds. Full, tested and appearances count different units. Noise is shown separately.", "",
            "| Cluster | Profile label | Full | Tested IDs | Appearances | Unseen | Hidden recovery | Seen recovery |",
            "|---|---|---:|---:|---:|---:|---:|---:|"])
cl = results.parent / "clusters"
groups = {r["deck_id"]: r["cluster"] for r in read(cl / "assignments.csv")}
assert len(groups) == 206
rates, pooled = [], []
for p in read(cl / "profiles.csv"):
    c = p["cluster"]
    assert list(groups.values()).count(c) == int(p["size"])
    rows = [r for r in hidden if r["model"] == "cooccurrence" and groups[r["deck_id"]] == c]
    seen = [r for r in rows if float(r["train_pop"]) > 0]
    n = len({r["deck_id"] for r in rows})
    apps = len({(r["deck_id"], r["seed"]) for r in rows})
    if n >= 5 and c != "-1":
        rates.append(hits(rows)/len(rows))
        pooled.extend(rows)
    label = p["top_label"] if c != "-1" else "Noise"
    out.append(f"| {c} | {label} | {p['size']} | {n} | {apps} | {len(rows)-len(seen)} | {ratio(rows)} | {ratio(seen)} |")
out.extend(["", f"Giving equal weight to the {len(rates)} non-noise groups with at least five distinct tested decks gives {mean(rates):.1%} versus {ratio(pooled)} pooled on the same subset. Five is an exploratory reporting threshold, not a power calculation. Repeated decks and masks are dependent. Do not interpret ranks as significant differences or independent binomial trials.", "",
            "## Tournament composition", "",
            "Main prevalence counts an ID once per deck. Slot share counts copies. Frequent means ≥30% within that sample, independent of the training threshold above.", "",
            "| Pool | Decks | Mean Main copies | Mean distinct Main | Main IDs | All IDs | Frequent IDs | Their slot share | Top three by presence |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|"])
names = {r["card_id"]: r["name"] for r in read(exports / "david_20261215/cards_export.csv")}
all_ids, main_ids = [], []
for label, file, key, count, copies in [
        ("2025 candidates", "david_ycs_2025/decks_export.csv", "deck_id", 364, 25975),
        ("2026 test", "david_plan_b/holdout/test_100.csv", "deck_id", 100, 7225),
        ("2026 research", "david_2026_research/deck_cards.csv", "composition_id", 717, 52794)]:
    rows = read(exports / file)
    assert sum(int(r["quantity"]) for r in rows) == copies
    main = [r for r in rows if r["section"].lower() == "main"]
    assert len({r[key] for r in main}) == count
    freq = Counter(i for _, i in sorted({(r[key], r["card_id"]) for r in main}))
    slots = Counter()
    for r in main:
        slots[r["card_id"]] += int(r["quantity"])
    common = {i for i in freq if freq[i]/count >= .30}
    top = ", ".join(f"{names[i]} ({n/count:.1%})" for i,n in sorted(freq.items(), key=lambda x: (-x[1], x[0]))[:3])
    all_ids.append({r["card_id"] for r in rows})
    main_ids.append(set(freq))
    out.append(f"| {label} | {count} | {sum(slots.values())/count:.2f} | {sum(freq.values())/count:.2f} | {len(freq)} | {len(all_ids[-1])} | {len(common)} | {sum(slots[i] for i in common)/sum(slots.values()):.1%} | {top} |")
out.append("")
for label, (a,b,c) in zip(("Main", "All sections"), (main_ids, all_ids)):
    out.extend([f"**{label}.** The 2025 and test pools share {len(a&b)} IDs out of {len(a|b)} combined. The test pool contains {len(b-a)} IDs absent from 2025. Research adds {len(c-(a|b)):,} IDs for {len(a|b|c):,} in total.", ""])
out.extend(["Event mix, rules and similarity screening differ. The 717 were selected for research and include regional events. These differences cannot establish a year effect, competitiveness or model quality. The separate wider index is excluded.", "",
            "Reproduce with [analysis.py](analysis.py) using the three original private exports and the December catalogue locally. Inputs for the first two tables are [grouped results](../../../../ml/results/hf_grouped/) and [cluster profiles](../../../../ml/results/clusters/). No model was fitted or re-evaluated."])
target = here / "ANALYSIS.md"
content = "\n".join(out) + "\n"
if target.exists():
    if target.read_text(encoding="utf-8") != content:
        raise SystemExit("Aggregate results changed. Review before replacing.")
else:
    with target.open("x", encoding="utf-8") as f:
        f.write(content)
print("Aggregate report verified")
