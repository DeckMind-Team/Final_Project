# Data review for §§5–6 | 25 December 2026

These comments are for the section owners. No source sections or models were changed.

## Reut

1. [§6.6](../../../reports/interim/sections/06_evaluation_plan_reut.md) matches the [grouped summary](../../../../ml/results/hf_grouped/summary.csv) at three decimals for all five models. Checked Recall@10, Recall@20, NDCG@20, Hit@20 and Coverage@20 plus the four displayed half-widths per model. The sentence claiming leadership on every metric conflicts with the table. Co-occurrence leads on Recall, NDCG and coverage. Hybrid has the highest numerical Hit@20 (0.713 vs 0.707). This small difference has no paired Hit test here.
2. In [§5](../../../reports/interim/sections/05_model_selection_reut.md) and §6 distinguish the 35.9% Item2Vec deficit from the five seed means from the 36.1% deficit in the [paired comparison](../../../../ml/results/hf_grouped/significance.csv) of 112 distinct decks (Holm p ≈ 4.03 × 10⁻⁹). The latter averages a deck across appearances first. For hybrid and archetype use “no significant difference detected”. Equivalence would need a separate test.
3. §6.1 already labels the chronological split as planned. Clarify that [forbidden_at](../../../../ml/preprocessing/decks.py) falls back to the latest loaded list for undated HF decks. [Raw legality](../../../../ml/evaluation/evaluate.py) concerns forbidden recommendations before filtering. It cannot certify historical deck legality or copy limits.
4. Link [MeanPop, group sizes and unseen counts](ANALYSIS.md) from the metric discussion. Check the missing Item2Vec popularity observation before comparing means. Keep the exploratory cluster contrast separate from any future archetype analysis. Confirm the handling of tied labels, grouped uncertainty and a popularity discount experiment before drawing model conclusions.

## Ziv

**Verified on 25 December.** [Commit 12461eb](https://github.com/DeckMind-Team/Final_Project/commit/12461eb) updated the [architecture](../../../reports/interim/sections/05_architecture_ziv.md) and [appendices A–C](../../../reports/interim/sections/appendices_ziv.md). The diagram now places 364 candidates and 100 reserved tests outside the export, training and serving path. The reported experiment still uses 206 undated decks. The 717 private lists serve exploratory coverage only. The [three restrictions](../../phase_3/RULES.md) are reconciled in Neon and §4.6.

**Appendix B correction for Ziv.** The [supplement](SCHEMA.md) covers 28 tables and four views, 32 relations in total. Appendix B currently describes 28 tables and views in total. Count distinct schema and relation pairs in [columns.csv](columns.csv). The four views are v_deck_summary and v_deck_legality in each of the two dated YCS schemas.

During assembly, retain the source and access caveats and §7’s separation of masked occurrences from deck means.
