# 2026 TCG tournament candidates | 23 December 2026

**Decision for David.** A new pool of 300 distinct compositions is feasible if regional qualifiers are included. The strict screen leaves 717 candidates in 333 similarity groups. Only 102 candidates remain outside regionals, covering 65 groups. Official evidence for 300 compositions and finishes is still missing. The initial screen ran in memory. The [subsequent audit](CARD_AUDIT_2026.md) covers the separately approved private Neon copy.

## Scope and reproducibility

Run `python -B docs/david/phase_5/research_2026.py` from the repository root with Python 3.10+, Node with fetch, the existing private exports and internet access. [The script](research_2026.py) reads public inputs in memory and reports aggregates. It verifies the seven CSV hashes against the [project manifest](../extension/evidence/manifest.csv). The [HF revision](https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b) is pinned. The Konami page is live and can change.

This is a bounded search of shards 68–74. Earlier project extraction found 2026 YCS rows in shards 69–74. The old search required a YCS prefix and stopped on 29 November. The new search accepts dated 2026 TCG tournament records with a placement label. Of 3,683 initial matches, 3,461 fit the selected event names. The selection includes individual YCS, December Remote Duel, five continental WCQs, national championships and WCQ Regionals. Team events and explicitly labelled Genesys events are outside scope. Format labels and event dates need independent checks. This is not a census of 2026.

| Filter | Remaining |
| --- | ---: |
| Selected event names | 3,461 |
| Remove all 127 rows from Columbus, Montreal, Houston and Orlando, including reserves | 3,334 |
| Normalize card IDs and check sections, placeholders, sizes and copy counts | 3,325 |
| Apply project TCG release dates and provisional restrictions active on the reported day | 2,962 |
| Remove all repeated compositions among passing candidates and exact matches to the 473 protected tournament lists | 2,867 |
| Exclude direct similarity to protected lists and community decks | 1,218 |
| Also exclude indirect connections through other candidates | 717 |

The protected reference contains 364 lists from 2025, the frozen 100 from 2026, nine reserves and 206 community decks. Exact identity uses sorted Main, Extra and Side IDs with multiplicities. Similarity uses unique Main IDs at Jaccard ≥ 0.70. The connected-component exclusion is a conservative research choice. Repeated strategies can connect many decks, so these survivors cannot estimate general tournament prevalence. The [historical rules](../phase_3/RULES.md) are provisional. Missing cards in a restriction snapshot may affect screening.

## Results

| Event type | New rows | Rule checks passed | Unique after exclusions | Survived group screen |
| --- | ---: | ---: | ---: | ---: |
| Individual YCS including Remote Duel | 313 | 277 | 254 | 55 |
| Continental WCQ | 153 | 142 | 132 | 20 |
| National championships | 390 | 364 | 354 | 27 |
| Regional qualifiers | 2,478 | 2,179 | 2,127 | 615 |

The survivors span 396 reported event-name/date pairs between 3 January and 12 December. Quarterly counts are 144, 132, 208 and 233. The source reports 80 winners, 87 runners-up and 550 placement bands. A Top 8 label alone cannot support an exact rank.

| Reported event | Date | Source rows | Passed rules | Survived group screen |
| --- | --- | ---: | ---: | ---: |
| [300th YCS Dortmund](https://www.yugioh-card.com/eu/event/300th-yu-gi-oh-championship-series-dortmund-2026/) | 14 Feb | 48 | 41 | 4 |
| Israel National Championship | 27 Jun | 8 | 8 | 1 |
| [European WCQ](https://www.yugioh-card.com/eu/event/2026-european-world-championship-qualifier/) | 11 Jul | 50 | 45 | 4 |
| [North America WCQ](https://yugiohblog.konami.com/2026/ycs/2026-north-america-wcq-event-table-of-contents/) | 11 Jul | 43 | 41 | 5 |
| Oceanic WCQ | 11 Jul | 34 | 32 | 9 |
| YCS Santiago | 28 Nov | 18 | 15 | 9 |
| [YCS Bologna](https://www.yugioh-card.com/eu/event/yu-gi-oh-championship-series-bologna-2026/) | 5 Dec | 53 | 48 | 16 |
| [North and Latin America Remote Duel YCS](https://www.yugioh-card.com/en/events-item/2026-nala-rdycs/) | 5 Dec | 32 | 27 | 11 |

Event links provide context. Counts come from the HF screen. Only the [December Advanced Top 32 publication](https://yugiohblog.konami.com/2026/ycs/north-latin-america-rdycs-2026-advanced-main-event-top-32-deck-lists/) was compared at composition level in this pass. Normalized card names and quantities matched across all three sections for 16 of 27 rule-screened candidates. Ten of the 11 survivors matched, representing three similarity groups. This comparison does not verify individual finishes. Spelling, alias and parsing differences may explain unmatched lists.

## Recommendation

Maximum bipartite matching between group IDs and event slots supports 276 groups with one slot per event, 325 with two, and 330 with three. For a diversity sample of 300, allow two per event and one per group. Keep regional results separate when reporting performance. At least 235 of those 300 would have to come from regionals because only 65 groups have a nonregional option. Recheck feasibility after official checks. A sample restricted to officially verified compositions and placements has no demonstrated path to 300 yet.

Before any shared import, confirm event dates, format, historical exceptions, rank evidence and permissions separately. Keep the [source restrictions](../phases_1_2/sources.csv) and the prior test set intact.
