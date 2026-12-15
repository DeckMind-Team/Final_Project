# DeckMind | Community and YCS deck composition

**15 December 2026 · Internal data appendix · David**

Across 206 community and 100 competitive decks, median Main size was 40 cards in both samples. The difference lies in the cards selected. Only 34 of the 2,036 distinct Main identities observed across both samples appeared in both. Of the 289 identities in YCS, 255 were absent from the community Main lists. Absence from this sample does not imply absence from the wider community.

![Prevalence of leading cards and inferred labels](comparison.png)

| Measure | Community | North American YCS |
| --- | ---: | ---: |
| Decks retained | 206 of 245 | 100 of 127 structural candidates |
| Main slots including copies | 8,745 | 4,225 |
| Mean Main size | 42.45 | 42.25 |
| Distinct Main identities | 1,781 | 289 |
| Identities present in just one deck | 1,040 | 93 |
| Cards present in at least 30% of lists | 2 | 8 |
| Share of Main slots filled by those cards | 2.55% | 24.31% |
| Untagged unique Main entries | 44.77% | 28.90% |
| Lists with one leading inferred label | 183 | 98 |

The 30% threshold is calculated separately within each sample. Card prevalence counts each deck once. Slot shares include all copies. Ash Blossom & Joyous Spring appeared in 5.34% of community lists and 87% of YCS lists. Raigeki appeared in 41.75% of community lists and in none of the YCS Main lists.

## Four events in 2026

Each event contributed 25 lists from published Top 32 compositions. A single list changes the event share by four percentage points. The most frequent inferred label shifted from Kewl Tune in Columbus and Montreal (7 and 9 lists) to Elfnote in Houston and Orlando (9 and 10). Elfnote appeared as the inferred leader in 0, 6, 9 and 10 lists respectively. Droll & Lock Bird appeared in 32%, 56%, 88% and 100% of Main lists. Mulcharmy Fuwalos peaked in Houston at 96% and fell to 72% in Orlando.

![Sample counts and event-level percentages](events.png)

These are descriptive changes within the selected events. The community sample has no reliable event dates. A claim about a 2017-to-2026 trend would confound time, region, competitive selection and rules. Unsampled months contain no observations. Neither the equal quotas nor inferred labels estimate market shares.

## Bias and sensitivity

![Inferred labels and same-size sampling](sensitivity.png)

- Across 500 draws of 100 distinct community lists per draw, the median number of Main identities was 1,141. The 5th and 95th percentiles were approximately 1,075 and 1,207. The competitive sample contained 289. Equalizing sample size leaves a substantial diversity gap. Draws overlap and cannot support independent significance tests.
- The 100 YCS decks form 38 connected groups at Jaccard ≥ 0.70 on distinct Main IDs. The largest contains 18 lists. Giving each group equal weight reduces Effect Veiler prevalence from 42% to 18.11%. Display both deck and group summaries when interpreting concentration. The unweighted figures describe the actual selected lists.
- Each distinct tagged Main card casts one vote for its catalogue label. Ties remain unresolved for 23 community and two YCS decks. The leading inferred label covers 10 of 206 community lists (Blue-Eyes) and 25 of 100 YCS lists (Elfnote). Missing tags and multi-engine decks can distort assignments. Report tie counts and avoid treating inferred labels as player declarations.
- Main sizes beyond the 1.5 IQR fences occur in 26 community and 15 YCS decks. All are within 40–60, so they remain included. Spearman correlation between Main size and distinct Main cards was 0.416 and 0.665 respectively. Extra and Side have no variance in the YCS sample. Their correlations are undefined.
- Both published Top 32 selection and repeated strategies can underrepresent uncommon decks. No inference about player budget, satisfaction, performance or win rate follows. Keep these aggregate test descriptions separate from tuning.

## Reading the appendix

The paired heatmaps show the percentage of lists containing both cards. Diagonals show individual prevalence. Each cohort uses its own 30 most prevalent cards. Compare named cards, since the axes differ. The original community sample and test roles remain separate. Selection and credits are in [the data card](../phases_1_2/DATA_CARD.md), with [event references](../phases_1_2/events.csv) and [source decisions](../phases_1_2/sources.csv).
