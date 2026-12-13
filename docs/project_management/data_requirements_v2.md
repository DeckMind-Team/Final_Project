# Data requirements v2 (Reut → David)

Written 13 Dec 2026 (planned for 2 Dec). What the ML harness needs from the dated dataset, and how it will be checked on arrival.

## Format

The CSV from `etl/loaders/export_decks.py` (one row per deck × section × card) is the contract. The harness reads these columns; everything else is optional.

| Column | Required | Used for |
| --- | --- | --- |
| `deck_id` | yes | grouping rows into decks; paired tests |
| `section` | yes | we model `main`; `extra` and `side` kept for later |
| `card_id` | yes | canonical passcode (alt arts mapped to one id) |
| `quantity` | yes | copies (1–3) |
| `event_date` | yes for TCG data | time-based split; ban list in force |
| `source` | yes | report results per source; never mix HF and TCG in one table without saying so |
| `is_legal` | yes | only legal decks are used (`v_deck_legality`) |
| `event_name` | recommended | keeps one event inside one split; data card |
| `card_archetype` | recommended | archetype-popularity baseline; error analysis |
| `archetype_label` | recommended | ARI/NMI check of the deck clusters |
| `is_placeholder` | recommended | placeholder cards are dropped |
| `placement` / `placement_rank` | optional | possible weighting later |

Plus the card catalog (`--cards cards_export.csv`) for names and card kind in the error analysis.

## Ban lists

`banlists.csv` in `etl/templates/banlist_template.csv` format (`format,effective_date,card_id,card_name,status`), **full snapshots** (every card on each list, not only the changes), TCG, covering every event date in the dataset plus the list in force before the first event.

## Scope

- TCG Advanced only; date range 2025-01-01 → latest event (as in `Dataset_Selection.md`).
- Minimum 300 unique legal decks after validation; ideal 1,000. Below 300 → Plan B (below).
- At least 3 distinct event dates, and enough events that the newest ~15% of decks spans more than one event.

## Checks the harness runs on arrival (David can run them first)

```
python -m ml.evaluation.evaluate --decks data/exports/decks_export.csv --banlist data/raw/banlists.csv \
    --split time --seeds 1 --models popularity cooccurrence --out ml/results/check
```

then look at `run_info.json`: `n_decks`, `n_groups` (many fewer groups than decks = many near-duplicates), `date_range`, `sources`, and the split sizes.

## Plan B

If fewer than 300 dated legal decks by 13 Dec + 3 days: we train on the HF community sample (allowed since the 9 Dec feedback-log entry) and use the hand-collected recent top decks as a test-only set, reported as a separate table with the limitation stated in §4 and §9.
