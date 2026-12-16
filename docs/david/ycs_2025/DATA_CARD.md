# DeckMind | 2025 YCS data card | 16 December 2026

**Private local review.** The export contains 364 distinct tournament compositions from 16 YCS events on 15 main-event dates, 1 February through 29 November 2025. All pass the project’s structural, historical copy-limit and catalogue release checks. The original 100 test lists from 2026 remain separate. External permissions, regional exceptions and individual tournament results remain unconfirmed. Do not train, publish, share, or upload these rows under the earlier permission for the private Plan B schema.

| Step | Removed | Remaining |
| --- | ---: | ---: |
| Structurally screened 2025 records | | 514 |
| Missing or late catalogue release | 50 | 464 |
| All copies of repeated three-section compositions | 16 | 448 |
| Direct similarity to the 2026 holdout | 16 | 432 |
| Indirect connections to that holdout | 68 | 364 |

**Coverage.** 14,943 deck/section/card rows represent 15,056 Main, 5,460 Extra and 5,459 Side copies. One Side Deck has 14 cards. The newest 15% spans three events. The retained lists form 79 connected groups at Jaccard ≥ 0.70 on distinct Main IDs. The 364 lists are not independent strategies. Selection against a future holdout can bias composition. Prior community experiments drew from the same broad source. No chronological evaluation or model training was performed.

**Evidence.** The [official calendars](calendar.csv) corroborate event weekends and the dates use main play. [feregrino, Yu-Gi-Oh! Decks](https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b) provides TCG tournament labels, section passcodes, dates and placements. The source is labelled [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and credits YGOPRODeck. The 2025 compositions have not been individually matched to official publications. Keep results_verified false. No names, deck titles or descriptions are included. AI-assisted processing normalized artwork aliases, screened records and generated opaque IDs.

**Rules.** The four applicable TCG snapshots contain 825 restriction rows, effective 9 December 2024, 7 April, 15 September and 27 October 2025. The project reconstructed them from [YAML Yugi](https://github.com/DawnbrandBots/yaml-yugi-limit-regulation) with an October Protos correction. A legal flag means the recorded cards and quantities pass these checks. It cannot certify eligibility under additional regional or event rules.

**Reproduction.** Run build.py from this directory with Python 3.12, the project and the private 74-shard extracts, holdout and catalogue available. Use a fresh private output directory under data/exports/david_ycs_2025. Run verify.py to audit all three sections and hashes. The local SQLite file uses the two project views with Boolean OR translated to MAX. See counts.csv for exclusions by event. No shared writes are required.
