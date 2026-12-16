# Contributing

Substantive changes land through a pull request — no direct commits to `main` for those.

1. Branch off `main`: `git checkout -b <area>/<short-description>` (e.g. `docs/pr-review-workflow`, `backend/fix-legality-check`).
2. Commit and push the branch, then open a PR into `main`.
3. CI (`.github/workflows/ci.yml`) runs lint + tests on every PR automatically.
4. Get at least one review from a teammate before merging. Address comments with new commits on the same branch.
5. Merge once CI is green and the PR is approved; delete the branch after merging.

**Exception — trivial fixes:** typos, checklist/status-line syncs, and other one-line doc edits that don't change meaning can be committed straight to `main`. No branch, no PR, for these.

This applies to every contributor (Reut, David, Ziv) and every part of the repo (backend, web, ml, etl, db, docs).
