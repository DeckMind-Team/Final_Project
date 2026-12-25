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
    YGOCAT[YGOPRODeck API v7<br/>card catalogue · already loaded]
    BAN[Konami F&amp;L list<br/>·CSV template]
    MORE[["4 more planned: an automated<br/>YGOPRODeck/YCS decklist feed,<br/>tournament archive, YGOResources —<br/>none automated yet"]]:::planned
  end

  subgraph ETL["ETL loaders · etl/loaders/*.py, run by hand"]
    LOAD["load_cards.py<br/>load_decks.py<br/>load_banlists.py"]
  end

  subgraph PGBOX["PostgreSQL · Neon"]
    PG[("cards, decks, deck_cards,<br/>tournaments, banlists,<br/>banlist_entries")]
    RAW[("raw_payloads<br/>content-hash dedup")]
    QUALITY[("ingestion_runs +<br/>data_quality_issues")]
  end

  subgraph MLTRAIN["ML training · offline, run by hand"]
    EXPORT["export_decks.py · joins tournaments<br/>via tournament_id, exports<br/>decks.event_date, legality flags"]
    PREP["preprocessing/decks.py<br/>legal-only + Main-section filter"]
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
    ENGINE["ml.engine.recommender<br/>Item2Vec, falls back to a<br/>co-occurrence baseline —<br/>the experimental hybrid score<br/>is not wired in here"]
    ROUTES --> SVC --> ENGINE
  end

  WEBAPP["React + Vite · web/"]

  MLFLOW[["MLflow tracking service<br/>configured (docker-compose) —<br/>no training run logs to it yet"]]:::configured

  PRIVATE[["Outside this pipeline:<br/>public.ycs_2026_test_only (100 decks) +<br/>public.ycs_2025_train_candidates (364 decks) —<br/>copied to Neon 25 Dec, ahead of pending usage<br/>approval; still never exported, trained on or served"]]:::private

  PLANNED[["Planned, not built:<br/>auth/JWT, Redis job queue,<br/>object storage/CDN, recommendation_runs<br/>persistence, DAE/LightGCN/ranker/SHAP"]]:::planned

  HF --> LOAD
  YGOCAT --> LOAD
  BAN --> LOAD
  LOAD --> RAW --> PG
  LOAD --> QUALITY --> PG
  PG --> EXPORT
  TRAIN --> MODELFILE --> ENGINE
  SVC --> PG
  WEBAPP <--> ROUTES

  classDef planned fill:#f4f4f4,stroke:#999,stroke-dasharray: 4 4,color:#888;
  classDef configured fill:#eef3fb,stroke:#6a8fc2,stroke-dasharray: 2 2,color:#345;
  classDef private fill:#fdecec,stroke:#c66,stroke-dasharray: 2 2,color:#833;
```

*Figure A1. The system as it runs today — sources → ETL → PostgreSQL → offline
training → backend API → web client. Dashed grey boxes are 4 Nov plan items not
yet built; the dashed blue box is configured infrastructure not yet logging
anything; the dashed red box is data outside this pipeline. `banlist_entries`
carries 256 rows for banlist_id 1 as of 25 Dec (was 253) after the three missing
Maliss restrictions flagged in `docs/david/phase_3/RULES.md` were inserted with
Ziv's approval.*

## Appendix B — ERD and data dictionary

Full ER diagram and column-by-column data dictionary for the seven shared core
tables (`cards`, `deck_cards`, `decks`, `tournaments`, `banlists`,
`banlist_entries`, `data_sources`): **`docs/david/database.md`** (David, delivered
15 Dec). Inlined in full at the Phase 4 merge rather than copied here, so the
appendix always carries his current version. A 25 Dec supplement
(`docs/david/phase_5/dec25/SCHEMA.md`) maps the two new public tournament-copy
tables plus David's three private schemas (28 tables/views total) for his own
reconciliation — kept out of this shared-schema appendix per his review note,
since neither public copy carries a foreign key back to the core `decks` table.

## Appendix C — EDA figures

Six figures from David's EDA v2 (`docs/david/phase_3/`, delivered 15 Dec;
full write-up in `FINDINGS.md`), comparing the 206-deck undated community
sample against the 100-deck dated 2026 YCS sample. C1–C6 all resolve against
his standalone report, which numbers the same six figures differently — map by
file at the Phase 4 merge, not by number: C1↔standalone Fig. 2, C2↔3, C3↔1,
C4↔4, C5↔5, C6↔6.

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

*Figure C5. Co-occurrence heatmap, top 30 Main cards, community sample — each
cell is the percentage of decks containing both cards; the diagonal gives
each card's own prevalence.*

![YCS co-occurrence, top 30 cards](../../../david/phase_3/pairs_YCS.png)

*Figure C6. Co-occurrence heatmap, top 30 Main cards, YCS sample — each cell
is the percentage of decks containing both cards; the diagonal gives each
card's own prevalence.*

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
committed; no AI output was merged unreviewed.

David used OpenAI Codex to help locate sources, prepare and send two
permission requests with his approval, extract and clean data, check
historical restrictions, compare deck lists with official publications,
generate exploratory figures and draft his report sections. He also used it
to review data consistency across chapters and check the handoff files. The
review used database queries, saved exports, source checksums and
comparisons with published lists. Synthetic fixtures were used for software
checks only; no synthetic tournament results were reported, and the private
tournament records were excluded from model training. This draft does not
attest to an independent human review of every generated line
(`docs/david/phase_5/APPENDIX_E.md`).

These two entries cover Ziv's and David's work only — Reut should add her
own AI-assistance disclosure here (or confirm she used none) before the
content freeze.
