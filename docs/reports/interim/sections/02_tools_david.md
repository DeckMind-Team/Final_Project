# §2 Existing deck-building tools

A player with a partial deck has two related questions. Which cards tend to work together, and which of them can I add under the rules of this format? Current tools answer different parts of that decision.

| Tool | Documented capability | Relevance to DeckMind |
| --- | --- | --- |
| [YGOPRODeck](https://ygoprodeck.com/tournaments/) | Browse competition results and lists. Its [card API](https://ygoprodeck.com/api-guide/) supplies structured card information. | A player can compare successful lists. A tournament result alone does not isolate the contribution of any one card. |
| [Yu-Gi-Oh! NEURON](https://www.konami.com/games/eu/en/products/yugioh_neuron/) | Scan cards, find published decks, check restrictions and simulate opening hands. | A reference for deck input and rules checks. |
| [YGOlytics](https://ygolytics.com/app) | Explore opening-hand odds and card usage across selected lists. | Supports consistency checks once candidate cards are known. |
| [YGO.info](https://ygo.info/) | Search cards, inspect archetype relations and build decks. | A reference for navigating related cards. The public description alone cannot establish its ranking algorithm. |
| [EDHREC](https://edhrec.com/articles/digital-deckbuilding-the-how-to-guide-to-building-a-commander-deck-using-edhrec-archidekt-and-commander-spellbook) | Recs compares an entered Magic Commander list with similar decks. | A direct precedent for recommendations conditioned on a deck. Its game and construction rules differ. |

DeckMind tests whether the known Main Deck cards help recover missing cards beyond a popularity baseline in Advanced TCG. The prototype ranks new card identities, excludes cards already present across the three sections, filters forbidden candidates when a list is available and gives a short reason. An experiment can measure recovery under a fixed masking protocol. It cannot establish that the proposed card increases the player's chance of winning. See [references](../../../david/references.md).
