# Neon tournament supplement | 25 December

The [field inventory](columns.csv) gives schema, relation, column, SQL type and nullability. The [constraint inventory](constraints.csv) lists exact keys and checks. Together they cover 28 tables and four views including only the two tournament copies in public. This supplements the core ERD.

Solid arrows point from child to parent by foreign key. Dotted arrows show derivation only. The first block abbreviates david_plan_b_20261215 as B and david_ycs_2025_private as Y. The last block covers david_2026_research_private.

```mermaid
flowchart LR
 B_runs --> B_sources
 B_rules --> B_runs
 B_cards --> B_runs
 B_entries --> B_rules
 B_entries --> B_cards
 B_events --> B_rules
 B_events --> B_runs
 B_issues --> B_events
 B_issues --> B_runs
 B_decks --> B_runs
 B_decks --> B_events
 B_members --> B_cards
 B_members --> B_decks
 B_members -.-> public.ycs_2026_test_only
 Y_runs --> Y_sources
 Y_entries --> Y_rules
 Y_entries --> Y_cards
 Y_events --> Y_rules
 Y_decks --> Y_events
 Y_audit --> Y_decks
 Y_members --> Y_cards
 Y_members --> Y_decks
 Y_members -.-> public.ycs_2025_train_candidates
 priority --> audit
 deck_cards --> audit
 deck_cards --> cards
```

## Reading the fields

- **Sources and runs** correspond to data_sources and ingestion_runs. URL, scope and external_clearance describe provenance and use limits. The import timestamp, payload digest, counting unit, input, accepted, rejected and reserve counts describe a run. In data_quality_issues, shard and record locate the source rejection and reason explains it. Private source_files holds file identity, checksum and payload.
- **Events and rules** correspond to tournaments, banlists and banlist_entries. The event name, date and rule ID form the deck reference. Calendar and publication identify supporting evidence. The effective date selects the format snapshot. Status and max_copies restrict a card across sections. Cards record Extra eligibility and TCG release date.
- **Members** are deck_cards. A quantity counts copies of one ID in one section of one list. The summary views sum copies by section. Legality views flag copy and section violations and distinguish complete and partial lists. Check release dates separately.
- **Decks and Y audit** distinguish source placement from published evidence. Digest or content_hash identifies composition, while similarity_group or near_duplicate_group clusters related lists. official_audit_v2 separates reported finish, publication label, composition match, exact rank, indirect evidence and joint verification.
- **Public copies** repeat deck metadata per member. Source and origin identify provenance, event_tier and format describe competition, banlist_date selects rules, role separates candidates from tests and results_verified flags supported finishes. Neither copy has foreign keys to core decks. Count distinct deck_id within each table. Never sum placement or infer legality from role.
- **Research** uses composition_id instead of deck_id. Audit records event, day, reported placement, composition comparison, result evidence and official rank. Cards count strict decks and mark novelty against the 464 and community pools, composition matches and joint matches. Priority orders selections by step and incremental IDs. Extra_cards counts wider occurrences outside strict coverage. No join from that index to strict deck membership is implied.
