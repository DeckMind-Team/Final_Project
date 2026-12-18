# Appendices (Ziv, draft v0)

<!-- Matches Interim_Report_Template.md's Appendices list (A-E). Figure/table numbers
below are provisional per-appendix (A1, B1, ...) - final sequential numbering across
the whole report is assigned at the Phase 4 merge, per the template's numbering
convention. B and C point at files owned by David rather than duplicating their
content here, so the appendix always reflects the current version of his work at
merge time instead of a frozen copy. -->

## Appendix A — Architecture diagram

The same diagram as §5.1 (`05_architecture_ziv.md`), reproduced standalone as the
template's Appendix A entry.

```mermaid
flowchart LR
  subgraph SRC["Sources"]
    HF[Hugging Face<br/>yugioh-decks]
    BAN[Konami F&amp;L list<br/>·CSV template]
    MORE[["4 more sources planned:<br/>YGOPRODeck API, YCS decklists,<br/>tournament archive, YGOResources"]]:::planned
  end

  subgraph ETL["ETL loaders · etl/loaders/*.py, run by hand"]
    LOAD["load_cards.py<br/>load_decks.py<br/>load_banlists.py"]
  end

  RAW[("raw_payloads<br/>content-hash dedup")]
  QUALITY[("ingestion_runs +<br/>data_quality_issues")]
  PG[("PostgreSQL · Neon<br/>cards, decks, deck_cards,<br/>banlists, banlist_entries")]

  subgraph MLTRAIN["ML training · offline, run by hand"]
    EXPORT["export_decks.py"]
    PREP["preprocessing/decks.py"]
    TRAIN["training/item2vec.py<br/>+ baselines.py"]
    EVAL["evaluation/evaluate.py<br/>metrics + significance"]
    CLUSTER["clustering/cluster_decks.py"]
    EXPORT --> PREP --> TRAIN --> EVAL
    PREP --> CLUSTER
  end

  MODELFILE[("ml/models/item2vec.npz")]

  subgraph BACKEND["Backend API · FastAPI, backend/app"]
    ROUTES["routes"]
    SVC["services: recommendation,<br/>legality, card"]
    ENGINE["ml.engine.recommender<br/>Item2Vec, falls back to<br/>co-occurrence baseline"]
    ROUTES --> SVC --> ENGINE
  end

  WEBAPP["React + Vite · web/"]

  PLANNED[["Planned, not built:<br/>auth/JWT, Redis job queue, MLflow,<br/>object storage/CDN, recommendation_runs<br/>persistence, DAE/LightGCN/ranker/SHAP"]]:::planned

  HF --> LOAD
  BAN --> LOAD
  LOAD --> RAW --> PG
  LOAD --> QUALITY
  PG --> EXPORT
  TRAIN --> MODELFILE --> ENGINE
  SVC --> PG
  WEBAPP <--> ROUTES

  classDef planned fill:#f4f4f4,stroke:#999,stroke-dasharray: 4 4,color:#888;
```

*Figure A1. The system as it runs today — sources → ETL → PostgreSQL → offline
training → backend API → web client. Dashed grey boxes are 4 Nov plan items not
yet built.*

## Appendix B — ERD and data dictionary

Full ER diagram and column-by-column data dictionary for the seven shared core
tables (`cards`, `deck_cards`, `decks`, `tournaments`, `banlists`,
`banlist_entries`, `data_sources`): **`docs/david/database.md`** (David, delivered
15 Dec). Inlined in full at the Phase 4 merge rather than copied here, so the
appendix always carries his current version.

## Appendix C — EDA figures

Six figures from David's EDA v2 (`docs/david/phase_3/`, delivered 15 Dec;
full write-up in `FINDINGS.md`), comparing the 206-deck undated community
sample against the 100-deck dated 2026 YCS sample.

![Prevalence of leading cards and inferred labels](../../../david/phase_3/comparison.png)

*Figure C1. Card and archetype-label prevalence, community vs. YCS.*

![Sample counts and event-level percentages](../../../david/phase_3/events.png)

*Figure C2. Decks sampled per 2026 event and top-card share by event — descriptive
only; the community sample has no reliable event dates, so no 2017-to-2026 trend
is claimed.*

![Main deck size and card-prevalence-by-rank](../../../david/phase_3/distribution.png)

*Figure C3. Main deck size distribution and card prevalence by rank (log-log),
community vs. YCS.*

![Inferred labels and same-size sampling](../../../david/phase_3/sensitivity.png)

*Figure C4. Bias and sensitivity check: archetype-label diversity under
equal-size resampling, community vs. YCS.*

![Community co-occurrence, top 30 cards](../../../david/phase_3/pairs_Community.png)

*Figure C5. Co-occurrence heatmap, top 30 Main cards, community sample.*

![YCS co-occurrence, top 30 cards](../../../david/phase_3/pairs_YCS.png)

*Figure C6. Co-occurrence heatmap, top 30 Main cards, YCS sample.*

## Appendix D — Web slice screenshots

Three flows through the live web client (`web/`, backend verified against
Neon), captured 15 Dec.

![Legal deck with recommendations](../../../screenshots/web_slice_legal_deck.jpg)

*Figure D1. A legal deck: recommendations returned with a one-line reason per card.*

![Illegal deck with violations shown](../../../screenshots/web_slice_illegal_deck.jpg)

*Figure D2. An illegal deck: section/copy violations surfaced to the user.*

![Unknown card warning](../../../screenshots/web_slice_unknown_card.jpg)

*Figure D3. A card not in the catalogue: flagged instead of silently dropped.*

## Appendix E — AI-assistance disclosure

Per the guidelines (slide 31): Ziv used Claude Code, an AI coding/writing
assistant, throughout Phases 1–4 of his own work — repository scaffolding
(CI, DVC, MLflow infrastructure, `CONTRIBUTING.md`), drafting §5, §8, §9 and
this appendix, and auditing `work_plan.md` for stale or inconsistent status
claims. All AI-drafted text and code was reviewed, checked against the
running system or the underlying data, and edited by Ziv before being
committed; no AI output was merged unreviewed. This entry covers Ziv's work
only — Reut and David should each add their own AI-assistance disclosure
here (or confirm they used none) before the content freeze.
