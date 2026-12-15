# DeckMind data card · 15 December 2026

**Intended use.** Study recovery of masked Main Deck card identities on the [HF community sample](https://huggingface.co/datasets/feregrino/yugioh-decks). This is an undated sample. Do not use it to estimate contemporary competitive performance, historical legality or win rate.

| Unit | Observed | Interpretation |
| --- | ---: | --- |
| Catalogue cards | 14,683 | 512 missing TCG release dates. Check eligibility independently where dates are missing. |
| Imported decks | 245 | 9,904 distinct deck × section × card records, no player fields in the export. |
| Excluded decks | 39 | 29 exceed the Extra Deck maximum, 10 violate copy limits. No overlap. |
| Passing decks | 206 | 84.1% of imports. 202 connected groups using Jaccard ≥ 0.70 on distinct Main cards. |
| Main Deck slots | 8,745 | 1,781 distinct identities. 1,040 appear in exactly one deck. |
| Validated tournament decks | 0 | [Eight candidate events](events.csv) have 288 nominal slots. None have been imported. |
| TCG history | 10 candidate snapshots | 2,230 restrictions in local staging. [Three differences](history_differences.csv) with the shared snapshot. |

**Lineage.** Read-only Neon extract. Earlier counts of 324, 261 and 255 come from the team’s historical work plan. Only the 245 imported records and downstream counts were independently checked. Eleven ingestion issues are a separate log with four unknown-card reports, six invalid quantities and one placeholder report. These are not eleven additional rejected decks.

**Reproduction.** The local handoff contains decks_export.csv, cards_export.csv, banlists.csv, checks.csv, rejections.csv, group_check.csv, audit.sqlite, hf_verified and SHA256.txt. Use the grouped split on the community sample without a banlist. All five seeds produced disjoint groups across 145 training, 31 validation and 30 test decks. Parameter defaults were used. See [results](community_results.md).

**Limitations.** Event dates, placements and source archetype labels are absent for every deck. Card archetype is missing in 43.74% of entries. Use inferred labels only for descriptive analysis. Treat historical snapshots as provisional until source and regional checks are complete. Keep row-level files private pending review of source terms. The HF dataset lists CC BY-SA 3.0. Credit feregrino and document transformations. Repository licences and project approvals do not independently establish upstream rights. [Source register](references.md).
