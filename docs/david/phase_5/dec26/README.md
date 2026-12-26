# David’s data review, 26 December 2026

Start with the [Hebrew briefing](briefing.html), [report](../../phase_4/David.pdf), [evidence review](EVIDENCE.md) and [assembly checklist](CHECKLIST.md). The report describes the community experiment. Tournament checks are separate. All checks below ran against the 26 December working copy or read-only Neon session.

## Access and handoff

[Access audit](access.py) found three login roles with schema usage and table SELECT, including managed service roles. All three can read both copies. None can read just one. The project connection reads both. Neither table grants SELECT to the PostgreSQL PUBLIC role. Row-level security is off. These results describe the inspected database roles. They cannot identify individuals, prove lack of indirect access or imply internet visibility.

Both tournament sources were pending_review. No experiment or distribution was authorized. Before use, document the allowed purpose separately for each source. Ask the database owner to provision distinct least-privilege readers, then test both positive and negative reads as each reader, including inherited rights, views and alternate access paths. A training reader must never see the holdout. Share the [reader contract](../dec25/HANDOFF.md) with Reut only after coordination. No credentials or grants were changed.

[Separate exporter](separate_export.py) is a dormant implementation for review, outside the team loader. It accepts one fixed cohort at a time, requires a reviewed login and private directory, checks the source register and opposite-table privileges, validates the dated rows against local reference files and writes only to a new file outside the repository. The allowlist is empty. No live export was attempted. The three [negative tests](test_gates.py) exercise denial conditions only. Verify approved destinations, indirect permissions, output compatibility and frozen hashes before any future activation. This is not an end-to-end ML integration.

## Quality findings

| Pool | Decks | Memberships | Copies | Pairs ≥70% within pool |
|---|---:|---:|---:|---:|
| 2025 candidates | 364 | 14,943 | 25,975 | 2,075 |
| 2026 tests | 100 | 4,281 | 7,225 | 289 |
| 2026 private research | 717 | 31,885 | 52,794 | 1,631 |

[Offline checks](quality.py) found zero duplicate full compositions within each pool and zero deck failures for canonical ID mapping, section placement, sizes, quantities, release dates and combined limits under the project’s provisional snapshots. Research dates come from the local audit and the latest applicable snapshot was derived for each date. The private 2025 export retains its original private_review label. The shared candidate copy uses train_candidate.

Across pools no pair reached Jaccard 0.70 on distinct Main IDs. Maximum similarity was 53.33% for candidates versus tests, 69.23% for candidates versus research and 69.57% for tests versus research. At 70% two comparisons are close to the cutoff. Similarity inside each pool remains material. Preserve groups when coordinating future splits with Reut. No split was changed.

Neon checks confirmed 364 and 100 distinct hashes, zero cross-pool hash matches, expected counts and no missing dates, quantities or hashes or mixed metadata under the tested conditions. This run did not compare every remote membership with local rows. Tournament placement evidence is evaluated [separately](EVIDENCE.md).

## Reproduction

Run from the repository root using Python 3.11+ and the original local files. Access checks require psycopg and an authorized DATABASE_URL. Official checks require Node with fetch and internet access. Page changes may require review. No local exports are bundled.

```text
python -B docs/david/phase_5/dec26/access.py
python -B docs/david/phase_5/dec26/test_gates.py
python -B docs/david/phase_5/dec26/quality.py
python -B docs/david/phase_5/dec25/analysis.py
python -B docs/david/phase_5/dec26/official.py
python -B docs/david/phase_5/dec26/research.py
```
