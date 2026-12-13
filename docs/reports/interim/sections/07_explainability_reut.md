# §7 Explainability (Reut, draft v0, ~0.5 page)

<!-- Code: Recommender.explain() in ml/training/*.py, Item2Vec.neighbours(),
ml/clustering/cluster_decks.py (profiles.csv), ml/engine/item2vec_engine.py (reason text). -->

We separate what the model has learned overall (**model level**) from why it made one suggestion (**prediction level**).

**Model level.**
- *Card neighbourhoods*: for any card, its nearest cards in the Item2Vec space ("plays like"). A sanity check we show in the report: the neighbours of an archetype's starter should be that archetype's other core cards, not generic staples.
- *Cluster profiles*: each HDBSCAN deck cluster is described by its size, the source archetype label most of its decks carry, and its **signature cards** – cards played by at least half of the cluster with the highest lift (share inside the cluster ÷ share overall). Figure: the 2-D deck map coloured by cluster.

**Prediction level.**
- Every suggestion carries the **cards in the user's deck that drove it**: for co-occurrence, the visible cards with the largest co-play count with the suggested card ("played with X in 41 decks"); for Item2Vec, the visible cards closest to it in the embedding space ("plays like X and Y"). These contributions add up to the score for co-occurrence exactly, and approximately for Item2Vec (the score is the cosine with the mean deck vector).
- The **cluster** the partial deck falls into, so the player sees "your deck looks like cluster 4 (mostly *Snake-Eye*)" next to the suggestion.
- The **rule filter's** action is shown too: suggestions removed because they are Forbidden on the selected ban list.

Why not SHAP for now: for co-occurrence and Item2Vec the contribution of each visible card can be read directly, which is cheaper and exact (or nearly). For the DAE (January) we will use a drop-one-card attribution – the change in a suggestion's score when each visible card is removed – and compare it with the Item2Vec explanation on the same decks.

Limit we state plainly: these explanations describe **co-play patterns in tournament decks**, not proven in-game synergy or higher win rates.
