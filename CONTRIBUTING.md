# Contributing

Substantive changes land through a pull request — no direct commits to `main` for those.

1. Switch to the existing `review` branch and sync it with GitHub and `main`. No new branch is required for each task.
2. Commit and push to `review`. Open a PR from `review` into `main`, or update the existing PR. Check the full diff because the branch is shared.
3. CI (`.github/workflows/ci.yml`) runs lint + tests on every PR automatically.
4. Teammate review and approval are optional. Address any feedback with new commits on `review`.
5. Merge once CI is green. Keep `review` for the next task.

**Exception — trivial fixes:** typos, checklist/status-line syncs, and other one-line doc edits that don't change meaning can be committed straight to `main`. No branch, no PR, for these.

This applies to every contributor (Reut, David, Ziv) and every part of the repo (backend, web, ml, etl, db, docs).
