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

## 5.2 Design decisions

Four choices shape the system above. Each table compares what we built against the
alternatives we considered, grounded in what the running code actually does today —
not the 4 Nov planning document's full-scope version.

**Database: PostgreSQL vs. MongoDB vs. a graph database**

| | PostgreSQL (chosen) | MongoDB | Graph database (e.g. Neo4j) |
| --- | --- | --- | --- |
| Fit for the data | Cards, decks, deck_cards, banlists are relational with foreign keys and set membership — a natural fit for tables and joins | Would work but gains nothing: our documents would just be rows with no real schema flexibility need | Decks-as-graphs (card ↔ co-occurrence edges) fits the Item2Vec idea conceptually, but legality rules and ban-list joins are still relational |
| Vector search | `pgvector` ships in the same database, so card/deck embeddings can join directly with legality and ban-list data in one query | Needs a bolted-on vector index (Atlas Search) or a separate vector store | Not a native strength; would still need a separate vector store |
| What's actually running | One Postgres instance (hosted on Neon) holds everything, including the schema's vector columns — though nothing writes to them yet; Item2Vec currently ships as a flat file (`ml/models/item2vec.npz`), read in-process | — | — |
| Team cost | One system to provision, secure and back up for a 3-person team | A second system to operate alongside Postgres for no clear gain here | A third query language (Cypher) to learn with no payoff for the legality-rule half of the workload |

**Backend framework: FastAPI vs. Django vs. Node/Express**

| | FastAPI (chosen) | Django | Node/Express |
| --- | --- | --- | --- |
| Language match | Python — the same language as the ML code (`ml/engine`, `ml/training`), so the recommendation engine runs in-process with no RPC or serialization boundary | Python, same benefit, but heavier (ORM, admin site, templating) for an API-only service we don't need | JavaScript/TypeScript — would mean either a second language for the ML side or porting the engine, for no benefit on a 3-person team already split across Python and React |
| Validation & docs | Pydantic models validate every request/response; OpenAPI docs are generated automatically at `/docs`, which doubled as our manual test surface before the React client existed | Needs Django REST Framework bolted on for the same thing | Needs a schema library (Zod, etc.) added by hand for the same thing |
| What's actually running | `backend/app/main.py`, `routes/`, `schemas/`, `services/` — exactly this shape, verified live against both local Postgres and Neon | — | — |

**One backend service vs. a separate ML microservice**

| | One service (chosen) | Separate ML microservice |
| --- | --- | --- |
| Why | `ml.engine.recommender` is just a Python import inside `backend/app/services/`, so a request is scored with no network hop — one process to deploy, log and debug for a 3-person team on a ~60-hour budget | Would isolate heavy ML dependencies (gensim, future PyTorch) from the API's uptime, and would let the two scale independently |
| Cost of the alternative | Not worth it yet: `ml/engine/` is already its own top-level package (matching the 4 Nov plan's intended seam), so splitting it into a separate deployable service later is a packaging change, not a rewrite | Adds a second deployable, an API contract between the two, and latency for every request today — paid up front for scaling needs we don't have |
| What's actually running | `backend/app/services/recommendation_service.py` calls `ml.engine.recommender` directly; the measured Neon latency numbers (feeding the still-unwritten §5 Resources subsection) already include this in-process call, not a network hop to a second service | — |

**Frontend: React vs. Streamlit**

| | React + Vite (chosen) | Streamlit |
| --- | --- | --- |
| Fit for the UX | The web slice needs specific interactions — paste/parse a deck, show per-card legality violations, a ranked recommendation list with a reason string per card — which is standard component work in React but awkward to express in Streamlit's script-rerun model | Streamlit would get a demo on screen faster, since it skips writing a client and a build step entirely |
| Coupling | React talks to the FastAPI backend over plain `fetch` calls (`web/src/services/api.ts`), the same JSON contract any future client would use | Streamlit apps are typically one Python process that calls the model directly, which would either bypass the FastAPI backend we already built or awkwardly wrap it — undermining the backend/frontend split the architecture is built around |
| Path forward | A typed client, TanStack Query, or a design system can be layered on later without touching the backend contract | Harder to grow past a prototype: multi-page flows, custom components and fine-grained styling all fight the framework |
| What's actually running | `web/` (Vite + React + TypeScript as of the TS migration): `Home.tsx` composing `DeckInput`, `CardSearch`, `Recommendations` | — |

## 5.3 What changed since the 4 Nov plan

| Lane (4 Nov plan) | Planned | As it runs now |
| --- | --- | --- |
| Client | React SPA with TanStack Query, Zustand, typed client from OpenAPI | React + Vite + TypeScript, plain `fetch` calls (`web/src/services/api.ts`), local component state. No codegen. |
| Backend API | 4 layers, JWT auth, rate limiting, job queue client | 3 layers (routes → services → engine), no auth, no rate limiting, no queue — every request is handled synchronously in-process |
| Data layer | PostgreSQL + pgvector, Redis (queue + cache), object storage | PostgreSQL only (hosted on Neon), reached through a psycopg3 pool (`backend/app/database.py`). No Redis, no object storage — card images are not re-hosted. |
| Offline pipelines | Scheduled ETL worker + ML pipeline + MLflow, publishing back to `model_versions`/`card_embeddings`/`clusters` | ETL loaders and ML training scripts are both run by hand from the CLI (no scheduler). Training writes a flat file (`ml/models/item2vec.npz`), not database rows — `model_versions`, `card_embeddings`, `deck_cluster_assignments` etc. exist in the schema but nothing populates them yet. No MLflow. |
| External sources | 6 sources, each terms-reviewed | 2 wired up: Hugging Face yugioh-decks (community sample) and a Konami F&L CSV template. The other 4 (YGOPRODeck API, YCS decklists, tournament archive, YGOResources) are still planning-stage — see `docs/project_management/data_requirements_v2.md`. |
| Recommendation engine | 8-step pipeline: cluster-first retrieval, DAE + vector search + co-occurrence candidates, LightGBM ranker, CP-SAT constrained selection, SHAP explanations | One step: `ml.engine.recommender` calls Item2Vec nearest-neighbour scoring (`ml/training/item2vec.py`), falling back per-deck to a SQL co-occurrence baseline (`ml/engine/baseline.py`) when the model file is missing or none of the deck's cards are in its vocabulary. Explanations are the nearest-neighbour "plays like" cards, not SHAP. |
| Logging a run | `recommendation_runs` / `recommendation_items` rows per request, for replay and admin review | Not persisted — the API computes and returns a response; nothing is written back to the database about the request itself. |
| Accounts | `users`, JWT, admin console | None — no login, no per-user state. Every request is anonymous. |

What stayed the same: the legality rules (`v_deck_legality` / `backend/app/services/legality_service.py` re-derive the same thresholds), the core schema (cards/decks/deck_cards/banlists), and the shape of the pipeline itself — sources feed raw payloads, raw payloads are validated and loaded into Postgres, Postgres feeds training, training produces a model the API serves.

Why the gap is this large and not a problem: the 4 Nov document was an explicit "planning draft for the next lecturer meeting" (its own header says so), sized to the full three-pillar guidelines, not to the ~60-hour interim budget. The interim report only needs a thin, working slice across all three pillars (§Midterm checklist), which is what the diagram above shows end to end, live, against the hosted database.
