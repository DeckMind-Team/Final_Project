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

The YGOPRODeck catalogue (card metadata, via the API v7 client in `load_cards.py`) is
already loaded and running; what remains planned is an automated feed of YGOPRODeck or
YCS decklists, which is a different, not-yet-built integration. Published YCS lists were
used for David's private audits of both the 2025 dataset (`docs/david/ycs_2025/`) and the
100-deck 2026 sample (`docs/david/phases_1_2/`), not through this pipeline. `export_decks.py`
joins `decks` to `tournaments` on `tournament_id` and exports `decks.event_date` as-is — it
does not compare that date against `tournaments.start_date`; the shared `tournaments` table
held zero rows as of 19 Dec (still zero on 25 Dec), so every exported deck so far is from the
community source. As of 25 Dec, David copied both private sets into their own public-schema
Neon tables — `public.ycs_2026_test_only` (100 decks) and `public.ycs_2025_train_candidates`
(364 decks, superseding the earlier private SQLite copy) — but `export_decks.py` was not
changed to read either one, so they remain outside this diagram's export → training → serving
path (red, dashed), supporting descriptive comparison and testing only. The copy itself
predates sign-off from two still-`pending_review` competition sources behind that data
(`docs/david/phase_3/STATUS.md`), so nothing downstream should train on them yet.
`legality_service` checks a deck against the latest stored format list and assumes 3 copies
of a card with no banlist entry; it does not look up a historical, date-specific list, so the
current UI cannot promise an exported deck was legal *at a given past event*. That fallback
is why the three Maliss restrictions missing from `public.banlist_entries` since David's 15
Dec reconciliation (`docs/david/phase_3/RULES.md`) mattered: any deck checked against the
shared list would have silently passed a limited/forbidden card as unrestricted. Fixed 25 Dec
with Ziv's approval — `banlist_entries` now carries 256 rows for banlist_id 1 (was 253),
closing that gap. MLflow runs as a configured `docker-compose` service (blue, dashed) but
nothing in `ml/` logs to it yet — configured is not the same claim as "tracked".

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

## 5.4 Resources

**Machines used**

| | Spec |
| --- | --- |
| Dev/measurement machine | 13th Gen Intel Core i7-1355U (10 cores / 12 threads), 16 GB RAM, Windows 11 Home — runs the backend, the local Postgres instance, and the latency script |
| Local database | PostgreSQL in Docker Compose on the machine above |
| Hosted database | Neon serverless Postgres, AWS `us-east-1` — the dev machine is not in that region, which is why every hosted call below has a network-round-trip floor |

**Training times**

Item2Vec "trains in seconds on a CPU" per `05_model_selection_reut.md`, but the exact
wall-clock number, the machine it ran on, and inference time per deck are still `[RUN]`
placeholders in that file — Reut has not sent them yet (work plan dependency: "Reut
gives Ziv run times on 20 Dec"). This subsection will carry the real numbers once that
lands; until then, the gap is tracked here rather than guessed at.

**Slice latency** (median / p95, n = 50 requests per endpoint, measured 15 Dec)

| Endpoint | Local Postgres | Neon (hosted) |
| --- | --- | --- |
| `/health` | 6.2 ms / 32.8 ms | 368.8 ms / 528.3 ms |
| `/cards/search` | 57.2 ms / 114.8 ms | 391.1 ms / 561.7 ms |
| `/decks/recommendations` | 17.0 ms / 25.2 ms | 1,133.6 ms / 1,612.5 ms |

The ~300 ms floor on every Neon call, including the trivial `/health` check, is the
network round trip to `us-east-1`, not query cost. `/decks/recommendations` adds another
~700–900 ms on top of that floor for the Item2Vec lookup plus the legality filter — the
only one of the three with real per-request compute.

**Hosting cost options for the demo**

| Option | Cost | Fit |
| --- | --- | --- |
| Render (backend) + Vercel Hobby (web) + Neon free tier (db) | $0/month | Free tier for all three; Render's free web service sleeps after 15 idle minutes (~1 min cold-start wake), which is acceptable for a graded demo but not a live product |
| Railway Hobby (backend + web) + Neon free tier (db) | ~$5/month | No sleep; simplest to operate as one project; cheapest *paid* option for a small team |
| Render Starter (backend, no sleep) + Vercel Hobby (web) + Neon free tier (db) | ~$7/month | Backend stays warm; worth it only if the cold-start wake becomes a problem during the live pitch |

Recommendation: the free tier (Render + Vercel + Neon) is enough for the interim and
final demo — the project already runs against the real hosted Neon database (§5.3), so
the only new cost is picking a backend/frontend host, and a cold start once per demo
session is a fair trade for $0/month on a student budget. Move to Railway Hobby only if
the sleep/wake becomes disruptive during grading.

*Pricing checked December 2026; see [Render vs Railway](https://encore.dev/articles/render-vs-railway), [free hosting tiers compared](https://flaviocopes.com/hosting-free-tiers/).*
