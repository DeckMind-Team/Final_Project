# §4 Data collection and analysis

## 4.1 What the current sample can answer

Can a model recover a missing Main Deck card from the rest of the list? The community sample supports this question because it records card identities, quantities and sections. A second question asks whether a model trained on earlier events can recommend legal cards at a later tournament. That question requires dated competitive lists, historical restrictions and evidence of card eligibility. The two experiments therefore have different admission criteria.

On 15 December 2026, the shared database held 14,683 catalogue cards and 245 community decks. The tournament table was empty. All 245 decks lacked event dates and historical restriction assignments. The team describes the sample as roughly 2017-era. This description is contextual and cannot date individual observations. No publication timestamp was substituted for a competition date.

## 4.2 Sources and permitted uses

The team imported card metadata from YGOPRODeck and community lists from the Hugging Face dataset maintained by feregrino. The latter displays a CC BY-SA 3.0 licence. A derived distribution would require review of attribution, changes, share-alike obligations and the upstream rights of contributors. The project source register marks these two sources approved internally. It separately lists the tournament archive, official competition lists, official restrictions and YGOResources as pending review. These distinctions matter because an endpoint for card metadata does not provide a tournament export or permission to publish a trained model (feregrino, n.d.; YGOPRODeck, n.d.; Creative Commons, n.d.).

The [initial inventory](../../../david/events.csv) covered eight Advanced TCG events and up to 288 published slots before exclusions. A separate search of the Hugging Face archive yielded [364 distinct dated decks](../../../david/ycs_2025/DATA_CARD.md) from 16 events in 2025. The collection met the numerical target of 300. The [official coverage audit](../../../david/ycs_2025/EVIDENCE.md) matched 68 compositions and corroborated the reported finish for 53 of those. We retained the SQLite original and verified a private Neon copy on 23 December.

The [archive review](../../../david/references.md) identified three additional European Top 64 events in Lille, Bologna and Paris. Including them raises the planning ceiling to 480 positions. We would need complete, permitted and valid lists for at least 62.5% of those positions to reach the minimum.

The team requested clarification from Konami and YGOPRODeck on 15 December. After the three-day contingency threshold, we adopted Plan B on 19 December. The 22 December experiment used 206 undated community decks. Neither tournament cohort contributed to model fitting or evaluation.

On 25 December we copied the 364 candidates and [100 test decks](../../../david/phases_1_2/DATA_CARD.md) into separate tables in Neon’s public schema while both source reviews were still pending. The standard export reads neither copy. The 2026 test set remains reserved for evaluation and excluded from tuning. Source permissions and separate access by role remain unresolved. The [data cards](../../../david/phase_5/dec25/README.md) distinguish these copies from the 717 additional research candidates and document the limits of the evidence.

The [26 December follow-up](../../../david/phase_5/dec26/EVIDENCE.md) matched all 100 test compositions. Published ranks supported 51 reported finishes and elimination rounds supported seven more within a band. Three Columbus claims disagreed with the project’s band convention and 39 finishes remain unresolved. The sample and stored flags are unchanged. The [access audit](../../../david/phase_5/dec26/README.md) found that the project login can read both tables, so future experiments require separate access controls as well as source clearance.

## 4.3 Data model and reproducibility

The [relational design](../../../david/database.md) separates card identity, deck membership, event context and dated restrictions. A membership record combines deck, card and section with a quantity. A card appearing in two sections contributes two rows. Copy checks sum quantities across all three sections. Recommendations operate on distinct known Main Deck identities, while rule checking and frequency by slot retain quantities.

The loader resolves alternate artwork IDs and card names, records unknown cards and stores the provenance of imports. Exact duplicates can be detected through normalized content hashes. Similarity grouping addresses a different problem. Two lists that vary by a single card can have different hashes but provide almost identical training and test examples. Linking decks at a Jaccard similarity of at least 0.70 and taking connected components produced 202 groups among the 206 accepted decks. Five grouped splits each yielded 145 training, 31 validation and 30 test decks. Group intersections were empty for every split.

The research extract uses read-only queries against Neon. It retains the fields required by the evaluation code while excluding free-text deck titles, external deck IDs and card descriptions. The local export includes a checksum manifest, a rejection table and an independent SQLite copy for checking joins. The analysis confirms unique deck–section–card keys, quantities from one to three per row and catalogue matches for all 9,904 entries. The [executed notebook](../../../david/EDA_v2.ipynb) records the analysis, including the distinction between missing values per deck and per membership record.

## 4.4 Quality checks and exclusions

The original team records describe a reduction from 324 source candidates through intermediate counts of 261 and 255 to 245 imported decks. The current database permits an independent audit from the import stage onward. The legality view retained 206 of the 245 imports (84.1%). Among the 39 excluded decks, 29 exceeded the Extra Deck limit and ten violated the combined copy limit. These two sets were disjoint. All Main Decks contained 40–60 cards. No Side Deck or card-section violations were observed.

![Imported deck counts and Main Deck size](../../../david/figures/quality.png)

*Community sample selection and Main Deck size. The first three counts come from earlier team records. The database supplies the final two.*

The ingestion log separately contains four unknown-card issues, six invalid-copy-count issues and one placeholder issue. An ingestion issue describes a processing event. A failed legality check describes a stored deck. Adding these counts to the 39 exclusions would mix units and could double count failures. No placeholder entries remained in the current export.

Event names, dates, tiers, placements, numeric ranks, source archetype labels and banlist dates were absent for every deck. There were no missing IDs, quantities or sections. Card-level archetype tags were absent for 4,332 of 9,904 rows (43.74%). Some cards have no meaningful assigned archetype. Treating every missing tag as the same strategy would create a spurious group. The [field audit](../../../david/figures/missing.csv) retains the denominator for every measure.

## 4.5 Deck structure and card concentration

Of the 206 passing decks, 148 used the minimum 40 Main Deck cards (71.8%). The mean was 42.45 and the median was 40. The average deck contained 22.64 distinct Main Deck identities. Hiding one fifth of the distinct cards therefore typically asks the model to recover several identities, regardless of how many copies were played.

The middle half of Main Deck sizes lies between 40 and 42. The usual 1.5-interquartile-range rule flags 26 decks above 45 cards. These are within the permitted range and remain in the analysis. For Extra Deck size both quartiles equal 15, causing the same rule to flag all 50 shorter Extra Decks. A mechanical deletion would favor full Extra Decks and suppress valid strategies. Spearman correlation between Main Deck size and distinct Main identities was 0.416, while the relationship with Extra Deck size was weak (−0.033). These are descriptive associations. Distinct identities and repeated slots are mechanically related to total size.

![Card prevalence and inferred strategy labels](../../../david/figures/distribution.png)

*Main Deck prevalence and inferred labels among passing community decks. Both axes of the rank plot use logarithmic scales.*

The 8,745 Main Deck slots contain 1,781 different cards. Of these, 1,040 (58.4%) occur in just one deck. Across five grouped runs, 230 of 682 masked card occurrences (33.7%) were absent from the corresponding training fold. None of the five models recovered any of these 230 cards in its first 20 recommendations. Each occurrence counts once per masking run, so this is a repeated sample. The [error breakdown](../../../david/hidden_audit.csv) keeps these cases in the denominator.

Raigeki appeared in 86 decks and Twin Twisters in 70. Only these two cards met the descriptive threshold of 30% deck prevalence. Together they occupied 223 slots (2.55%). A card can therefore be widespread without accounting for a large share of copies. For predictive evaluation, derive the staple set from training data within each split.

Each tagged Main Deck identity contributed one vote for a descriptive deck label. The highest count determined the label, with 23 ties kept separate. Blue-Eyes led the unambiguous categories with ten decks, followed by Dark Magician with seven. These inferred labels can reflect a small shared package. They should not serve as verified strategy annotations. Report subgroup sizes, keep small-group estimates exploratory and compare macro-averages with deck-weighted results.

![Presence counts of the thirty most common Main Deck cards](../../../david/figures/pairs.png)

*Joint presence in passing decks. Each deck contributes once per pair. The diagonal gives individual deck counts.*

Raigeki and Twin Twisters occurred together in 41 decks. The count combines card prevalence and strategy preferences. It cannot establish that either card makes the other more effective. Compare raw co-occurrence with normalized association and monitor recommendation popularity and catalogue coverage alongside recovery.

Across the [three tournament samples](../../../david/phase_5/dec25/ANALYSIS.md), cards present in at least 30% of decks accounted for 30.9% of Main slots in the 364 candidates, 24.3% in the 100 tests and 19.1% in the 717 research lists. Of 289 distinct Main IDs in the test sample, 185 were absent from the 2025 Main pool. The research cohort adds 1,152 IDs across all sections, bringing the union to 2,343. Event mix and selection differ, so these contrasts cannot isolate a year effect.

## 4.6 Rules over time and limits of the comparison

Eight TCG snapshots from YAML Yugi span the predecessor effective 9 December 2024 through 19 October 2026. We mapped Konami IDs to catalogue passcodes. Two delayed changes required additional rule dates. Mind Master and Elder Entity Norden remained forbidden through 27 September 2026. Perfectron Hydradrive Dragon became limited on 11 November 2026. The local history contains ten snapshots and 2,230 restriction rows after these adjustments (DawnbrandBots, n.d.; Konami, 2026a, 2026b).

The 11 November reconstruction contains 256 restrictions. The shared snapshot dated 19 November contained 253 before 25 December. Three cards explained the difference. The official list limits Maliss &lt;P&gt; Dormouse and Maliss &lt;P&gt; White Rabbit and forbids Maliss &lt;Q&gt; White Binder. All three were absent from the shared snapshot. On 25 December, with Ziv's approval, the team inserted the three rows into `public.banlist_entries`; the shared snapshot now also totals 256 restrictions and the two reconstructions agree. The candidate history remains isolated from live recommendations.

For a tournament record, match the most recent applicable list on or before the event, verify regional release eligibility, and quarantine records with unresolved rules. The catalogue lacks TCG release dates for 512 cards. An absent restriction does not establish availability. No historical list can be reliably assigned to the undated community decks. The [EDA comparison](../../../david/phase_3/FINDINGS.md) describes 206 community lists and 100 competitive lists from four 2026 events. Differences between these populations cannot isolate change over time.

See the [data card](../../../david/data_card.md), [source register and references](../../../david/references.md) and [community experiment](../../../david/community_results.md).
