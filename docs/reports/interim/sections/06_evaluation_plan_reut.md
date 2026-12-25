# §6 Evaluation plan (Reut, draft v0, ~1.5 pages)

<!-- Code: ml/preprocessing/splits.py, ml/evaluation/evaluate.py, ml/evaluation/significance.py.
Command lines are in ml/README.md. -->

## 6.1 Splits and leakage controls

1. **Near-duplicate groups.** Two decks with Jaccard similarity ≥ 0.70 on their unique Main Deck cards are linked; connected components form groups. A group never spans two splits, so the model is not tested on a near-copy of a training deck (top players often register almost the same list).
2. **Time-based split (planned main result, dated tournament data).** Event dates are sorted; the newest ~15% of decks form the test set, the next ~15% validation, the rest training. The cuts fall between event dates, so one event never spans two splits. A near-duplicate group that crosses a cut is moved whole into the earlier split. This matches real use: the model is trained on past events and asked about the current meta. **Not run for the interim report:** the HF community sample has no event dates, so this split has no data to run on yet. The grouped random split (point 3) is the only result reported below.
3. **Grouped random split (HF community sample, undated).** 70/15/15 by group, redrawn for each of 5 seeds. Reported separately and labelled as the 2017-era community meta.
4. **Validation use only.** Hyper-parameters (co-occurrence normalisation, Item2Vec dimension and PMI shift, blend weight) are chosen on validation Recall@20 with seed 0; the test split is touched once per seed with the chosen settings.
5. **Masking.** 20% of each test deck's unique cards are hidden. The mask depends only on (seed, deck), so every model sees the identical visible cards.
6. **No future information.** The legality check uses the ban list in force on each deck's event date; card popularity for the bias metric comes from training decks only.

## 6.2 Baselines

Global popularity, co-occurrence and archetype popularity (§5), all run through the same harness, splits, masks and rule filter.

## 6.3 Significance

Each test deck gives a paired observation (same mask for both models). For model $M$ against the co-occurrence baseline we report, per metric and $K$:

- the mean per-deck difference with a **paired bootstrap 95% CI** (10,000 resamples of decks);
- the **Wilcoxon signed-rank test** (two-sided) on the per-deck differences – chosen over a t-test because per-deck recall is bounded and skewed;
- **Holm–Bonferroni correction** across the two $K$ values.

Per-deck values are first averaged over the seeds in which the deck was a test deck, so one deck counts once. Across seeds we report mean ± 95% t-interval.

## 6.4 Error analysis

Recall@20 is broken down by:

- **cluster** (HDBSCAN deck cluster, §7) – does the model fail on rare or rogue archetypes?
- **card role** – staple (played in ≥ 30% of training decks) vs archetype-specific card; Main Deck spell/trap vs monster;
- **deck popularity** – decks from large vs small clusters (rare decks are the hard and interesting case);
- **new cards** – hidden cards released after the training period (cold start; Item2Vec cannot score a card it never saw, which we report rather than hide).

For each slice we list the 10 most often missed hidden cards and inspect them by hand.

## 6.5 What a successful result looks like

The primary model meets the §3 target on the time-based test split, does not raise popularity bias (MeanPop@20 not above the baseline's), and keeps coverage at least at the baseline's level. If it does not beat co-occurrence, we report that honestly (Ferrari Dacrema et al., 2019 show this is common) and present the DAE as the next step.

## 6.6 Current results

**Table Z – hidden-card recovery, grouped split, 5 seeds, 206 HF decks, 20% of unique Main Deck cards hidden (mean ± 95% CI across seeds):**

| Model | Recall@10 | Recall@20 | NDCG@20 | Hit@20 | Coverage@20 |
| --- | --- | --- | --- | --- | --- |
| **Co-occurrence** | **0.286 ± 0.087** | **0.358 ± 0.110** | **0.314 ± 0.081** | 0.707 ± 0.094 | 0.303 |
| Item2Vec + co-occurrence | 0.243 ± 0.073 | 0.341 ± 0.095 | 0.227 ± 0.075 | 0.713 ± 0.104 | 0.155 |
| Archetype popularity | 0.253 ± 0.073 | 0.338 ± 0.083 | 0.255 ± 0.077 | 0.700 ± 0.083 | 0.172 |
| Item2Vec | 0.193 ± 0.062 | 0.229 ± 0.073 | 0.218 ± 0.054 | 0.573 ± 0.169 | 0.230 |
| Popularity | 0.091 ± 0.024 | 0.144 ± 0.040 | 0.102 ± 0.035 | 0.480 ± 0.095 | 0.020 |

Co-occurrence is the best model on every metric; Item2Vec alone is significantly worse (Recall@20 −35.9%, Holm p = 4.0e-9), while the Item2Vec + co-occurrence hybrid and archetype popularity are statistically tied with it (n.s.). No model meets the §3 target. There is no time-split table (§6.1 point 2): it did not run this round, since the HF sample carries no event dates. Full numbers in `ml/results/hf_grouped/results_table.md` and `RESULTS_SUMMARY.md`.
