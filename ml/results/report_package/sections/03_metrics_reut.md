# §3 Technical metrics and target (Reut, draft v0, ~1 page)

<!-- Code: ml/evaluation/metrics.py. Keep the formulas and the code identical.
Numbers marked [RUN] come from ml/results/<run>/results_table.md once the real run is done. -->

## 3.x Offline task

For each test deck $d$ let $D_d$ be its set of unique Main Deck cards. We hide a random 20% of them, $H_d \subset D_d$ ($|H_d| = \max(1, \operatorname{round}(0.2|D_d|))$), and give the model the rest, $V_d = D_d \setminus H_d$. The model returns a ranked list of cards not in $V_d$; after the rule filter removes cards Forbidden on the deck's event date, its first $K$ entries are $R_d^K$. Results are averaged over the test decks $\mathcal{T}$, then over 5 seeds (each seed redraws the split and the masks). We report $K \in \{10, 20\}$: a player looks at one screen of about ten suggestions, and $|H_d|$ is typically 5–7, so $K = 20$ shows whether the hidden cards are near the top at all.

## 3.y Metrics

**Recall@K** – share of hidden cards recovered:

$$\text{Recall@}K = \frac{1}{|\mathcal{T}|}\sum_{d \in \mathcal{T}} \frac{|R_d^K \cap H_d|}{|H_d|}$$

**NDCG@K** – rewards putting hidden cards near the top (binary relevance):

$$\text{DCG}_d@K = \sum_{i=1}^{K} \frac{\mathbb{1}[r_{d,i} \in H_d]}{\log_2(i+1)}, \qquad \text{IDCG}_d@K = \sum_{i=1}^{\min(|H_d|, K)} \frac{1}{\log_2(i+1)}, \qquad \text{NDCG@}K = \frac{1}{|\mathcal{T}|}\sum_d \frac{\text{DCG}_d@K}{\text{IDCG}_d@K}$$

**Hit@K** – share of decks with at least one hidden card in $R_d^K$ (reported, not a target).

**Legal-recommendation rate** – share of the *raw* model output (before the rule filter) that may legally be added on the deck's event date $t_d$, where $F(t_d)$ is the set of cards Forbidden on the list in force at $t_d$:

$$\text{Legal@}K = \frac{1}{|\mathcal{T}|}\sum_d \frac{|\{c \in \tilde R_d^K : c \notin F(t_d)\}|}{|\tilde R_d^K|}$$

The final suggestions are legal by construction (100%) because the rule filter runs after the model; Legal@K tells us how much the filter has to correct.

**Catalog coverage** – how much of the card pool the system ever suggests, where $\mathcal{C}_{\text{train}}$ is the set of cards seen in training decks:

$$\text{Coverage@}K = \frac{\left|\bigcup_{d} R_d^K\right|}{|\mathcal{C}_{\text{train}}|}$$

**Popularity bias** – mean training popularity of what we suggest, with $\text{pop}(c)$ the share of training decks that play card $c$; lower means the model leans less on staples:

$$\text{MeanPop@}K = \frac{1}{|\mathcal{T}|}\sum_d \frac{1}{K}\sum_{c \in R_d^K} \text{pop}(c)$$

## 3.z Numerical target

Primary metric: **Recall@20 on the time-based test split**. Target for the primary learned model $M$ against the co-occurrence baseline $B$:

$$\frac{\text{Recall@20}(M) - \text{Recall@20}(B)}{\text{Recall@20}(B)} \;\ge\; \delta, \qquad \delta = \max\!\left(10\%,\; \frac{2\,s_B}{\text{Recall@20}(B)}\right)$$

with the difference significant under the paired Wilcoxon test after Holm correction ($p < 0.05$), and **100% legal suggestions** after the rule filter. Here $s_B$ is the standard deviation of the baseline's Recall@20 across the 5 seeds.

Justification. (1) The floor of 10% sits below the ≈16% average relative gain LightGCN reports over a strong graph baseline (He et al., 2020); our data are far smaller and the gain from learned models over a tuned item-based baseline is often small or absent (Ferrari Dacrema et al., 2019), so a higher bar would be speculative. (2) The second term makes sure the gain is larger than run-to-run noise, so we never claim an improvement the seeds alone could explain. (3) On the November HF sample, co-occurrence already improved Recall over popularity by +64% but still missed about 78% of hidden cards (re-measured with the harness: co-occurrence Recall@20 = 0.358, i.e. 64% of hidden cards missed, +149% relative to popularity), so there is room for the target to be met.

Filled-in target (harness run on the real data, 206 undated HF community decks, grouped split, 5 seeds): Recall@20(B) = 0.358 ± 0.089 (mean ± SD across seeds) → δ = max(10%, 49.5%) = 49.5% → target Recall@20(M) ≥ 0.535.
