# Recovery and card mix | 25 December 2026

## Grouped HF run of 22 December

Five seeds, 30 test decks per seed, 112 distinct test decks. The first three metrics are seed means at 20. One missing Item2Vec popularity value is excluded within its seed. MeanPop measures training prevalence of recommended cards. Coverage uses the training catalogue and is taken from the summary because full recommendation lists are unavailable. ± denotes the reported 95% half-width in percentage points for Recall.

| Model | Deck Recall | MeanPop | Coverage | Staple hits | Other seen hits | Unseen hits | All hidden |
|---|---:|---:|---:|---:|---:|---:|---:|
| cooccurrence | 35.78% ± 11.00 | 4.44% | 30.27% | 14/19 (73.7%) | 226/433 (52.2%) | 0/230 (0.0%) | 240/682 (35.2%) |
| item2vec_hybrid | 34.07% ± 9.49 | 11.61% | 15.50% | 19/19 (100.0%) | 210/433 (48.5%) | 0/230 (0.0%) | 229/682 (33.6%) |
| archetype | 33.81% ± 8.32 | 10.55% | 17.16% | 18/19 (94.7%) | 207/433 (47.8%) | 0/230 (0.0%) | 225/682 (33.0%) |
| item2vec | 22.93% ± 7.31 | 2.68% | 22.99% | 2/19 (10.5%) | 151/433 (34.9%) | 0/230 (0.0%) | 153/682 (22.4%) |
| popularity | 14.36% ± 3.98 | 16.10% | 1.99% | 19/19 (100.0%) | 79/433 (18.2%) | 0/230 (0.0%) | 98/682 (14.4%) |

Each model faced the same 682 hidden occurrences. A staple occurs in ≥30% of that seed’s training decks. One staple hit changes its rate by 5.26 points. For co-occurrence the seen-only rate is 240/452 (53.1%). The 230 unseen occurrences (33.7%) account for 230/442 misses (52.0%). All five scored zero on them. This is a diagnostic of catalogue exposure, not a reason to remove hard cases from the headline metric. Deck Recall weights decks equally, while the hit fractions weight masks equally.

## Co-occurrence by exploratory cluster

Labels describe the full 206-deck sample. They are neither verified archetypes nor training features. The same deck may appear in several seeds. Full, tested and appearances count different units. Noise is shown separately.

| Cluster | Profile label | Full | Tested IDs | Appearances | Unseen | Hidden recovery | Seen recovery |
|---|---|---:|---:|---:|---:|---:|---:|
| -1 | Noise | 14 | 10 | 15 | 28 | 19/70 (27.1%) | 19/42 (45.2%) |
| 0 | Zoodiac | 31 | 16 | 21 | 20 | 39/89 (43.8%) | 39/69 (56.5%) |
| 1 | Metalfoes | 21 | 15 | 19 | 21 | 36/88 (40.9%) | 36/67 (53.7%) |
| 2 | Deskbot | 5 | 3 | 3 | 0 | 11/13 (84.6%) | 11/13 (84.6%) |
| 3 | Blue-Eyes | 13 | 8 | 10 | 6 | 23/52 (44.2%) | 23/46 (50.0%) |
| 4 | Red-Eyes | 10 | 4 | 4 | 4 | 4/18 (22.2%) | 4/14 (28.6%) |
| 5 | Paleozoic | 9 | 4 | 4 | 1 | 12/16 (75.0%) | 12/15 (80.0%) |
| 6 | Lightsworn | 8 | 4 | 5 | 7 | 6/21 (28.6%) | 6/14 (42.9%) |
| 7 | Amazoness | 11 | 8 | 12 | 26 | 8/45 (17.8%) | 8/19 (42.1%) |
| 8 | Dark Magician | 9 | 6 | 9 | 15 | 18/47 (38.3%) | 18/32 (56.2%) |
| 9 | Frog | 12 | 2 | 3 | 3 | 7/17 (41.2%) | 7/14 (50.0%) |
| 10 | ABC | 21 | 12 | 15 | 34 | 22/67 (32.8%) | 22/33 (66.7%) |
| 11 | Burning Abyss | 6 | 1 | 1 | 0 | 3/4 (75.0%) | 3/4 (75.0%) |
| 12 | Monarch | 5 | 2 | 2 | 3 | 6/10 (60.0%) | 6/7 (85.7%) |
| 13 | Umi | 9 | 5 | 9 | 26 | 8/49 (16.3%) | 8/23 (34.8%) |
| 14 | Greed | 14 | 8 | 11 | 29 | 5/46 (10.9%) | 5/17 (29.4%) |
| 15 | Exodia | 8 | 4 | 7 | 7 | 13/30 (43.3%) | 13/23 (56.5%) |

Giving equal weight to the 8 non-noise groups with at least five distinct tested decks gives 30.6% versus 159/483 (32.9%) pooled on the same subset. Five is an exploratory reporting threshold, not a power calculation. Repeated decks and masks are dependent. Do not interpret ranks as significant differences or independent binomial trials.

## Tournament composition

Main prevalence counts an ID once per deck. Slot share counts copies. Frequent means ≥30% within that sample, independent of the training threshold above.

| Pool | Decks | Mean Main copies | Mean distinct Main | Main IDs | All IDs | Frequent IDs | Their slot share | Top three by presence |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 2025 candidates | 364 | 41.36 | 20.53 | 453 | 846 | 11 | 30.9% | Mulcharmy Fuwalos (92.6%), Ash Blossom & Joyous Spring (90.1%), Nibiru, the Primal Being (55.2%) |
| 2026 test | 100 | 42.25 | 21.45 | 289 | 563 | 8 | 24.3% | Ash Blossom & Joyous Spring (87.0%), Mulcharmy Fuwalos (74.0%), Droll & Lock Bird (69.0%) |
| 2026 research | 717 | 43.65 | 23.05 | 1303 | 2161 | 6 | 19.1% | Ash Blossom & Joyous Spring (85.2%), Mulcharmy Fuwalos (82.4%), Droll & Lock Bird (62.5%) |

**Main.** The 2025 and test pools share 104 IDs out of 638 combined. The test pool contains 185 IDs absent from 2025. Research adds 760 IDs for 1,398 in total.

**All sections.** The 2025 and test pools share 218 IDs out of 1191 combined. The test pool contains 345 IDs absent from 2025. Research adds 1,152 IDs for 2,343 in total.

Event mix, rules and similarity screening differ. The 717 were selected for research and include regional events. These differences cannot establish a year effect, competitiveness or model quality. The separate wider index is excluded.

Reproduce with [analysis.py](analysis.py) using the three original private exports and the December catalogue locally. Inputs for the first two tables are [grouped results](../../../../ml/results/hf_grouped/) and [cluster profiles](../../../../ml/results/clusters/). No model was fitted or re-evaluated.
