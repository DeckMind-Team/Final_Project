# DeckMind AI

A Yu-Gi-Oh! deck-completion recommender: paste a partial deck, get legal
Top-K card suggestions with a one-line reason for each. Final project for
the Applied AI course — see `docs/guidelines/` for the assignment and
`docs/architecture/DeckMind_AI_Architecture.md` for the full system design.

## Repository layout

| Folder | What's in it |
| --- | --- |
| `backend/` | FastAPI app — `app/routes`, `app/schemas`, `app/services`, `config.py`, `database.py` |
| `web/` | React + Vite frontend — `src/components`, `src/pages`, `src/services` |
| `ml/` | Recommendation engine (`engine/recommender.py` is the stable entry point `backend` calls); training, evaluation, clustering, preprocessing still to be filled in |
| `etl/` | Data loaders (cards, ban lists, decks) that populate the database |
| `db/` | `schema.sql` (the single source of truth for the database), migrations, ad-hoc queries, seeds |
| `data/` | Local working area for datasets (gitignored — see `data/README.md`) |
| `docs/` | Architecture, database design, research, data quality, project management (work plan, feedback log, risk register), reports, presentations, guidelines |

## Quick start (Windows, PowerShell)

Needs Docker Desktop, Python 3.12+, and Node 20+.

**One click:** double-click `run.bat` — it starts the database, sets up the
backend venv and frontend `node_modules` on first run, launches both in
their own windows, and opens the app in your browser. Close those two
windows to stop the backend/frontend; `docker compose down` stops the
database.

Or step by step:

```powershell
# 1. Database
docker compose up -d                 # starts Postgres + pgvector, applies db/schema.sql on first run

# 2. Config
copy .env.example .env                # defaults match docker-compose.yml; edit for Neon or a different port

# 3. Backend
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload   # run from the repo root

# 4. Frontend (separate terminal)
cd web
npm install
npm run dev
```

Open the printed Vite URL (default `http://localhost:5173`).

To load real data (card catalog, ban lists, decks), see `etl/README.md`.

## Tests and CI

```powershell
backend\.venv\Scripts\python.exe -m pytest backend/tests -v   # from the repo root
```

`.github/workflows/ci.yml` runs the same backend tests (against a Postgres
service container + `backend/tests/fixtures/seed.sql`) plus `ruff`, and
`oxlint` + `npm run build` for the frontend, on every pull request.

## Data versioning (DVC)

Raw payloads and data exports (`data/raw`, `data/exports`) are tracked with
[DVC](https://dvc.org) instead of git, with a shared Google Drive remote.

```powershell
pip install "dvc[gdrive]"
dvc pull                      # fetch tracked data (first run asks you to sign in to Google)
dvc add data/raw/<new-file>    # track a new raw payload
git add data/raw/<new-file>.dvc
dvc push                      # upload it to the shared remote
git commit -m "Add <new-file>"
```

The remote is a shared folder (`DeckMind-AI-DVC-storage`) — ask Ziv for
access if `dvc pull`/`dvc push` asks for permission instead of a Google
sign-in prompt.

## Data setup and training

Loading real data (card catalog, ban lists, decks) is documented in
`etl/README.md`. Running the models on that data — setup, the report-run
commands, and what each run folder produces — is documented in `ml/README.md`;
that package is owned and evolving under Reut's model-selection work, so this
root README only points there rather than duplicating it.

## Experiment tracking (MLflow)

```powershell
docker compose up -d mlflow   # http://localhost:5000
```

File-backed (no separate database) — enough for a 3-person team's training
runs. `MLFLOW_TRACKING_URI` in `.env.example` points training scripts at it;
unset, `mlflow` falls back to a local `./mlruns` folder instead. Nothing in
`ml/` logs to it yet — wiring `mlflow.log_param`/`log_metric` calls into the
training scripts is for whoever runs them next, not a repo-structure change.

## Status

See `docs/project_management/work_plan.md` for what's done, in progress, or
still missing — it's the living source of truth for task completion.
