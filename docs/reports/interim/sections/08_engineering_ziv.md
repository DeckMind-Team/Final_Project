# §8 Engineering (Ziv, draft v0)

## Git workflow

Every change lands through a branch → PR → CI → review → merge cycle
(`CONTRIBUTING.md`), with a documented exception for one-line doc fixes that
go straight to `main`. `.github/workflows/ci.yml` runs on every PR: `ruff` +
`pytest` for the backend (against a Postgres service container seeded from
`backend/tests/fixtures/seed.sql`), and `oxlint` + `npm run build` (which now
runs `tsc --noEmit` first) for the frontend. Branch protection on `main` is
not enabled — it needs admin rights on the GitHub repo, which Ziv does not
hold — so the cycle is enforced by team discipline, not GitHub, for now.

## Data versioning (DVC)

Raw payloads and data exports (`data/raw`, `data/exports`) are tracked with
DVC against a shared Google Drive remote instead of committing them to git.
See `README.md` "Data versioning (DVC)" for the pull/add/push commands.

## MLflow

A file-backed MLflow tracking server runs as a `docker compose` service
(`mlflow`, `docker-compose.yml`) — no separate database, which is enough for
a 3-person team's training runs. `MLFLOW_TRACKING_URI` in `.env.example`
points at it; unset, `mlflow` falls back to a local `./mlruns` folder.
Nothing in `ml/` logs to it yet: adding `mlflow.log_param`/`log_metric` calls
to the training scripts is left to whoever runs them next, not a
repo-structure change — this section documents the tracking infrastructure,
not a claim that every run is currently tracked.

## Tests and CI

Backend: `backend/tests/test_api.py` (pytest), run against both the full
local database and a from-scratch database seeded only from
`backend/tests/fixtures/seed.sql`, matching what CI does. ML: `ml/tests`
(pytest) runs against synthetic data only (`ml/preprocessing/synthetic.py`) —
numbers from synthetic data are never reported. Frontend: `oxlint` plus a
type-checked (`tsc --noEmit`) production build. All three run automatically
on every pull request via `.github/workflows/ci.yml`.

## README structure

`README.md` (repo root): purpose, repository layout, quick start, data setup
and training (pointing to `etl/README.md` and `ml/README.md` respectively,
rather than duplicating component-owned docs), experiment tracking, tests
and CI, data versioning, and a status pointer to `docs/project_management/work_plan.md`.
Component READMEs (`etl/README.md`, `ml/README.md`) own the setup and
command-level detail for their own package. Licences: none declared yet —
open item, not expected to block the interim submission.
