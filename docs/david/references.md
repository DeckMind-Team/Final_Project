# Research and permission register · 15 December 2026

## Scope and source decisions

| Source | What the evidence supports | Decision and remaining question |
| --- | --- | --- |
| [feregrino on Hugging Face](https://huggingface.co/datasets/feregrino/yugioh-decks) | Dataset licence label CC BY-SA 3.0. Community fields do not establish tournament dates. | Use the existing team-approved private extract for grouped experiments. Verify provenance and redistribution conditions before publishing derivatives. The 9 December advisor decision concerns project scope. |
| [YGOPRODeck card API](https://ygoprodeck.com/api-guide/) | Documented catalogue access. Cache locally and observe the provider's current request limits. | Existing internal catalogue sufficient. The card endpoint does not grant access to a competition archive. No images or descriptions in handoff. |
| [YGOPRODeck tournament results](https://ygoprodeck.com/tournaments/) | Individual tournaments and placements are publicly visible. | Requested private structured export, model use, attribution and redistribution conditions via the [official contact](https://api.ygoprodeck.com/help/). Await response. |
| [Konami events](events.csv) | Official calendars and separate published deck lists. Article date may be the last day. | Requested clarification through the [EU web portal](https://www.konami.com/games/eu/en/pages/terms_and_conditions/) and referral to the relevant team. Site-specific scope remains unresolved. No extraction of player lists. |
| [Konami TCG restrictions](https://www.yugioh-card.com/eu/play/forbidden-and-limited-list/) | Combined limits apply across Main, Extra and Side. The EU selector does not expose a complete static archive in the reviewed text. | Used dated official notices for cross-checks. Review [site terms](https://www.yugioh-card.com/eu/website-terms/) and any regional differences before distribution. |
| [YAML Yugi](https://github.com/DawnbrandBots/yaml-yugi-limit-regulation) | Machine-readable TCG restriction vectors by Konami database ID. Repository displays AGPL-3.0. | Eight source snapshots obtained from the public data directory. Local conversion only. Repository licensing does not settle underlying rights or every delayed effect. |
| [YGOResources](https://db.ygoresources.com/about/api) | Targeted requests and caching. Contact the provider for a full offline copy. | Supplementary metadata only. No bulk query needed. |
| [YGO-Turns](https://huggingface.co/datasets/Rifa456/YGO-Turns) | Turn-level observations with partial game state. | The available schema does not establish complete Main, Extra and Side lists with event placement. Exclude from deck-completion evaluation. |
| [YGOData](https://ygodata.com/) | DuelingBook ranked match statistics. | Match-level information does not establish the required tournament lists and rules. |

Both approved email requests were sent separately, without attachments, on 15 December. No positive reply was available at the time of review. The other permission templates remain unsent. The private local archive is separate from the deliverables for Git. No source status was changed in Neon.

## Candidate volume

The [eight official North American publications](events.csv) cover 288 nominal slots. The date fields refer to the full event weekend. Confirm the Advanced tournament day and any region-specific release or registration exceptions before accepting a deck. For example, Houston ended on 18 October 2026. Applying the 19 October update to Houston would use future rules.

Three additional European Top 64 events identified in the requested archive expand the planning ceiling by 192, to **480 potential positions across eleven events**. To yield 300 unique legal decks at that ceiling, at least 62.5% must be available, permitted and valid. A Top 64 cut does not imply that every list is available.

| Additional event | Archive date | Candidate restriction date | Published event evidence |
| --- | --- | --- | --- |
| Lille | 27 Sep 2025 | 15 Sep 2025 | [YGOPRODeck Lille](https://ygoprodeck.com/tournament/x-3589) |
| Bologna | 22 Nov 2025 | 27 Oct 2025 | [YGOPRODeck Bologna](https://www.ygoprodeck.com/tournament/ycs-bologna-3864) |
| Paris | 19 Sep 2026 | 18 May 2026 | [YGOPRODeck Paris](https://ygoprodeck.com/tournament/a-5034) |

For a small transfer test, start with the four most recent candidate events (Columbus, Paris, Houston and Orlando, up to 160 positions). If all are cleared, allocate 25 distinct lists to each event without looking at model scores. Within event, sort by a seeded hash of an anonymous deck key and take the first 25 eligible records. Document shortfalls and all rejection reasons. Freeze selection before inference. This contingency set is test-only. No current deck has been counted toward it.

## History sources and reconciliation

The [TCG directory](https://github.com/DawnbrandBots/yaml-yugi-limit-regulation/tree/master/data/tcg) supplies full vectors dated 2024-12-09, 2025-04-07, 2025-09-15, 2025-10-27, 2026-02-02, 2026-05-18, 2026-09-21 and 2026-10-19. The pre-2025 vector covers the beginning of the requested window. The download verifies each Git blob. The conversion checks cardinalities, rejects unknown IDs and placeholders, and round-trips all 2,230 entries through the project ML reader.

The [21 September notice](https://www.yugioh-card.com/en/limited/list_2026-09-21/) delays the two releases until 28 September. The [19 October notice](https://www.yugioh-card.com/en/limited/list_2026-10-19/) delays the new limit for Perfectron until 11 November. The local catalogue gives its TCG release as 12 November. Check region and actual release before using it on the boundary. Its absence from the earlier restrictions is not proof that the card was eligible. The October notice also corroborates all [three Maliss mismatches](history_differences.csv). The first six vectors have internal checks only. Complete independent historical and regional review is outstanding.

## References for the report

- Creative Commons. (n.d.). [Attribution-ShareAlike 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/).
- DawnbrandBots. (n.d.). [YAML Yugi Forbidden & Limited Lists](https://github.com/DawnbrandBots/yaml-yugi-limit-regulation) [Data repository]. GitHub.
- European Parliament & Council of the European Union. (2016). [Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/). Official Journal of the European Union, L 119, 1–88.
- feregrino. (n.d.). [yugioh-decks](https://huggingface.co/datasets/feregrino/yugioh-decks) [Data set]. Hugging Face.
- Konami. (n.d.). [Yu-Gi-Oh! NEURON](https://www.konami.com/games/eu/en/products/yugioh_neuron/).
- Konami. (2026a, September 21). [Forbidden & Limited Lists](https://www.yugioh-card.com/en/limited/list_2026-09-21/).
- Konami. (2026b, October 19). [Forbidden & Limited Lists](https://www.yugioh-card.com/en/limited/list_2026-10-19/).
- OWASP Foundation. (n.d.). [Password storage cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
- Sherwood, J. (2024, April 17). [Digital deckbuilding](https://edhrec.com/articles/digital-deckbuilding-the-how-to-guide-to-building-a-commander-deck-using-edhrec-archidekt-and-commander-spellbook). EDHREC.
- YGO.info. (n.d.). [Card database and deck builder](https://ygo.info/).
- YGOlytics. (n.d.). [Opening hand odds, decks and card data](https://ygolytics.com/app).
- YGOPRODeck. (n.d.). [Yu-Gi-Oh! API guide](https://ygoprodeck.com/api-guide/).

Online sources reviewed 15 December 2026. The dates in the event inventory are event dates, not citation dates.
