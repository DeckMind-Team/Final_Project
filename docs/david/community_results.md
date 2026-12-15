# Community evaluation · default parameters

No historical legality score. Seed-level means and paired deck-level comparisons use different aggregation. The repeated samples overlap.

Hidden-card recovery, grouped split, 5 seeds, 20% of unique Main Deck cards hidden; mean ± 95% CI across seeds. Data: 206 decks.

| Model | K | Recall@K | NDCG@K | Hit@K | Legal (raw) | Coverage | Mean popularity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| item2vec_hybrid | 10 | 0.280 ± 0.084 | 0.242 ± 0.087 | 0.673 ± 0.119 | n/a | 0.096 ± 0.014 | 0.143 ± 0.014 |
| item2vec | 10 | 0.253 ± 0.077 | 0.263 ± 0.086 | 0.620 ± 0.108 | n/a | 0.140 ± 0.013 | 0.064 ± 0.012 |
| archetype | 10 | 0.247 ± 0.067 | 0.215 ± 0.075 | 0.587 ± 0.136 | n/a | 0.092 ± 0.008 | 0.142 ± 0.016 |
| cooccurrence | 10 | 0.189 ± 0.065 | 0.144 ± 0.056 | 0.540 ± 0.122 | n/a | 0.041 ± 0.012 | 0.203 ± 0.013 |
| popularity | 10 | 0.102 ± 0.019 | 0.085 ± 0.025 | 0.353 ± 0.063 | n/a | 0.012 ± 0.001 | 0.236 ± 0.006 |
| item2vec_hybrid | 20 | 0.373 ± 0.064 | 0.280 ± 0.080 | 0.727 ± 0.119 | n/a | 0.171 ± 0.018 | 0.113 ± 0.010 |
| archetype | 20 | 0.343 ± 0.069 | 0.254 ± 0.073 | 0.693 ± 0.080 | n/a | 0.171 ± 0.011 | 0.112 ± 0.017 |
| item2vec | 20 | 0.315 ± 0.090 | 0.289 ± 0.091 | 0.687 ± 0.104 | n/a | 0.211 ± 0.017 | 0.065 ± 0.009 |
| cooccurrence | 20 | 0.302 ± 0.067 | 0.190 ± 0.058 | 0.707 ± 0.094 | n/a | 0.097 ± 0.019 | 0.147 ± 0.008 |
| popularity | 20 | 0.162 ± 0.026 | 0.110 ± 0.028 | 0.520 ± 0.091 | n/a | 0.020 ± 0.002 | 0.174 ± 0.006 |

Paired tests vs cooccurrence (per-deck, averaged over seeds):

| Model | Metric | K | Δ mean | 95% bootstrap CI | Relative | Wilcoxon p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| popularity | recall | 10 | -0.0894 | [-0.1242, -0.0580] | -44.2% | 3e-07 | 3e-07 |
| popularity | recall | 20 | -0.1459 | [-0.1850, -0.1095] | -46.1% | 2.82e-10 | 5.64e-10 |
| popularity | ndcg | 10 | -0.0593 | [-0.0825, -0.0382] | -38.0% | 5.21e-08 | 5.21e-08 |
| popularity | ndcg | 20 | -0.0822 | [-0.1063, -0.0603] | -40.5% | 1.14e-11 | 2.28e-11 |
| archetype | recall | 10 | +0.0648 | [+0.0273, +0.1034] | +32.1% | 0.00301 | 0.00602 |
| archetype | recall | 20 | +0.0537 | [+0.0084, +0.1007] | +16.9% | 0.0529 | 0.0529 |
| archetype | ndcg | 10 | +0.0750 | [+0.0405, +0.1114] | +48.1% | 0.000135 | 0.000269 |
| archetype | ndcg | 20 | +0.0702 | [+0.0355, +0.1060] | +34.6% | 0.000526 | 0.000526 |
| item2vec | recall | 10 | +0.0751 | [+0.0293, +0.1240] | +37.1% | 0.00304 | 0.00609 |
| item2vec | recall | 20 | +0.0211 | [-0.0220, +0.0681] | +6.7% | 0.662 | 0.662 |
| item2vec | ndcg | 10 | +0.1302 | [+0.0846, +0.1794] | +83.4% | 5.24e-07 | 1.05e-06 |
| item2vec | ndcg | 20 | +0.1087 | [+0.0653, +0.1546] | +53.6% | 6.45e-06 | 6.45e-06 |
| item2vec_hybrid | recall | 10 | +0.0971 | [+0.0632, +0.1327] | +48.0% | 8.37e-07 | 1.67e-06 |
| item2vec_hybrid | recall | 20 | +0.0853 | [+0.0467, +0.1271] | +26.9% | 2.56e-05 | 2.56e-05 |
| item2vec_hybrid | ndcg | 10 | +0.1024 | [+0.0746, +0.1312] | +65.6% | 1.26e-09 | 1.26e-09 |
| item2vec_hybrid | ndcg | 20 | +0.0972 | [+0.0698, +0.1256] | +47.9% | 4.45e-10 | 8.91e-10 |

| Model | Fit time (s, mean) | Inference (ms / deck) |
| --- | --- | --- |
| popularity | 0.00 | 0.49 |
| cooccurrence | 0.01 | 0.58 |
| archetype | 0.00 | 0.59 |
| item2vec | 0.04 | 0.24 |
| item2vec_hybrid | 0.05 | 1.32 |
