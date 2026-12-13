"""Leakage-aware splits and hidden-card masking.

* Near-duplicate decks (Jaccard >= 0.70 on unique Main Deck cards) form one group and
  always land in the same split, so the model is never tested on a deck it saw a
  near-copy of.
* grouped_split  random 70/15/15 by group (used on the undated HF sample)
* time_split     train on older events, validate / test on the newest (dated data)
* mask_deck      hide a share of a test deck's cards; the model sees the rest
"""

from __future__ import annotations

import random
from dataclasses import dataclass

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

from .decks import Deck


def deck_card_matrix(decks: list[Deck]) -> tuple[sparse.csr_matrix, list[int]]:
    """Binary decks x cards matrix and the card id of each column."""
    vocab = sorted({c for d in decks for c in d.cards})
    col = {c: i for i, c in enumerate(vocab)}
    rows, cols = [], []
    for i, d in enumerate(decks):
        for c in d.cards:
            rows.append(i)
            cols.append(col[c])
    data = np.ones(len(rows), dtype=np.float32)
    return sparse.csr_matrix((data, (rows, cols)), shape=(len(decks), len(vocab))), vocab


def jaccard_groups(decks: list[Deck], threshold: float = 0.70) -> np.ndarray:
    """Group id per deck: connected components of the 'Jaccard >= threshold' graph."""
    n = len(decks)
    if n == 0:
        return np.zeros(0, dtype=int)
    x, _ = deck_card_matrix(decks)
    inter = (x @ x.T).tocoo()
    sizes = np.asarray(x.sum(axis=1)).ravel()
    mask = inter.row < inter.col
    r, c, v = inter.row[mask], inter.col[mask], inter.data[mask]
    jac = v / (sizes[r] + sizes[c] - v)
    keep = jac >= threshold
    graph = sparse.coo_matrix((np.ones(keep.sum()), (r[keep], c[keep])), shape=(n, n))
    _, labels = csgraph.connected_components(graph, directed=False)
    return labels


@dataclass
class Split:
    train: list[int]
    val: list[int]
    test: list[int]
    note: str = ""


def grouped_split(
    groups: np.ndarray, ratios: tuple[float, float, float] = (0.70, 0.15, 0.15), seed: int = 0
) -> Split:
    """Random split by group so that no group spans two splits. Deck shares are approximate."""
    rng = random.Random(seed)
    uniq = sorted(set(groups.tolist()))
    rng.shuffle(uniq)
    n = len(groups)
    members: dict[int, list[int]] = {g: [] for g in uniq}
    for i, g in enumerate(groups.tolist()):
        members[g].append(i)
    train, val, test = [], [], []
    t_train, t_val = ratios[0] * n, (ratios[0] + ratios[1]) * n
    filled = 0
    for g in uniq:
        target = train if filled < t_train else val if filled < t_val else test
        target.extend(members[g])
        filled += len(members[g])
    return Split(sorted(train), sorted(val), sorted(test), note=f"grouped seed={seed}")


def time_split(
    decks: list[Deck], groups: np.ndarray, val_frac: float = 0.15, test_frac: float = 0.15
) -> Split:
    """Train on the oldest events, validate on the next, test on the newest.

    Cuts fall between event dates, so one event never spans two splits. A near-duplicate
    group that crosses a cut is moved whole into the *earlier* split, so the test set
    never holds a near-copy of a training deck. Undated decks go to train.
    """
    dated = sorted({d.event_date for d in decks if d.event_date is not None})
    if len(dated) < 3:
        raise ValueError("time_split needs at least 3 distinct event dates")
    n = len(decks)
    # walk dates from newest, filling test then val
    by_date: dict = {}
    for i, d in enumerate(decks):
        by_date.setdefault(d.event_date, []).append(i)
    test_dates, val_dates, count = set(), set(), 0
    for d in reversed(dated):
        if count < test_frac * n:
            test_dates.add(d)
        elif count < (test_frac + val_frac) * n:
            val_dates.add(d)
        else:
            break
        count += len(by_date[d])
    order = {"train": 0, "val": 1, "test": 2}
    assign = []
    for d in decks:
        assign.append("test" if d.event_date in test_dates else "val" if d.event_date in val_dates else "train")
    # pull each group back to its earliest split
    earliest: dict[int, str] = {}
    for g, a in zip(groups.tolist(), assign, strict=True):
        if g not in earliest or order[a] < order[earliest[g]]:
            earliest[g] = a
    moved = sum(1 for g, a in zip(groups.tolist(), assign, strict=True) if earliest[g] != a)
    final = [earliest[g] for g in groups.tolist()]
    split = Split(
        [i for i, a in enumerate(final) if a == "train"],
        [i for i, a in enumerate(final) if a == "val"],
        [i for i, a in enumerate(final) if a == "test"],
    )
    first_test = min(test_dates)
    first_val = min(val_dates) if val_dates else first_test
    split.note = f"time: val from {first_val}, test from {first_test}; {moved} near-duplicate decks moved earlier"
    return split


def mask_deck(
    cards: frozenset[int], frac: float, rng: random.Random, min_hidden: int = 1
) -> tuple[list[int], list[int]]:
    """Split a deck's unique cards into (visible, hidden); at least one card stays visible."""
    items = sorted(cards)
    rng.shuffle(items)
    n_hidden = max(min_hidden, round(frac * len(items)))
    n_hidden = min(n_hidden, len(items) - 1)
    return sorted(items[n_hidden:]), sorted(items[:n_hidden])
