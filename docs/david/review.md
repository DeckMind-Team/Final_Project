# Integration review · 15 December 2026

These comments accompany the existing team chapters. The authors' documents and implementation remain unchanged.

## For Reut · §6

**Community evaluation.** The private decks_export.csv loads through the current ML reader. Five grouped seeds each produced 145/31/30 decks with zero connected-component overlap. Across the five rounds the test set contained 112 distinct decks. The run used default parameters and the PPMI–SVD implementation. Report this as a community diagnostic. It does not implement the planned validation tuning or the primary chronological target. [Full metrics](community_results.md).

| Model | Recall@20 | NDCG@20 | Coverage@20 | Mean popularity@20 |
| --- | ---: | ---: | ---: | ---: |
| Popularity | .162 | .110 | .020 | .174 |
| Co-occurrence | .302 | .190 | .097 | .147 |
| Archetype | .343 | .254 | .171 | .112 |
| Item2Vec (PPMI) | .315 | .289 | .211 | .065 |
| Hybrid | .373 | .280 | .171 | .113 |

The hybrid recovered the largest fraction of hidden cards at 20, while the standalone embedding scored higher on ranking and coverage. Keep the comparison descriptive pending the dated experiment. The per-seed difference in mean Recall@20 for hybrid versus co-occurrence is .071. The report's separate paired calculation averages repeats within each deck first, giving .0853. State the aggregation with either number. The five runs reuse decks and do not represent five independent samples of players.

**Cold start.** The [card audit](hidden_audit.csv) found 230 unseen, 19 staple and 433 other seen masked occurrences per model. Hybrid recovered 0, 18 and 233 respectively. Co-occurrence recovered 0, 19 and 184. Performance on other seen cards accounts for the gain. Nineteen staple observations are too few to generalize. The 30% threshold was computed within training splits. Treat the notebook's inferred tie group separately from the ML reader's first-match tie breaking.

**Chronology.** The [current split](../../ml/preprocessing/splits.py) moves all members of a cross-boundary component into the earliest partition. [Diagnostic](diagnostics.py) reproduces future information entering training with 20 synthetic records, two per date from 1–10 January 2025. The first and last share a group. Training then includes 10 January, testing starts 9 January, and one date spans both. This affects the proposed dated test only. No competitive scores have been run.

[Independent check](event_audit.py) fixes calendar boundaries first, retains a group's earliest partition and quarantines later cross-boundary copies. It checks strict date order and requires two distinct retained test dates. On the example it removes only record 19. Report discarded counts, keep undated data separate and confirm that event identity and dates agree. This code does not change the shared evaluation harness. Reconcile the splitting policy before a dated run.

## For Ziv · §5 and §9

- The diagram correctly traces manual loaders, raw and quality records, PostgreSQL, offline export, model code and API. The catalogue API is marked planned although the existing catalogue and source register document its use. Distinguish the available manual loader from a scheduled service.
- The model path represents an optional file. The local default model file was absent during review. A different configured deployment could load it. Check the active engine before labelling a screenshot as Item2Vec. The hybrid evaluation result cannot be attributed to the production API.
- The service selects the latest stored list for a format. Historical event checks require the date-specific lookup. The sole shared list is dated 19 November. Earlier inserts alone would not repair [the three missing restrictions](history_differences.csv). The loader replaces entries for matching dates. Keep shared writes on hold until the owner approves reconciliation.
- The [export](../../etl/loaders/export_decks.py) reads decks.event_date. The event table uses tournaments.start_date. Join the latter by tournament_id. Avoid referring to a nonexistent tournaments.event_date.
- Include the acquisition risk in §9. No approved dated cohort has been validated. Limit the interim claim to the community experiment. Confirm permission, chronology and event coverage before switching to the main evaluation.

## Proposed AI disclosure for appendix E

OpenAI Codex assisted with source discovery, drafting and sending two approved permission requests, read-only database extraction, data-quality checks, exploratory analysis, preparation of candidate historical restrictions, reproducible scripts, synthetic tests and drafting the data-related report sections. The team should verify the cited material, permissions, code, analysis and final wording before submission. Synthetic tests were used only to check software behavior. No synthetic tournament performance was reported.
