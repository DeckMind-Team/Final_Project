# Reading the tournament tables | Draft for Reut

**Current decision.** Continue reporting the 206-deck grouped run. The team has not established permission for tournament experiments or distribution. The following is a compatibility review. David has not sent data, changed credentials, assigned splits or run models.

## Readiness in Neon

Run [readiness.sql](readiness.sql) in a read-only connection. The first result is the 2025 candidate pool, the second is the frozen 2026 test set. Both were checked on 25 December.

| Table | Required role | Decks | Rows | Copies | Unmapped or placeholder | Main IDs below 10 |
|---|---|---:|---:|---:|---:|---:|
| public.ycs_2025_train_candidates | train_candidate | 364 | 14,943 | 25,975 | 0 | 0 |
| public.ycs_2026_test_only | test_only | 100 | 4,281 | 7,225 | 0 | 0 |

All rows carried the expected role. Content hashes were unique per deck and disjoint across tables. The earlier [Main ID comparison](../../phase_3/STATUS.md) found a maximum Jaccard score of 0.5333 across 36,400 cross-cohort pairs. This does not exclude other leakage. Card and group statistics used for fitting must be restricted to the approved training pool.

## Export contract to agree before use

1. The [default export](../../../../etl/loaders/export_decks.py) starts at core decks. Its source flag cannot reach these tables. Use two independent reads if approved. Keep the 2026 input out of vocabulary building, weighting, validation, tuning and model choice. No union or shared output file. Role checks constrain values, not who can read the table.
2. Keep deck IDs as text, one row per deck, section and card. Require source, event_name, event_date, banlist_date, section, card_id, quantity, content_hash and role. Reject unexpected roles, dates or counts. Source labels are HF YCS 2025 and HF YCS 2026. The community source filter would omit both. Group IDs are local to a cohort.
3. The [reader](../../../../ml/preprocessing/decks.py) takes distinct Main IDs and stores quantities separately. It ignores role and does not reject missing is_legal. The two tables lack is_legal, is_valid_partial, is_placeholder, card_archetype, archetype_label, placement_rank, deck_key, deck_name, card_name, frame_type and attribute. Avoid fabricating names, ranks or labels. Enrich card metadata from public.cards and public.archetypes using the existing catalogue joins only if authorized. No direct player identifiers are needed.
4. Verify legal status against the original dated rules and release checks before admission. The optional results_verified flag concerns evidence of finish, not legality. Requiring it drops every test deck. Treat missing legality as unresolved, never as a pass. The [restriction gap](../../phase_3/RULES.md) still needs resolution before relying on the shared snapshot.
5. Reut owns split design and ML integration. Confirm separate input paths and that each side rejects the opposite role. The core exporter and the ML reader have not been modified. No end-to-end tournament run is claimed.
