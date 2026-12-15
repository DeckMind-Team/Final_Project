# Dataset extension and historical checks

Reviewed on 15 December 2026. The original shared database remains unchanged. The new data is in local staging.

## Candidate search

| Source | What was found | Decision |
| --- | --- | --- |
| [feregrino, Yu-Gi-Oh! Decks](https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b) | The pinned README labels the dataset CC BY-SA 3.0, identifies YGOPRODeck as the source and describes arrays of passcodes. Publication or edit timestamps do not establish event dates. | Internal community analysis using the existing project approval. Exclude descriptions, player fields, URLs and deck titles. Retain the three card sections, category and shard lineage. No public release of rows or models. |
| [Kaggle, ioexception](https://www.kaggle.com/datasets/ioexception/yugioh-decks) | The HF maintainer links this as another distribution of the same project. | Do not treat it as an independent replication or count its rows twice. Independent file identity was not established. |
| [YGO-Turns](https://huggingface.co/datasets/Rifa456/YGO-Turns) | Research data describes end-of-turn positions from historical online play under rules predating Master Rule 1. | Useful for game-state research. It lacks the required contemporary registered lists and verified placements. |
| [GitHub, yugo deck analytics](https://github.com/GerardLab77/ygo-metapulse) | Import pipeline accepts external files and can fall back to fixtures. | A code repository cannot establish which real events were included or rights to the underlying content. Exclude fixtures. |
| [GitHub, yugi-decks](https://github.com/isaiasgv/yugi-decks) | Decks reconstructed from screen appearances. | Fictional lists are outside Advanced TCG competitive sampling. |
| [Official event inventory](../events.csv) and [European leads](../references.md) | Eleven events represent up to 480 positions. The calendar must be reconciled with actual competitive start dates. | Await source-specific permission. Keep the test-only contingency separate. Neither search of Zenodo nor arXiv identified a qualifying open collection with complete sections, placement and dates in the target window. |

Attribution for the derivation is to feregrino, Yu-Gi-Oh! Decks, revision fec4b99af4353978c2efd5320c9c52c3c75f479b, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Transformations included filtering, identifier mapping, normalization, content hashing, deduplication and sampling. Review upstream rights and share-alike obligations before any distribution. No site credential, password or user identifier forms part of the export.

## Six-list comparison

We compared the first six [YAML Yugi TCG vectors](https://github.com/DawnbrandBots/yaml-yugi-limit-regulation/tree/master/data/tcg) with the full dated lists in YGO Omega. [Raw comparison](evidence/comparison.csv) precedes artwork normalization. [DuelBase](https://duelbase.app/tcg/banlists/tcg/2025-04-07) credits YAML Yugi and therefore cannot be treated as an independent vote. Omega is a separate publication, although common upstream inputs are possible.

| Effective date and comparison source | Entries | Exact card and status after alias resolution |
| --- | ---: | ---: |
| [9 Dec 2024](https://omega.duelistsunite.org/banlist-timeline/2024-12-09) | 196 | 196 |
| [7 Apr 2025](https://omega.duelistsunite.org/banlist-timeline/2025-04-07) | 207 | 207 |
| [15 Sep 2025](https://omega.duelistsunite.org/banlist-timeline/2025-09-15) | 208 | 208 |
| [27 Oct 2025](https://omega.duelistsunite.org/banlist-timeline/2025-10-27) | 214 | 213 |
| [2 Feb 2026](https://omega.duelistsunite.org/banlist-timeline/2026-02-02) | 216 | 216 |
| [18 May 2026](https://omega.duelistsunite.org/banlist-timeline/2026-05-18) | 226 | 226 |

Three artwork IDs recur on every list. The existing card_images table maps 18144506 to 18144507, 80604091 to 80604092 and 83764718 to 83764719. Every card identity matches after mapping. The only status discrepancy is passcode 06728559, stored as integer 6728559. Both [Omega](https://omega.duelistsunite.org/banlist-timeline/2025-10-27) and [Yugipedia](https://yugipedia.com/wiki/October_2025_Lists_%28TCG%29) mark Archnemeses Protos forbidden on 27 October 2025. The new banlists_reviewed.csv changes exactly that entry from limited to forbidden. The earlier CSV remains unchanged. This is a secondary-source reconciliation. Regional release and special-event exceptions remain checks for each event.

## Results and limitations

The [74-file manifest](evidence/manifest.csv) records each original byte hash and the count retained at each stage. The parser rejects malformed arrays or missing sections, which can bias the sample toward complete Extra and Side lists. First-failure counts sum to 202,236. The [category table](evidence/categories.csv) shows that the mean Side Deck size for tournament-labelled submissions was 14.98 compared with 11.64 for casual lists. Mean distinct Main Deck identities were 21.12 and 24.19 respectively. This describes the selected submissions, without causal or time-trend claims.

The [evaluation](evidence/results_table.md) uses the team's existing grouped protocol and default hyperparameters. Five train/validation/test splits contain 1,326 connected groups among 1,500 decks. Repeated test observations represent 866 distinct tested decks. The 14.3 percentage point difference between hybrid and co-occurrence is based on rounded seed means. The paired per-deck calculation weights repeated appearances differently and reports 0.1439 with a bootstrap interval of 0.1259 to 0.1621. Repeated splits share observations. The estimates are conditional on this selected sample. The [cold-start counts](evidence/cold.csv) use individual masked occurrences, with True indicating zero training prevalence.

The chronology test and ML implementation are separate. The approved source field in the project database records an internal decision only. The underlying rights status, confirmation of each dated event and outstanding list exceptions should be resolved before publishing results on competition data.
