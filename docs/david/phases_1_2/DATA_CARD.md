# DeckMind | Plan B evaluation | 15 December 2026

**Question** — Can a model trained on undated community decks recover missing Main Deck cards in recent competitive lists? Keep the test set separate throughout model selection.

| Sample | Coverage | Quality checks |
| --- | --- | --- |
| Community training pool | 206 of 245 imported decks, 8,745 Main slots | 29 oversized Extra decks and 10 copy-limit failures excluded. No event dates. |
| Competitive test | 100 unique TCG lists, 4,281 deck/section/card rows, 7,225 copies | Main 40–60, Extra 15, Side 15. No placeholders. All pass reconstructed rules and catalogue release dates. |

**Sampling** — 25 lists each from YCS Columbus (23 May), Montreal (15 August), Houston (17 October) and Orlando (7 November), all in 2026. Their respective restriction dates were 18 May, 18 May, 28 September and 19 October. See [event evidence](events.csv).

**Selection** — Of 127 structurally valid records, 10 lacked a full three-section match to published lists and 7 failed release checks. One failed both. Removing both records of a duplicate with conflicting placements left 109. Nine remain in reserve. Placement bands come from HF. Exact results remain unverified.

**Limits** — North American Top 32 lists overrepresent successful strategies. The 100 lists form 38 connected groups at Jaccard ≥ 0.70 on unique Main IDs. No group crosses into the 206. Report by event and group. This is a cross-domain test. It cannot establish win rates or chronological improvement. Historical restrictions are provisional.

**Provenance** — [feregrino, Yu-Gi-Oh! Decks](https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b), labelled [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), upstream YGOPRODeck. AI-assisted filtering, ID normalization and composition checks. No player fields, free text or images. Private evaluation only. Upstream permissions remain unresolved. See [source decisions](sources.csv).
