# DeckMind · David's interim submission

**15 December 2026.** The community analysis is reproducible. No dated competitive cohort has been cleared and validated. The private export and all newly generated files remain local to this checkout.

## Reading order

1. [Data card](data_card.md) and [executed EDA notebook](EDA_v2.ipynb)
2. [Source decisions, dated references and fallback](references.md) and [event inventory](events.csv)
3. [ERD and 82-column dictionary](database.md) or [CSV](dictionary.csv)
4. [Model, chronology and architecture review](review.md), [five-model results](community_results.md) and [hidden-card audit](hidden_audit.csv)
5. [Tool survey](../reports/interim/sections/02_tools_david.md), [use case and KPIs](../reports/interim/sections/03_use_case_david.md), [data chapter](../reports/interim/sections/04_data_david.md) and [fairness and privacy](../reports/interim/sections/07_fairness_david.md)

## Evidence and next decision

| Planned deliverable | Evidence | Remaining action |
| --- | --- | --- |
| Source review | Five original sources, alternative sources, two permission requests sent | Record written answers by use and source. Other requests remain drafts. |
| Banlists | [10 staged dates](history_counts.csv), full catalogue mapping, ML round trip and [discrepancy report](history_differences.csv) | Check earlier exceptions and regions. Resolve the shared list only with David's approval. |
| Tournament sample | Eight North American events plus three European leads | No permitted raw export received. Target 300 validated unique lists or a separate test-only set of about 100. |
| Community data | Read-only exports, SHA-256 manifest, SQLite checks, grouped evaluation | Private handoff prepared locally. No upload or team message. |
| Analysis | [Funnel and sizes](figures/quality.png), [prevalence and labels](figures/distribution.png), [joint counts](figures/pairs.png), [missingness](figures/missing.csv), [correlations](figures/spearman.csv) | Monthly counts and time comparison await validated tournament data. |
| Report and review | Four English drafts, appendix material, integration notes and AI disclosure | Team review, final figure numbering and comments after integration. |

## Private handoff

Location from the repository root is `data/exports/david_20261215/`. Git ignores this directory. Use decks_export.csv and cards_export.csv for the current grouped experiment. Do not attach banlists.csv to undated decks. The historical file and audit.sqlite are local staging copies. The successful experiment is hf_verified. An earlier run in hf_check encountered a Windows console encoding error at final printing.

## Reproduction

Use a clean checkout or a separate output copy to preserve the dated run. Run from the root with Python 3.12, the project ML dependencies, Node with fetch, and the project Neon connection in DATABASE_URL. The notebook requires Jupyter for interactive execution. The recorded run used pandas 3.0.1, NumPy 2.3.5, matplotlib 3.11.2 and scikit-learn 1.10.0. Do not paste credentials into source files. Export and history downloads skip existing filenames. A fresh upstream snapshot may differ.

```powershell
$env:PYTHONPATH = (Get-Location).Path
$env:PYTHONUTF8 = "1"
node docs/david/export.mjs
node docs/david/history.mjs
python docs/david/prepare.py
python -m ml.evaluation.evaluate --decks data/exports/david_20261215/decks_export.csv --split grouped --seeds 5 --models popularity cooccurrence archetype item2vec item2vec_hybrid --out data/exports/david_20261215/hf_verified
python docs/david/publish.py
python docs/david/diagnostics.py
python docs/david/check_events.py
```

The publication script executes eda.py and builds the notebook. The run-specific checks intentionally fail on changed counts. Record a new revision when the data changes.

## Tournament intake after permission

Retain the permission record separately. Verify the event, Advanced format, region, all sections including confirmed empty ones, and applicable rules. Keep raw files only where allowed. Remove player names and use opaque deck keys before ingestion. Map alternate artwork to canonical passcodes. The preflight expects the deck template plus source, section_confirmed and region_checked. Set each confirmation to yes only after review. Use one event date per tournament. The output directory must be new.

```powershell
python docs/david/event_audit.py data/raw/authorized_decks.csv data/exports/david_event_review
```

This produces anonymized issue rows, provisional counts and partition checks where possible. It never writes to Neon. It is a conservative screen, including quarantine of missing release dates. Review issue rows, event identity, provisional banlists and regional exceptions before import. The existing loader can update rows and replace membership data. Inspect proposed conflicts before using it and obtain David's approval for any changes to existing contributions. The notebook accepts a separately validated tournament export named validated_tournaments.csv in the private handoff directory. It does not infer event dates for the community sample.
