# DeckMind | 2026 card coverage and evidence | 23 December 2026

## Decision

Keep the frozen 464 competitive decks and the 206 community decks unchanged. The existing competitive decks contain 1,191 distinct IDs across Main, Extra and Side. Use the separate local card index to research 1,257 additional IDs. All are already present in the project's reference catalogue. This measures additional tournament coverage, not new catalogue entries.

| Candidate scope | Decks | Copies | Distinct IDs | Additional vs 464 | Additional vs 464 and community |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Strict screen](RESEARCH_2026.md) | 717 | 52,794 | 2,161 | 1,152 | 962 |
| Wider pool including the strict screen | 2,867 | 206,333 | 2,333 | 1,257 | 1,037 |

The 105 additional IDs found only through the wider search are isolated from the strict sample. Their source decks failed the similarity isolation step. Only those additional card facts were saved from the excluded pool. The combined potential coverage is 2,448 IDs. The project checks use provisional historical limits and release dates.

On 23 December, David approved a private Neon copy for internal review. All rows and five source files were verified against the local exports after reconnecting. The 717 candidates and the separate 105-card index remain outside shared tables and training. See the [storage record](../phase_3/STATUS.md). External distribution remains unapproved.

### Where the 1,152 IDs occur

| Section | Distinct IDs | Absent everywhere in the original 464 |
| --- | ---: | ---: |
| Main | 1,303 | 720 |
| Extra | 734 | 346 |
| Side | 504 | 209 |

IDs can appear in more than one section. Counts are unions across the three sections. References exclude the nine reserves. Alternative artwork follows the normalization in the project loader.

## Official evidence

Compared all three sections with quantities against 96 published lists. Each event had 32 complete lists. A match requires the same event, reported date and normalized multiset in each section. Ambiguous catalogue names are excluded. A number next to a list is never used as a finishing position. The published roster links results to lists in memory only. A repeated composition without a unique result cannot establish an individual finish.

| Source | Strict candidates compared | Composition | Supported finish | Wider compositions | Wider supported finishes |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Richmond lists](https://yugiohblog.konami.com/2026/ycs/2026-02-300th-na/300th-ycs-in-virginia-top-32-deck-lists-advanced-format/) and [final standings](https://yugiohblog.konami.com/2026/ycs/300th-ycs-in-richmond-final-standings-advanced-format/) | 5 | 4 | 4 | 21 | 21 |
| [North America WCQ lists](https://yugiohblog.konami.com/2026/championships/north-america-wcq-top-32-deck-lists/) and [final standings](https://yugiohblog.konami.com/2026/championships/nawcq-final-standings/) | 5 | 2 | 2 | 28 | 28 |
| [December Remote Duel lists](https://yugiohblog.konami.com/2026/ycs/north-latin-america-rdycs-2026-advanced-main-event-top-32-deck-lists/) and [finals via event index](https://yugiohblog.konami.com/2026/ycs/2026-north-latin-america-rdycs-event-table-of-contents/) | 11 | 10 | 1 | 16 | 1 |
| Total | 21 | 16 | 7 | 65 | 50 |

For Richmond and North America WCQ the exact official rank must support the reported finish or elimination band. For Remote Duel only the finalists are assigned ranks, using the finals story and a unique first/last name match. Nine strict matches show Top 32 inclusion without independent confirmation of their exact finish or elimination band.

**Unresolved.** Five of the 21 strict records had no exact composition match. A Top 32 publication cannot cover every Top 64 claim. No equivalent list was checked for the other 696. These records have unresolved evidence, not a negative verdict. The 16 strict matches add 65 distinct IDs and the seven with supported finishes add 39. Across the wider pool, 65 composition matches add 79 IDs and the 50 with supported finishes add 53. These are nested counts.

## Review order and reproduction

The local priority list repeatedly selects the deck adding the most uncovered IDs, breaking ties by evidence. The first 50 cover 831 new IDs, 100 cover 1,023, and 210 cover all 1,152. This is a practical inspection order, not proof that 210 is minimal or a representative sample for evaluation.

Run `python -B docs/david/phase_5/card_audit_2026.py` from the repository root with the [research inputs](RESEARCH_2026.md) and both private exports. The default run prints aggregates. The first local export uses `--save-private --extra-cards` and refuses to replace existing data. In the ignored folder `data/exports/david_2026_research/`, audit.csv contains verdicts, deck_cards.csv contains section counts, cards.csv and extra_cards.csv contain ID coverage, and priority.csv contains the review order. Every strict composition was reconstructed from the export and checked against its original digest and provisional rules. Player identifiers are excluded. All counts refer to the pinned source and publication checks on the date above.
