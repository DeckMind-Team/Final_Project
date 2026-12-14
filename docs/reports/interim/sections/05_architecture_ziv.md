# §5 Architecture — the system as it runs now (Ziv, draft v0)

<!-- Code: backend/app/, ml/engine/, ml/training/, ml/evaluation/, etl/loaders/, db/schema.sql.
Supersedes the diagram in docs/architecture/DeckMind_AI_Architecture.md (dated 4 Nov 2026,
which is the target/planning version) for report purposes. Design-decision trade-off tables
and the resources subsection (machine, timings, hosting cost) are separate TBDs. -->

## 5.1 Diagram

Five stages, left to right, matching how a deck actually gets from a source file to a
recommendation today: sources → ETL (raw payloads, validation) → PostgreSQL → ML training
(offline, by hand) → the backend API and web client. Dashed grey boxes are parts of the
4 Nov plan that are not built yet; everything else in the diagram is real, running code,
verified live against the hosted database on 9 and 14 Dec.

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

## 5.2 What changed since the 4 Nov plan

| Lane (4 Nov plan) | Planned | As it runs now |
| --- | --- | --- |
| Client | React SPA with TanStack Query, Zustand, typed client from OpenAPI | React + Vite, plain `fetch` calls (`web/src/services/api.js`), local component state. No codegen. |
| Backend API | 4 layers, JWT auth, rate limiting, job queue client | 3 layers (routes → services → engine), no auth, no rate limiting, no queue — every request is handled synchronously in-process |
| Data layer | PostgreSQL + pgvector, Redis (queue + cache), object storage | PostgreSQL only (hosted on Neon), reached through a psycopg3 pool (`backend/app/database.py`). No Redis, no object storage — card images are not re-hosted. |
| Offline pipelines | Scheduled ETL worker + ML pipeline + MLflow, publishing back to `model_versions`/`card_embeddings`/`clusters` | ETL loaders and ML training scripts are both run by hand from the CLI (no scheduler). Training writes a flat file (`ml/models/item2vec.npz`), not database rows — `model_versions`, `card_embeddings`, `deck_cluster_assignments` etc. exist in the schema but nothing populates them yet. No MLflow. |
| External sources | 6 sources, each terms-reviewed | 2 wired up: Hugging Face yugioh-decks (community sample) and a Konami F&L CSV template. The other 4 (YGOPRODeck API, YCS decklists, tournament archive, YGOResources) are still planning-stage — see `docs/project_management/data_requirements_v2.md`. |
| Recommendation engine | 8-step pipeline: cluster-first retrieval, DAE + vector search + co-occurrence candidates, LightGBM ranker, CP-SAT constrained selection, SHAP explanations | One step: `ml.engine.recommender` calls Item2Vec nearest-neighbour scoring (`ml/training/item2vec.py`), falling back per-deck to a SQL co-occurrence baseline (`ml/engine/baseline.py`) when the model file is missing or none of the deck's cards are in its vocabulary. Explanations are the nearest-neighbour "plays like" cards, not SHAP. |
| Logging a run | `recommendation_runs` / `recommendation_items` rows per request, for replay and admin review | Not persisted — the API computes and returns a response; nothing is written back to the database about the request itself. |
| Accounts | `users`, JWT, admin console | None — no login, no per-user state. Every request is anonymous. |

What stayed the same: the legality rules (`v_deck_legality` / `backend/app/services/legality_service.py` re-derive the same thresholds), the core schema (cards/decks/deck_cards/banlists), and the shape of the pipeline itself — sources feed raw payloads, raw payloads are validated and loaded into Postgres, Postgres feeds training, training produces a model the API serves.

Why the gap is this large and not a problem: the 4 Nov document was an explicit "planning draft for the next lecturer meeting" (its own header says so), sized to the full three-pillar guidelines, not to the ~60-hour interim budget. The interim report only needs a thin, working slice across all three pillars (§Midterm checklist), which is what the diagram above shows end to end, live, against the hosted database.
