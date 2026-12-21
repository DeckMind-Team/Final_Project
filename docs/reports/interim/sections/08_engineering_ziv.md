# §8 Engineering (Ziv, draft v0)

## Git workflow

Every substantive change lands through a shared `review` branch → PR → CI →
merge cycle (`CONTRIBUTING.md`); teammate review and approval are optional,
and one-line doc fixes (typos, checklist syncs) can skip the branch and PR
entirely. `.github/workflows/ci.yml` runs on every PR: `ruff` + `pytest` for
the backend (against a Postgres service container seeded from
`backend/tests/fixtures/seed.sql`), and `oxlint` + `npm run build` (which now
runs `tsc --noEmit` first) for the frontend. Branch protection on `main` is
intentionally not enabled now that the repo sits under the DeckMind-Team
GitHub org — team discipline enforces the workflow instead of a GitHub rule,
a deliberate choice rather than a gap caused by missing admin rights.

## Data versioning (DVC)

Raw payloads and data exports (`data/raw`, `data/exports`) are configured for
DVC tracking against a shared Google Drive remote instead of committing them
to git; see `README.md` "Data versioning (DVC)" for the pull/add/push
commands. This describes the configuration, not evidence that artifacts are
currently tracked — no `.dvc` pointer, `dvc.yaml` or `dvc.lock` exists yet
(see `docs/david/phase_5/REVIEW.md#private-storage`). Before any
directory-wide `dvc add`, exclude David's and Ziv's private exports
(`data/exports/david_*`, the private SQLite database, the review ZIPs) —
prefer an explicit allowlist of approved files over tracking a whole
directory, and check each path with `dvc check-ignore` first.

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
