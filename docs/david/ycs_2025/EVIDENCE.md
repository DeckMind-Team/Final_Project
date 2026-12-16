# YCS 2025 | Official evidence review | 16 December 2026

All 364 private records were screened across 16 events. This supplements the original data card. Only 53 have both a unique composition match and support for the reported result. Of these, 47 have an exact official position and six have a confirmed Top 4 or Top 8 band only. The remaining 311 lack sufficient joint evidence.

| Exclusive outcome | Records |
| --- | ---: |
| Matched composition and supported result | 53 |
| Matched composition, consistent numbering only | 15 |
| Close difference in a complete publication | 7 |
| Close to an incomplete list | 2 |
| No sufficiently close list in the publication | 73 |
| No official list publication located for the event | 214 |

[Aggregate counts](official_summary.csv) · [Official sources](coverage.csv) · [Audit script](audit.py)

## Evidence standard

Six events yielded 112 published lists. 109 passed the section checks. Two Orlando Extra Deck totals fell short and one Anaheim list had a repeated section heading. Anaheim has no required Main total in the parser. Compare all copies in Main, Extra and Side separately, within the same event. Ignore order, punctuation, case and diacritics, normalize Ø to 0 and ∞ to infinity. Check that normalized names do not collapse different local card IDs. A close difference means at most six added or missing copies in total, counting a replacement twice. No inferred spelling or quantity repair qualifies.

Orlando, Houston and Providence supply explicit places. Anaheim supplies bands for the matches. Vancouver requires the same name at the corresponding final rank after removing embedded jurisdiction codes. Pittsburgh requires agreement of all named Top 8, Top 4 and finalist groups with the numbered lists and separate winner coverage. The remaining 15 Pittsburgh lists establish Top 32 participation but numbering alone cannot distinguish exits in the Top 16 from exits in the Top 32. Swiss standings cannot resolve this. See the [event index](https://yugiohblog.konami.com/2025/ycs/2025-11-ycs-pittsburgh-pa/ycs-pittsburgh-event-table-of-contents/).

Creator names are search clues only. The creator_only column counts indirect signals outside the jointly supported group. Names in an article, pairings or a missing name in a subsequent round cannot independently establish the deck or finish. Ignore incomplete pairing tables (including Orlando and Houston finals). Missing evidence does not imply a false record.

## Search boundaries

The source register covers 11 events with machine-readable evidence or winner articles. Additional official pages checked were [Birmingham](https://www.yugioh-card.com/eu/ycs-birmingham-2025-standings-pairings/), [Sydney](https://www.yugioh-card.com/eu/ycs-sydney-2025-coverage/), [Quito](https://www.yugioh-card.com/en/events-item/2025-ycs-ecuador/), [Lille](https://www.yugioh-card.com/eu/event/ycslille2025/) and [Bologna](https://www.yugioh-card.com/eu/event/ycsbologna2025/). Event announcements and embedded sheets labelled for other competitions were excluded. Revisit when official lists or final standings become available.

## Local verification

Run verify.py then audit.py with Python and Node from this folder against the original private export and network sources. The audit checks local hashes and source shard hashes. Live Konami pages may change. It refuses to replace an existing official_v2 folder under data/exports/david_ycs_2025. For a new run use a fresh private copy of the baseline. The authoritative private files are official_v2/official_audit.csv, joint_verified.csv (verdicts keyed by deck ID) and official_summary.csv. Earlier first-pass files outside official_v2 are superseded.

Individual rows remain private. No change to the baseline database, holdout, sharing permissions, training eligibility or Neon.
