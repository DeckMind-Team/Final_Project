# DeckMind AI interim report

## 2. Existing deck-building tools

A player with 37 Main Deck cards needs at least three more to reach the minimum. The answer depends on the strategy already present, the cards allowed on the chosen date and the player’s willingness to change the list. Five tools illustrate different parts of this decision.

**Table 1. How existing tools help a player complete a deck**

| Tool | Decision supported by the documented features |
| --- | --- |
| YGOPRODeck | Compare successful lists and look up card details through the catalogue (YGOPRODeck, n.d.-a, n.d.-b). |
| NEURON | Scan physical cards, edit a list and check card details before choosing additions (Konami, n.d.-b). |
| YGOlytics | Explore opening-hand odds and popular cards when comparing possible additions (YGOlytics, n.d.). |
| YGO.info | Search for related cards and request suggestions in the deck builder (YGO.info, n.d.). |
| EDHREC | Enter a Magic Commander list and receive suggestions based on similar decks (Sherwood, 2024). |

EDHREC shows that a full list can inform recommendations. YGO.info also advertises suggestions for a deck. Their public descriptions leave open how well a system can complete a partial Yu-Gi-Oh! list under a specified historical ruleset. DeckMind focuses on that question and makes the reasons for accepting or rejecting a candidate visible to the player.

## 3. Player workflow and product measures

### Completing a partial list

In the proposed workflow, the player imports a 37-card Main Deck with optional Extra and Side sections. The system resolves card names and asks the player to correct unknown entries. A short Main Deck can still be a valid starting point. Two Main copies and two Side copies of a card with a three-copy cap require correction before proceeding.

The player requests ten suggestions. For each candidate, the interface should show why it fits the existing cards and whether another copy is permitted. The player can accept, reject or defer a suggestion. After each addition, the system rechecks the list. At 40 Main cards, the player may finish if every check passes. If the applicable rules are unavailable, the result remains unverified.

---

### Measuring the player experience

We propose paired tasks using equivalent partial lists, with and without ranked assistance. Players alternate which condition they try first. Both tasks use the same format, rules date, time limit and instructions. The main question is whether assistance reduces time to a legal deck while maintaining the proportion of tasks completed legally.

**Table 2. Proposed product measures for a player study**

| Measure | Calculation and reporting rule |
| --- | --- |
| Acceptance | Divide accepted items by accepted plus rejected items. Count each user and item once in recommendation_feedback. Report deferred and unanswered items separately, plus the share of displayed items receiving a decision. |
| Legal completion | Divide verified legal lists by all submitted lists. Also divide legal completions by tasks started. Report unverified submissions separately and keep them in the denominator. |
| Time to completion | Time each task from the first valid import to the first verified legal completion. Report the median and interquartile range, paired differences for finishers and counts of timeouts and withdrawals. |
| Satisfaction | Ask “How satisfied were you with completing this deck?” after each task. Use a scale from 1 (very dissatisfied) to 5 (very satisfied). Report the distribution, median and response rate. |

These are proposed measures. The prototype returns recommendations without saving sessions or decisions. A study must record displayed items, verdicts, timed tasks and survey responses. Count one verdict per user and item. Summarize repeated tasks per player. No player outcomes have been collected (DeckMind, 2026).

## 4. Data and exploratory analysis

### 4.1 Two samples with different purposes

The interim experiment on 22 December used 206 undated community lists. We compare their card coverage with 100 reserved test lists from four North American Yu-Gi-Oh! Championship Series (YCS) events in 2026. This comparison cannot measure model performance or change over time.

### Keeping the competitive sample separate

All 100 selected lists also occur in the broader pool of 90,807 additional decks. An earlier 1,500-list sample contained two exact matches. Removing direct and indirect similarities excluded 57 lists from a separate exploratory copy. The original 206 community lists share no connected group with the 100 YCS lists at a Jaccard threshold of 0.70 on distinct Main card IDs. Keep the competitive rows out of model selection and disclose earlier overlap when interpreting exploratory work (DeckMind, 2026).

---

### 4.2 Sources, collection and exclusions

We used a fixed revision of the Yu-Gi-Oh! Decks data set (feregrino, n.d.) and the project’s 14,683-card catalogue (YGOPRODeck, n.d.-b). The import mapped alternate artwork identifiers to canonical card IDs, checked section membership and summed copies across sections. Of 245 community lists, 29 exceeded the Extra Deck limit and 10 exceeded copy limits. These groups did not overlap. The remaining 206 passed structural checks. All lack event dates, so we cannot establish historical eligibility.

We collected 364 distinct 2025 tournament lists from 16 events. Published evidence matched 68 compositions, including 53 supported finishes. Separately, code extracted the 2026 test sample from 74 files and matched all sections to published Top 32 lists (Konami, 2026c, 2026d, 2026e, 2026f). Neither cohort entered the reported training run.

**Table 3. Competitive selection and applicable TCG rule dates in 2026**

| Event | Start | Rules from | Screened | Eligible | Selected |
| --- | --- | --- | --- | --- | --- |
| Columbus | 23 May | 18 May | 32 | 25 | 25 |
| Montreal | 15 Aug | 18 May | 31 | 28 | 25 |
| Houston | 17 Oct | 28 Sep | 32 | 29 | 25 |
| Orlando | 7 Nov | 19 Oct | 32 | 27 | 25 |
| Total | | | 127 | 109 | 100 |

Of 127 structurally valid lists, ten lacked a composition match and seven failed release checks, with one overlap. Removing both copies of a disputed list left 109. We selected 25 per event and reserved nine. All 100 compositions matched. On 26 December, 58 reported finishes had support, three conflicted with our placement bands and 39 remained unresolved. We kept the sample fixed (DeckMind, 2026).

### 4.3 Storage and historical eligibility

Private Neon records link the 100 test lists to four events and 4,281 section rows representing 7,225 copies. Houston on 17 October uses the 28 September rules. A composite key binds each deck to its event, date and rule version. The private sources retain the audit trail (DeckMind, 2026).

On 25 December we copied 364 candidates and 100 tests to separate tables in Neon’s public schema while source reviews were pending. The core export reads neither. Role labels alone cannot enforce access restrictions. Another 717 research lists remain private (Appendix D).

---

### 4.4 Rule checks and data quality

We reconstructed ten rule intervals with 2,230 restrictions using archives and dated notices from DawnbrandBots (n.d.), Konami (2026a, 2026b) and Yugipedia contributors (2026). Each event uses the latest effective interval on or before play. Checks cover 40–60 Main cards, up to 15 each in Extra and Side, correct sections, combined copy limits and catalogue release dates. All 100 selected lists passed these checks. Regional exceptions remain a limitation.

On 25 December the team added three missing Maliss restrictions to the shared 19 November snapshot. Dormouse and White Rabbit allow one copy each. White Binder is forbidden. A read-only comparison confirmed that all 256 card IDs, statuses and copy limits match the 11 November reconstruction. The correction did not change the selected sample. Historical checks still require event-specific rules (DeckMind, 2026).

### 4.5 Similar sizes conceal differences in card choice

![Figure 1. Main Deck size and card prevalence in 206 community and 100 YCS lists. The right panel uses logarithmic axes. Source: DeckMind (2026).](../phase_3/distribution.png)

Both samples have a median of 40 Main cards. Their means are 42.45 and 42.25. Main sizes outside the 1.5 interquartile range fences occurred in 26 community and 15 YCS lists. All stayed within permitted sizes, so we retained them. The Spearman correlation between size and the number of distinct Main cards was 0.416 in the community pool and 0.665 in YCS. All YCS lists used 15 Extra and 15 Side cards, so correlations with those counts are undefined.

The 206 community lists contain 1,781 distinct Main cards. Of those, 1,040 appear in only one list. The YCS sample contains 289 distinct Main cards, including 93 that appear once. Only 34 identities occur in both samples. A method restricted to community Main cards would have no candidates for 255 of the 289 distinct YCS identities. This count measures vocabulary coverage.

In 500 equal-size community samples, the median was 1,141 distinct Main cards per 100 decks, compared with 289 in YCS (Appendix A). The pair counts in Appendices B and C also show how often the most prevalent cards occur together.

---

### 4.6 Concentration and change across events

![Figure 2. Main card prevalence and leading inferred labels. Bars count decks, with one vote per card identity in a list. Source: DeckMind (2026).](../phase_3/comparison.png)

We defined a staple as a card in at least 30% of lists within a sample. Two community staples occupied 2.55% of 8,745 Main slots. Eight YCS staples occupied 24.31% of 4,225 slots. Ash Blossom & Joyous Spring appeared in 5.34% of community decks and 87% of YCS decks. The two groups therefore differ in both card availability and reliance on recurring cards.

![Figure 3. Selected lists per month and card prevalence by event. Each event contributes 25 decks. Empty months have no sampled event. Source: DeckMind (2026).](../phase_3/events.png)

Droll & Lock Bird appeared in 32%, 56%, 88% and 100% of the selected lists in chronological order. Mulcharmy Fuwalos peaked in Houston at 96% and fell to 72% in Orlando. A single list moves an event share by four percentage points. The four events differ in rule dates and participating strategies. These observations describe the sampled competitions. Missing community dates prevent a reliable estimate of change from 2017 to 2026.

Each tagged Main card identity casts one vote for its catalogue archetype. Kewl Tune led in the first two events and Elfnote in the last two. Missing tags affected 44.77% of community and 28.90% of YCS Main entries. Ties left 23 community and two YCS lists unclassified.

---

## 7. Fairness, privacy and third-party material

### Popularity and representation

The 100 YCS lists form 38 connected groups at the 0.70 similarity threshold. The largest contains 18 lists. Giving groups equal weight lowers Effect Veiler prevalence from 42% to 18.11%. A few repeated strategies can therefore shape what appears popular. Report both views alongside results by event, with sample sizes for rare strategies.

In the community run, none of five models recovered any of the 230 hidden occurrences absent from training (Appendix D). Unusual strategies may receive less useful suggestions. Players should be able to decline them. Without price or ownership data, we cannot assess affordability.

### Personal data and consent

The research exports omit player names, user IDs, deck titles, descriptions and images. They retain opaque deck keys, card identifiers and source positions for auditing. A distinctive published list could still identify its player through comparison with public records. Access to individual lists must therefore remain restricted.

The application schema includes email, display name, password hash, role, account status and activity timestamps. Feedback can contain free text. Exclude those fields from analytical exports. The schema specifies Argon2id for password storage, consistent with OWASP Foundation (n.d.) guidance. A schema comment alone cannot verify how a deployed service handles credentials.

Before a player study, document its purpose, applicable lawful basis, retention deadline and deletion process. Use coded task identifiers and keep any participant key separately. Where consent applies, explain withdrawal before collection. Provide a contact for access and deletion requests, check university review requirements and limit access to authorized researchers. These safeguards draw on GDPR Articles 5–7, 17, 25 and 32 (European Parliament & Council of the European Union, 2016). Their implementation remains to be verified.

### Data rights and attribution

The dataset carries a CC BY-SA 3.0 label (feregrino, n.d.). Covered adaptations require attribution and share-alike (Creative Commons, n.d.). Third-party material needs separate review (Konami, n.d.-a). The 20 December cutoff did not grant permission. Report aggregates only.

OpenAI Codex assisted with source searches, correspondence, data extraction, validation, code, figures, drafting and consistency checks. Counts come from project exports. No synthetic tournament results are reported.

---

## References

Creative Commons. (n.d.). [Attribution-ShareAlike 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/).

DawnbrandBots. (n.d.). [Yu-Gi-Oh! Forbidden & Limited Lists](https://github.com/DawnbrandBots/yaml-yugi-limit-regulation) [Data repository]. GitHub.

DeckMind. (2026, December 15). Data quality audit and EDA v2 [Unpublished project data]. Phase 3 notebook, source register, restriction audit and database schema.

European Parliament & Council of the European Union. (2016). [Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/). Official Journal of the European Union, L 119, 1–88.

feregrino. (n.d.). [Yu-Gi-Oh! Decks](https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b) [Data set]. Hugging Face. Revision fec4b99.

Konami. (n.d.-a). [Website terms](https://www.yugioh-card.com/eu/website-terms/). Yu-Gi-Oh! Trading Card Game.

Konami. (n.d.-b). [Yu-Gi-Oh! NEURON](https://www.konami.com/games/eu/en/products/yugioh_neuron/).

Konami. (2026a, October 19). [Forbidden & Limited Lists](https://www.yugioh-card.com/en/limited/list_2026-10-19/).

Konami. (2026b, September 21). [Forbidden & Limited Lists](https://www.yugioh-card.com/en/limited/list_2026-09-21/).

Konami. (2026c). [YCS Columbus event calendar](https://www.yugioh-card.com/en/events-item/2026-ycs-columbus/) and [Top 32 deck lists](https://yugiohblog.konami.com/2026/ycs/advanced-format-main-event-top-32-deck-lists/).

Konami. (2026d). [YCS Houston event calendar](https://www.yugioh-card.com/en/events-item/2026-ycs-houston/) and [Top 32 deck lists](https://yugiohblog.konami.com/2026/ycs/ycs-houston-advanced-main-event-top-32-deck-lists/).

Konami. (2026e). [YCS Montreal event calendar](https://www.yugioh-card.com/en/events-item/2026-ycs-montreal/) and [Top 32 deck lists](https://yugiohblog.konami.com/2026/ycs/2026-08-quebec/ycs-montreal-top-32-deck-lists/).

Konami. (2026f). [YCS Orlando event calendar](https://www.yugioh-card.com/en/events-item/2026-ycs-orlando/) and [Top 32 deck lists](https://yugiohblog.konami.com/2026/ycs/ycs-orlando-advanced-main-event-top-32-deck-lists/).

OWASP Foundation. (n.d.). [Password storage cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). OWASP Cheat Sheet Series.

Sherwood, J. (2024, April 17). [Digital deckbuilding: The how-to guide to building a Commander deck using EDHREC, Archidekt and Commander Spellbook](https://edhrec.com/articles/digital-deckbuilding-the-how-to-guide-to-building-a-commander-deck-using-edhrec-archidekt-and-commander-spellbook). EDHREC.

YGO.info. (n.d.). [Yu-Gi-Oh! wiki, card database & AI deck builder](https://ygo.info/).

YGOlytics. (n.d.). [Yu-Gi-Oh! odds, decks and card data](https://ygolytics.com/app).

YGOPRODeck. (n.d.-a). [Tournaments](https://ygoprodeck.com/tournaments/).

YGOPRODeck. (n.d.-b). [Yu-Gi-Oh! API guide](https://ygoprodeck.com/api-guide/).

Yugipedia contributors. (2026). [May 2026 lists (TCG)](https://yugipedia.com/wiki/May_2026_Lists_%28TCG%29).

---

## Appendix A. Sensitivity to sample size and repeated strategies

![Figure 4. Inferred strategy labels by event and 500 community samples of 100 decks each. The vertical line marks the YCS count. Source: DeckMind (2026).](../phase_3/sensitivity.png)

We sampled 100 community decks without replacement in each of 500 draws. The median draw contained 1,141 distinct Main cards, compared with 289 in the competitive sample. The 5th and 95th percentiles were about 1,075 and 1,207. Equalizing sample size leaves a substantial difference. These overlapping draws describe sensitivity to sample size.

To infer a strategy, each distinct tagged Main card casts one vote for its catalogue archetype. Kewl Tune led in Columbus and Montreal, with seven and nine lists. Elfnote led in Houston and Orlando, with nine and ten. Missing tags affected 44.77% of community and 28.90% of YCS Main entries. Ties left 23 community and two competitive decks unclassified. Generic support cards and mixed strategies can obscure a player’s intent.

The four events represent 25 selected Top 32 lists apiece. Equal quotas give each event the same influence, regardless of attendance. Players outside the top cut and regions outside North America are absent. Differences between events may therefore reflect selection, local participation or rule changes as well as changes in strategy.

The deck-level estimate counts each list once. The group estimate first averages card presence within each connected group, then averages the 38 group means. The 23.89 percentage point difference for Effect Veiler illustrates how repeated strategies can influence aggregate prevalence.

---

## Appendix B. Community card pairs

![Figure 5. Co-occurrence among the 30 most prevalent community Main cards. Each cell gives the percentage of 206 lists containing both cards. Source: DeckMind (2026).](../phase_3/pairs_Community.png)

Raigeki appears in 86 community lists. Of those, 41 also contain Twin Twisters. The off-diagonal value uses all 206 decks as the denominator, so this pair appears in 19.9% of the sample. Diagonal cells show individual prevalence. A high shared count can reflect two popular choices even when neither card depends on the other.

---

## Appendix C. Competitive card pairs

![Figure 6. Co-occurrence among the 30 most prevalent YCS Main cards. Each cell gives the percentage of 100 lists containing both cards. Source: DeckMind (2026).](../phase_3/pairs_YCS.png)

Ash Blossom & Joyous Spring and Mulcharmy Fuwalos appear together in 61 of the 100 competitive lists. The two heatmaps rank cards independently. Compare named cards across panels because the row and column positions differ. Frequent co-occurrence alone cannot identify the contribution of a card to tournament placement.

## Appendix D. Recovery and card coverage

### What did the models recover?

The 22 December community run tested 112 distinct decks across five seeds. Recall weights decks equally. MeanPop measures how often recommended cards occur in training decks. Coverage measures the share of the training catalogue reached. All three metrics use the top 20 recommendations.

| Model | Recall | MeanPop | Coverage |
|---|---|---|---|
| Co-occurrence | 35.78% | 4.44% | 30.27% |
| Hybrid | 34.07% | 11.61% | 15.50% |
| Archetype | 33.81% | 10.55% | 17.16% |
| Item2Vec | 22.93% | 2.68% | 22.99% |
| Popularity | 14.36% | 16.10% | 1.99% |

Co-occurrence recovered 14 of 19 hidden staples (present in at least 30% of training decks), 226 of 433 other seen cards and none of 230 unseen cards. Pooling masks gives 240/682 (35.2%). One staple hit changes the staple rate by 5.3 points. One missing Item2Vec popularity value was excluded within its seed.

Eight exploratory clusters had at least five distinct tested decks. Their average recovery rate was 30.6% versus 32.9% when pooling their masks. Decks recur across seeds and cluster labels are provisional. These gaps do not establish a causal effect.

### How much does the card pool change?

| Sample | Decks | Main IDs | All IDs | Slot share |
|---|---|---|---|---|
| 2025 candidates | 364 | 453 | 846 | 30.9% |
| 2026 tests | 100 | 289 | 563 | 24.3% |
| 2026 research | 717 | 1,303 | 2,161 | 19.1% |

Slot share counts Main copies of cards found in at least 30% of that sample. Of 289 test Main IDs, 185 were absent from the 2025 Main pool. Across all sections, the two pools contain 1,191 distinct IDs. Research adds 1,152 for a total of 2,343. Selection and event mix differ across samples.

Source. DeckMind grouped results, cluster assignments and tournament exports reviewed on 25 December 2026. Only aggregate counts are shown.
