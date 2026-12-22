Hidden-card recovery, grouped split, 5 seeds, 20% of unique Main Deck cards hidden; mean ± 95% CI across seeds. Data: 206 decks.

| Model | K | Recall@K | NDCG@K | Hit@K | Legal (raw) | Coverage | Mean popularity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cooccurrence | 10 | 0.286 ± 0.087 | 0.284 ± 0.071 | 0.660 ± 0.129 | 0.966 ± 0.006 | 0.172 ± 0.008 | 0.044 ± 0.004 |
| item2vec_hybrid | 10 | 0.275 ± 0.080 | 0.279 ± 0.090 | 0.647 ± 0.086 | 0.935 ± 0.015 | 0.125 ± 0.016 | 0.093 ± 0.012 |
| item2vec | 10 | 0.255 ± 0.079 | 0.265 ± 0.087 | 0.627 ± 0.099 | 0.952 ± 0.016 | 0.140 ± 0.012 | 0.060 ± 0.013 |
| cooccurrence | 20 | 0.358 ± 0.110 | 0.314 ± 0.081 | 0.707 ± 0.094 | 0.966 ± 0.007 | 0.303 ± 0.026 | 0.044 ± 0.004 |
| item2vec_hybrid | 20 | 0.341 ± 0.077 | 0.306 ± 0.090 | 0.707 ± 0.094 | 0.935 ± 0.012 | 0.198 ± 0.019 | 0.083 ± 0.007 |
| item2vec | 20 | 0.311 ± 0.088 | 0.289 ± 0.091 | 0.673 ± 0.094 | 0.949 ± 0.016 | 0.213 ± 0.015 | 0.061 ± 0.009 |

Paired tests vs cooccurrence (per-deck, averaged over seeds):

| Model | Metric | K | Δ mean | 95% bootstrap CI | Relative | Wilcoxon p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| item2vec | recall | 10 | -0.0261 | [-0.0567, +0.0029] | -8.6% | 0.202 | 0.202 |
| item2vec | recall | 20 | -0.0550 | [-0.0905, -0.0212] | -14.1% | 0.00264 | 0.00528 |
| item2vec | ndcg | 10 | -0.0170 | [-0.0468, +0.0109] | -5.6% | 0.219 | 0.234 |
| item2vec | ndcg | 20 | -0.0286 | [-0.0585, -0.0003] | -8.4% | 0.117 | 0.234 |
| item2vec_hybrid | recall | 10 | -0.0078 | [-0.0394, +0.0221] | -2.6% | 0.608 | 0.608 |
| item2vec_hybrid | recall | 20 | -0.0229 | [-0.0603, +0.0134] | -5.9% | 0.169 | 0.338 |
| item2vec_hybrid | ndcg | 10 | -0.0053 | [-0.0356, +0.0235] | -1.7% | 0.692 | 1 |
| item2vec_hybrid | ndcg | 20 | -0.0116 | [-0.0414, +0.0166] | -3.4% | 0.657 | 1 |

| Model | Fit time (s, mean) | Inference (ms / deck) |
| --- | --- | --- |
| cooccurrence | 0.01 | 0.44 |
| item2vec | 0.03 | 0.23 |
| item2vec_hybrid | 0.03 | 1.26 |
