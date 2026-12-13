"""Tests for the ML harness. Run from the repo root: pytest ml/tests -v"""

import random
from datetime import date

import numpy as np
import pytest

from ml.clustering import cluster_decks
from ml.engine import item2vec_engine
from ml.evaluation import error_analysis, evaluate
from ml.evaluation import metrics as M
from ml.evaluation.significance import holm, paired_bootstrap, wilcoxon
from ml.preprocessing.decks import Deck, forbidden_at, load_banlists, load_decks
from ml.preprocessing.splits import grouped_split, jaccard_groups, mask_deck, time_split
from ml.preprocessing.synthetic import generate, write
from ml.training.baselines import ArchetypePopularity, CoOccurrence, Popularity
from ml.training.item2vec import Item2Vec


@pytest.fixture(scope="module")
def csv_path(tmp_path_factory):
    p = tmp_path_factory.mktemp("data") / "syn.csv"
    write(str(p), generate(240, seed=1))
    return str(p)


@pytest.fixture(scope="module")
def decks(csv_path):
    return load_decks(csv_path)


def d(i, cards, day=None):
    return Deck(deck_id=str(i), cards=frozenset(cards), event_date=day)


# ------------------------------------------------------------------ metrics
def test_recall_and_ndcg_by_hand():
    ranked, hidden = [5, 1, 7, 2], {1, 2, 9}
    assert M.recall_at_k(ranked, hidden, 2) == pytest.approx(1 / 3)
    assert M.recall_at_k(ranked, hidden, 4) == pytest.approx(2 / 3)
    dcg = 1 / np.log2(3) + 1 / np.log2(5)
    idcg = 1 + 1 / np.log2(3) + 1 / np.log2(4)
    assert M.ndcg_at_k(ranked, hidden, 4) == pytest.approx(dcg / idcg)
    assert M.ndcg_at_k([1, 2, 9], hidden, 3) == pytest.approx(1.0)
    assert M.hit_at_k(ranked, hidden, 1) == 0.0


def test_legal_coverage_popularity():
    assert M.legal_rate([1, 2, 3, 4], 4, {2}) == 0.75
    assert M.catalog_coverage([[1, 2], [2, 3]], 2, 10) == 0.3
    assert M.mean_popularity([1, 2], 2, {1: 0.5, 2: 0.1}) == pytest.approx(0.3)


def test_significance_helpers():
    a = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 0.55, 0.65, 0.75])
    assert wilcoxon(a, a) == 1.0
    b = a - 0.1 + np.array([0.01, -0.01, 0.02, -0.02, 0.0, 0.01, -0.01, 0.0])
    assert wilcoxon(a, b) < 0.05
    diff, lo, hi = paired_bootstrap(a, b)
    assert diff == pytest.approx(0.1) and lo < diff < hi
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


# ------------------------------------------------------------ preprocessing
def test_load_decks_and_banlists(csv_path, tmp_path):
    decks = load_decks(csv_path)
    assert len(decks) == 240 and all(len(x.cards) >= 10 for x in decks)
    assert decks[0].event_date <= decks[-1].event_date
    ban = tmp_path / "ban.csv"
    ban.write_text("format,effective_date,card_id,card_name,status\n"
                   "tcg,2025-01-01,1,A,forbidden\ntcg,2025-06-01,2,B,forbidden\ntcg,2025-06-01,3,C,limited\n")
    lists = load_banlists(str(ban))
    assert forbidden_at(lists, date(2025, 3, 1)) == {1}
    assert forbidden_at(lists, date(2025, 7, 1)) == {2}


def test_jaccard_groups_merge_near_duplicates():
    base = set(range(20))
    decks = [d(0, base), d(1, base - {0} | {99}), d(2, set(range(100, 120)))]
    g = jaccard_groups(decks, 0.7)
    assert g[0] == g[1] != g[2]


def test_grouped_split_keeps_groups_together(decks):
    groups = jaccard_groups(decks, 0.5)   # loose threshold -> some real groups
    sp = grouped_split(groups, seed=3)
    assert sorted(sp.train + sp.val + sp.test) == list(range(len(decks)))
    side = {}
    for name, idx in (("train", sp.train), ("val", sp.val), ("test", sp.test)):
        for i in idx:
            assert side.setdefault(groups[i], name) == name


def test_time_split_test_is_newest_and_leak_free(decks):
    groups = jaccard_groups(decks, 0.7)
    sp = time_split(decks, groups)
    earliest_test = min(decks[i].event_date for i in sp.test)
    # train decks dated on/after the test cut are only those pulled back with a near-duplicate
    late_train = [i for i in sp.train if decks[i].event_date >= earliest_test]
    group_min = {}
    for i, g in enumerate(groups.tolist()):
        group_min[g] = min(group_min.get(g, decks[i].event_date), decks[i].event_date)
    assert all(group_min[groups[i]] < earliest_test for i in late_train)
    test_groups = {groups[i] for i in sp.test}
    assert not test_groups & {groups[i] for i in sp.train}


def test_mask_is_deterministic_and_partitions():
    cards = frozenset(range(30))
    v1, h1 = mask_deck(cards, 0.2, random.Random(7))
    v2, h2 = mask_deck(cards, 0.2, random.Random(7))
    assert (v1, h1) == (v2, h2) and len(h1) == 6
    assert set(v1) | set(h1) == cards and not set(v1) & set(h1)
    assert mask_deck(frozenset({1, 2}), 0.9, random.Random(0))[0]   # one card stays visible


# ------------------------------------------------------------------ models
@pytest.mark.parametrize("cls", [Popularity, CoOccurrence, ArchetypePopularity, Item2Vec])
def test_models_never_recommend_visible_or_excluded(cls, decks):
    m = cls().fit(decks[:200])
    visible = sorted(decks[210].cards)[:12]
    recs = m.recommend(visible, 20, exclude={visible[0] + 1})
    assert len(recs) == 20 and not set(recs) & set(visible) and visible[0] + 1 not in recs


def test_learned_models_beat_popularity_on_synthetic(decks):
    train, test = decks[:200], decks[200:]
    rng = random.Random(0)
    cases = [mask_deck(x.cards, 0.2, rng) for x in test]
    def score(m):
        return np.mean([M.recall_at_k(m.recommend(v, 20), set(h), 20) for v, h in cases])
    pop = score(Popularity().fit(train))
    assert score(CoOccurrence().fit(train)) > pop
    assert score(Item2Vec(backend="ppmi").fit(train)) > pop


def test_item2vec_save_load_and_explain(decks, tmp_path):
    m = Item2Vec(backend="ppmi", dim=16).fit(decks)
    p = tmp_path / "i2v.npz"
    m.save(str(p))
    m2 = Item2Vec.load(str(p))
    visible = sorted(decks[0].cards)[:10]
    assert m.recommend(visible, 10) == m2.recommend(visible, 10)
    top = m.recommend(visible, 1)[0]
    assert len(m.explain(visible, top, n=2)) == 2
    assert m.neighbours(visible[0], 3)


# -------------------------------------------------------------- end to end
def test_harness_end_to_end(csv_path, tmp_path):
    out = tmp_path / "run"
    evaluate.main(["--decks", csv_path, "--seeds", "2", "--split", "time", "--tune",
                   "--models", "popularity", "cooccurrence", "item2vec", "--out", str(out)])
    for f in ("per_deck.csv", "per_hidden.csv", "summary.csv", "significance.csv", "tuning.csv",
              "results_table.md", "run_info.json"):
        assert (out / f).exists(), f
    error_analysis.main(["--run", str(out), "--k", "20"])
    assert (out / "error_analysis.md").exists()


def test_clustering_end_to_end(csv_path, tmp_path):
    out = tmp_path / "clu"
    cluster_decks.main(["--decks", csv_path, "--out", str(out), "--min-cluster-size", "5"])
    for f in ("assignments.csv", "profiles.csv", "cluster_metrics.json", "clusters_2d.png"):
        assert (out / f).exists(), f


class _Cursor:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def execute(self, sql, params):
        self.ids = params[0]

    def fetchall(self):
        return [{"card_id": i, "name": f"Card {i}"} for i in self.ids]


class _Conn:
    def cursor(self):
        return _Cursor()


def test_item2vec_engine_matches_backend_contract(decks, tmp_path, monkeypatch):
    p = tmp_path / "i2v.npz"
    Item2Vec(backend="ppmi", dim=16).fit(decks).save(str(p))
    item2vec_engine._model.cache_clear()
    monkeypatch.setattr(item2vec_engine, "MODEL_PATH", str(p))
    monkeypatch.setattr(item2vec_engine, "_model", lambda path=str(p): Item2Vec.load(path))
    known = sorted(decks[0].cards)[:10]
    out = item2vec_engine.recommend(_Conn(), known, set(known), 5)
    assert len(out) == 5
    assert set(out[0]) == {"card_id", "name", "score", "reason"} and "Plays like" in out[0]["reason"]
