# Data review for Reut, 19 December 2026

## Changes to consider before freezing the results

1. [§6.1, §6.5 and §6.6](../../reports/interim/sections/06_evaluation_plan_reut.md) still call the chronological experiment primary and request two result tables. Under [Plan B](../../project_management/work_plan.md), report the grouped community experiment for the interim submission. Mark the dated experiment deferred. No private deck transfer is needed. Keep the original time-based target separate from any interim result.
2. All 206 community lists lack event dates. Use “undated HF community sample” throughout. The 2017 label is contextual. Event chronology and post-training release dates cannot be inferred from it. In a future dated run, [time_split](../../../ml/preprocessing/splits.py) pulls whole groups earlier. Check whether this puts later observations into training before claiming chronological independence.
3. The [reader](../../../ml/preprocessing/decks.py) takes unique Main IDs. The prior [diagnostic](../community_results.md) used 202 connected groups at Jaccard ≥ 0.70. Each of five seeds gave 145/31/30 decks. Across seeds there were 112 distinct test decks. Avoid treating 150 test appearances as independent. Confirm the final export, tuning, seeds and paired sample size before replacing the [§3 targets](../../reports/interim/sections/03_metrics_reut.md) and [§5 placeholders](../../reports/interim/sections/05_model_selection_reut.md). David did not rerun or tune the models.
4. [Evaluation](../../../ml/evaluation/evaluate.py) calls forbidden_at. Without an event date the helper uses the latest supplied list. Without a list, legal_raw is unavailable. With a list, this is a forbidden-card check on suggestions. It does not verify event legality, section sizes, copy limits or historical release dates for a complete deck.

## Bias and imbalance

| Observation | Interpretation and reporting |
| --- | --- |
| 2 community staples occupy 2.55% of Main slots. 8 competitive staples occupy 24.31%. | The descriptive 30% prevalence cutoff uses each full sample separately. Compute any evaluation cutoff and popularity weight on training data only. Compare Recall@20, MeanPop@20 and coverage with the same baseline and candidate pool. If testing down-weighting, decide it on validation data. |
| Labels could be assigned to 183/206 and 98/100 decks. Elfnote accounts for 25/100. | Inferred labels are proxies. Keep ties and missing labels visible. Show cluster counts, rare-group uncertainty and both pooled and per-group results where supported. |
| Equal weighting of 38 YCS similarity groups lowers Effect Veiler from 42% to 18.11%. The largest group holds 18 lists. | Repeated strategies affect deck-weighted prevalence. Report both views as a sensitivity analysis. Four selected North American events with 25 lists each cannot estimate the whole TCG population. |
| 34 Main cards overlap between 1,781 community and 289 competitive identities. | The 255 competitive-only identities indicate a coverage gap. In the earlier [community audit](../hidden_audit.csv), 230/682 masked occurrences were unseen in training. Keep them in the denominator and distinguish unseen from newly released cards. |
| Alternate artwork, placeholders and incomplete restriction rows can affect inclusion. | Use canonical IDs and report exclusions. Preserve grouped duplicates and avoid treating missing prices as zero when discussing budget players. |

The [EDA results](../phase_3/FINDINGS.md) are descriptive. Training, evaluation and split decisions remain with Reut. This note is prepared for discussion and has not been sent.
