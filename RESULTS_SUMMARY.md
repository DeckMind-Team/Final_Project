# DeckMind – ML report runs: results package (22 Dec 2026)

Run by Reut on her MacBook Air with the standalone run kit. The data were exported read-only from Neon over HTTPS.
Every number below comes from the files in `ml/results/`. Nothing here was typed by hand.

## 1. Data and protocol

| Item | Value |
| --- | --- |
| Source | `Hugging Face yugioh-decks` (community decks, undated) |
| Decks exported / used | 245 exported; **206 used** (illegal decks are dropped by the harness default `include_illegal = false`) |
| Card vocabulary | 1,781 distinct cards |
| Near-duplicate groups | 202 (Jaccard ≥ 0.7 are kept in the same split) |
| Split | **grouped** random split, 5 seeds; train 145 / val 31 / test 30 decks per seed. HF decks have no dates, so the time-based split from §3 can't be used on this sample. |
| Task | Hide 20% of each test deck's unique Main Deck cards and recover them. K = 10, 20. Forbidden cards are filtered from the final list. |
| Tuning | On the seed-0 validation split. Chosen: co-occurrence `cosine`, Item2Vec `dim 32`, hybrid `alpha 0.25` |
| Item2Vec back-end | **gensim** (skip-gram with negative sampling) |
| Decks file SHA-256 | `fee2aaeb1b3c70667a7deb503b5b61570321f0bb4047e54554fc27898e3c1a01` |

## 2. Main results (test split, mean ± 95% CI across 5 seeds)

| Model | Recall@10 | Recall@20 | NDCG@20 | Hit@20 | Coverage@20 |
| --- | --- | --- | --- | --- | --- |
| **Co-occurrence (baseline)** | **0.286 ± 0.087** | **0.358 ± 0.110** | **0.314 ± 0.081** | 0.707 ± 0.094 | 0.303 |
| Item2Vec + co-occurrence | 0.243 ± 0.073 | 0.341 ± 0.095 | 0.227 ± 0.075 | 0.713 ± 0.104 | 0.155 |
| Archetype popularity | 0.253 ± 0.073 | 0.338 ± 0.083 | 0.255 ± 0.077 | 0.700 ± 0.083 | 0.172 |
| Item2Vec | 0.193 ± 0.062 | 0.229 ± 0.073 | 0.218 ± 0.054 | 0.573 ± 0.169 | 0.230 |
| Popularity | 0.091 ± 0.024 | 0.144 ± 0.040 | 0.102 ± 0.035 | 0.480 ± 0.095 | 0.020 |

Paired tests against co-occurrence on Recall@20 (Wilcoxon with Holm correction):

| Model | Δ Recall@20 | Relative | Holm p |
| --- | --- | --- | --- |
| Item2Vec + co-occurrence | −0.019 | −4.8% | 0.22 (n.s.) |
| Archetype popularity | −0.022 | −5.5% | 0.20 (n.s.) |
| Item2Vec | −0.141 | −35.9% | 4.0e-09 |
| Popularity | −0.233 | −59.6% | 7.3e-11 |

Figures: `report_package/fig_model_comparison.png` shows all five models and `fig_recall_by_k.png` shows the baseline against Item2Vec.

## 3. The §3 target

Recall@20(B) = 0.358 ± 0.089 (SD across seeds) → δ = max(10%, 2·0.089/0.358) = **49.5%** → target Recall@20(M) ≥ **0.535**.

**No model meets the target. No model beats the baseline.** The hybrid and archetype models are statistically tied with co-occurrence. Item2Vec alone is significantly worse.

## 4. Points the team needs to decide or note (findings, not changes)

1. **§5 calls Item2Vec the "interim primary" model.** On this run it loses to the co-occurrence baseline by 36% (significant). The hybrid ties the baseline. The §5 text and the model selection need to reflect this.
2. **δ = 49.5% comes from seed-to-seed noise.** Each seed has only 30 test decks, so the baseline SD is large (0.089). As written, the §3 rule makes the target almost unreachable on 206 decks. Options for the team: keep the rule and report that the target isn't reached, or define s_B on per-deck paired differences, or evaluate on more decks.
3. **Recall has a ceiling.** 230 of the 682 hidden cards (34%) never appear in any training deck, so no model trained on these decks can recover them.
4. **The Item2Vec tuning grid is flat** (val Recall@20 = 0.2629 for all six settings). `neg_shift` affects only the PPMI back-end, so with gensim the grid effectively varies only `dim`, and `dim` barely changes the ranking on 145 training decks. This is not a bug: I checked that the vectors do differ across `dim`.
5. **Supplementary run** (`supplementary_ppmi_backend/`, run in Claude's cloud workspace on Reut's same exported file, identical splits and an identical baseline): with the PPMI-SVD back-end, Item2Vec reaches Recall@20 = 0.311 (−14% vs baseline, Holm p = 0.005) and the hybrid 0.341 (−6%, n.s.). The PPMI back-end does better than gensim on this small sample, but it still doesn't beat co-occurrence. The main results above stay the gensim run.

## 5. Clusters (Item2Vec deck vectors → UMAP → HDBSCAN)

206 decks, **16 clusters**, 7% noise (14 decks), silhouette (non-noise) 0.64, DBCV 0.60. The largest clusters are Zoodiac (31), Metalfoes (21), ABC (21), Greed (14), Blue-Eyes (13), Frog (12), Amazoness (11) and Red-Eyes (10). Many clusters have archetype-specific signature cards with lift above 15 (for example Deskbot, Monarch and Burning Abyss). Figure: `report_package/fig_clusters_umap.png`.

Error analysis by cluster (Recall@20, co-occurrence): ranges from 0.11 (cluster 14, Greed) to 0.85 (cluster 2, Deskbot). Generic "good-stuff" builds are the hardest to recover. Most often missed: Vanity's Emptiness, Soul Charge, Solemn Warning and Call of the Haunted. These are flexible staples that players add by choice, not by archetype.

## 6. Run times and machine (for §5 – Resources)

| Model | Fit (s, mean of 5) | Inference (ms / deck, incl. rule filter) |
| --- | --- | --- |
| Popularity | 0.0002 | 0.27 |
| Co-occurrence | 0.003 | 0.30 |
| Archetype popularity | 0.001 | 0.33 |
| Item2Vec (gensim) | 0.26 | 0.14 |
| Item2Vec + co-occurrence | 0.33 | 0.63 |

Wall clock: evaluation of all 5 models × 5 seeds incl. tuning took 9 s; the whole pipeline (evaluation, clustering, error analysis, figures) took 32 s, after a one-time setup.

Machine: MacBook Air, Apple M4 (arm64), 10 CPU cores, 16 GB RAM, no GPU, macOS 27.2.1. Software: Python 3.12.16, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, gensim 4.4.0, umap-learn 0.6.1, hdbscan 0.8.44 and matplotlib 3.11.2 (from `report_package/machine.json`).

## 7. Files

| Path | Content |
| --- | --- |
| `ml/results/hf_grouped/` | `results_table.md`, `summary.csv`, `significance.csv`, `per_deck.csv`, `per_hidden.csv`, `tuning.csv`, `run_info.json`, `error_analysis.md/.csv` |
| `ml/results/clusters/` | `assignments.csv`, `profiles.csv`, `cluster_metrics.json`, `clusters_2d.png` |
| `ml/results/report_package/` | The 3 figures, `run_values.json` (every [RUN] value) and `machine.json` |
| `ml/results/report_package/sections/` | Copies of `03_metrics_reut.md` and `05_model_selection_reut.md` with every [RUN] filled in. |
| `ml/results/supplementary_ppmi_backend/` | The PPMI back-end sensitivity run (point 5) |
| `ml/results/run_log.txt` | The full log of Reut's run |

The exported CSVs (`output/data/`) are not included. They are DB exports, and the project keeps `data/exports/` out of git.
