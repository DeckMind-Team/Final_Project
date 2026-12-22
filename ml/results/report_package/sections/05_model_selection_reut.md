# §5 Model selection (Reut, draft v0, ~1 page)

<!-- Code: ml/training/baselines.py, ml/training/item2vec.py. Fill [RUN] from results_table.md
and run_info.json (fit time, ms/deck, machine). -->

## Baselines

All models get the same input – the visible unique Main Deck cards $V$ – and return a ranked list; the same rule filter runs after every model.

- **Global popularity** – $s(c) = \text{pop}(c)$, the share of training decks that play $c$. Ignores the deck entirely; the floor any model must clear.
- **Co-occurrence** – $s(c \mid V) = \sum_{v \in V} N(v, c)$, where $N(v,c)$ is the number of training decks containing both cards. This is the method used by public tools and our November baseline. A cosine-normalised variant ($N(v,c)/\sqrt{N(v)N(c)}$) is tried on the validation split.
- **Archetype popularity** – take the most common card archetype among $V$, then rank cards by how often decks of that archetype play them; falls back to global popularity. A human-style heuristic that uses only visible cards, so it cannot leak the hidden ones.

## Primary learned model (interim): Item2Vec + nearest neighbours

Each training deck is a set; Item2Vec learns a vector $e_c$ per card so that cards played together are close (Barkan & Koenigstein, 2016). For a partial deck, $u = \text{normalise}\big(\frac{1}{|V|}\sum_{v \in V} e_v / \lVert e_v\rVert\big)$ and $s(c \mid V) = \cos(u, e_c)$. Dimension and the PMI shift are picked on the validation split. Two training back-ends: gensim skip-gram with negative sampling (the paper's method) and, where gensim is unavailable, a truncated SVD of the shifted PPMI matrix, which Levy and Goldberg (2014) show is what SGNS approximates. The run records which back-end was used (this run: `item2vec_backend` = gensim, i.e. gensim SGNS). An Item2Vec + co-occurrence blend ($\alpha$ tuned on validation) is reported as an ablation.

Why Item2Vec first: it is the smallest step from counts to a learned representation, trains in seconds on a CPU, gives card vectors we reuse for deck clustering and explanations, and is the first layer of the planned pipeline (§5 architecture).

**Next (January): denoising autoencoder.** Input: the binary deck vector with cards dropped at random; output: a score per card; loss: multinomial log-likelihood as in Mult-DAE (Liang et al., 2018). It is the model that can express "C only with A and B". It replaces Item2Vec as the primary model only if it meets the §3 target on the same splits.

## Table Y – Model trade-offs

| Model | What it captures | Data it needs | Training cost (our data) | Inference | Explainability | Status |
| --- | --- | --- | --- | --- | --- | --- |
| Popularity | Nothing about the deck | Any | none | trivial | "most played card" | baseline |
| Co-occurrence | Pairwise co-play | Hundreds of decks | one sparse product (0.003 s) | 0.30 ms/deck | exact: "played with X in N decks" | baseline |
| Archetype popularity | Archetype staples | Card archetype tags | none | trivial | "common in X decks" | baseline |
| **Item2Vec** | "Plays like" similarity, incl. cards rarely seen together | Hundreds of decks; better with more | 0.26 s on CPU | 0.14 ms/deck | neighbour cards in the deck; card-vector neighbours | **interim primary** |
| Denoising autoencoder | Non-linear, multi-card synergies | ≥ ~1,000 decks to be stable (our estimate) | minutes on CPU | one forward pass | weaker; needs attribution (e.g. drop-one-card) | January |
| LightGCN | Multi-hop deck–card graph signal | Large interaction graphs | higher; GPU helpful | embedding lookup | weak | stretch only |

Machine and timings for the table: MacBook Air, Apple M4 (arm64), 10 CPU cores, 16 GB RAM, no GPU; macOS 27.2.1; Python 3.12.16 (numpy 2.5.5, scikit-learn 1.10.0, gensim 4.4.0). Fit time is the mean over 5 seeds on the training split; inference is mean wall-clock per test deck, including the rule filter.
