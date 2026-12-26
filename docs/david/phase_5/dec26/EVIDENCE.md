# Tournament evidence review, 26 December 2026

## Frozen 2026 test sample

[Composition sources](../../phases_1_2/events.csv) and [reproduction script](official.py). Comparisons ran locally. No names, deck rows, new labels or flags were written to a database or distributed. The original results_verified flags remain as imported.

| Event | Exact composition | Claim supported by final rank | Supported by elimination band only | Band conflict | Unknown |
|---|---:|---:|---:|---:|---:|
| [Columbus](https://yugiohblog.konami.com/2026/ycs/ycs-columbus-final-standings-advanced-format/) | 25 | 22 | 0 | 3 | 0 |
| [Montréal](https://yugiohblog.konami.com/2026/ycs/2026-08-quebec/ycs-montreal-event-table-of-contents/) | 25 | 2 | 4 | 0 | 19 |
| [Houston](https://yugiohblog.konami.com/2026/ycs/ycs-houston-event-table-of-contents-2/) | 25 | 2 | 3 | 0 | 20 |
| [Orlando](https://yugiohblog.konami.com/2026/ycs/ycs-orlando-final-standings-advanced/) | 25 | 25 | 0 | 0 | 0 |
| Total | 100 | 51 | 7 | 3 | 39 |

A composition must match a unique published list with the same quantities in each of Main, Extra and Side after card-name normalization. This supports a composition, not the identity of an HF uploader. A source rank supporting a reported band does not mean the original claim gave an exact finishing position.

- Columbus and Orlando each yielded a one-to-one match of all 32 published headings to the Advanced final standings. For Orlando we reversed surname-first formatting and removed trailing jurisdiction codes. Of the 50 selected lists with a known rank, 47 agreed with the project convention. Under that convention Top 16 means places 9–16 and Top 32 means 17–32. Of the three Columbus exceptions, one would fit an inclusive Top N definition and two fell outside even that range. Flag these for manual review. Do not alter selection or use the ranks for weighting.
- For Montréal and Houston, compare Top 8, semifinal and final rosters in sequence. We found all eight names in each event’s list publication. A player leaving between rounds supports only a band. The [Montréal winner](https://yugiohblog.konami.com/2026/ycs/and-the-advanced-format-winner-is/) and [finals recap](https://yugiohblog.konami.com/2026/ycs/advanced-format-finals-feature-match-julien-kehon-vs-francisco-osorio/) use shortened names. We required a unique match among the 32 lists plus the finalists in the pairings. The [Houston winner](https://yugiohblog.konami.com/2026/ycs/and-the-advanced-winner-is/) was compared to the [final pairing](https://yugiohblog.konami.com/2026/ycs/ycs-houston-final-pairing-with-deck-types-advanced/). No exit round was inferred from Swiss results or list order.
- The two unresolved groups need published final standings or complete Top 16 and Top 32 elimination records. An event calendar does not provide this evidence.

## 2025 candidates

The [original audit](../../ycs_2025/EVIDENCE.md) found 68 composition matches and 53 supported outcomes. The [Pittsburgh publication](https://yugiohblog.konami.com/2025/ycs/ycs-pittsburgh-top-32-deck-lists/) again matched 19 of 19 selected compositions. The [index](https://yugiohblog.konami.com/2025/ycs/2025-11-ycs-pittsburgh-pa/ycs-pittsburgh-event-table-of-contents/) yielded no complete final standings or Top 16 pairing table to extend the four previously supported outcomes. The new parser checks compositions there only.

Searches for Birmingham, Lille, Bologna and Latin American events did not establish additional paired evidence. A member-created NEURON list, a [Mexico City pairing](https://yugiohblog.konami.com/2025/ycs/ycs-mexico-city-mexico-top-16-pairings/) or [Lima event information](https://yugiohblog.konami.com/2025/event-information/ycs-lima-peru-2025-main-event-information/) alone cannot verify a submitted deck. The 311 open cases consist of 15 needing a finish, nine close or incomplete matches, 73 without a close match and 214 without a located publication. Prioritize the 15 and nine first. No new joint verification is claimed.

## 2026 private research

[Recheck](research.py) of the [three official sources](../CARD_AUDIT_2026.md) reproduced four matches among five Richmond candidates, two of five North America WCQ candidates and ten of eleven Remote Duel candidates. All six Richmond/WCQ matches had compatible ranks. The prior single Remote Duel finalist verification is retained separately. The [Remote Duel index](https://yugiohblog.konami.com/2026/ycs/2026-north-latin-america-rdycs-event-table-of-contents/) provided no complete final table for the other nine matches. Five candidates lack a full match.

The 696 unchecked lists span 393 event/date pairs, including 615 Regional lists. Targeted searches covered [Bologna](https://www.yugioh-card.com/eu/event/yu-gi-oh-championship-series-bologna-2026/), [Dortmund](https://www.yugioh-card.com/eu/event/300th-yu-gi-oh-championship-series-dortmund-2026/), Paris, [Santiago](https://yugiohblog.konami.com/2026/event-information/ycs-santiago-chile-2026-main-event-information/), Guayaquil, the Oceanic WCQ and Charlottetown. No new official publication sufficient to join composition and finish was identified. This was a targeted search, not a search of every regional organizer. Prioritize Bologna (16), Santiago (9) and Oceanic WCQ (9) if lists become available.
