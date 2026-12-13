"""SYNTHETIC decks in the export_decks.py CSV format - for tests and smoke runs only.

Never report numbers from this data. It exists so the harness, models and clustering can
run end-to-end before (or without) access to the real database.

    python -m ml.preprocessing.synthetic data/samples/synthetic_decks.csv --decks 400
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import date, timedelta

COLUMNS = ["deck_id", "deck_key", "deck_name", "source", "origin", "results_verified", "event_name", "event_date",
           "event_tier", "placement", "placement_rank", "archetype_label", "format", "banlist_date", "section",
           "card_id", "card_name", "quantity", "frame_type", "card_archetype", "is_placeholder", "is_legal",
           "is_valid_partial"]


def generate(n_decks: int = 400, n_archetypes: int = 8, seed: int = 0) -> list[dict]:
    rng = random.Random(seed)
    staples = list(range(1000, 1025))           # generic cards most decks play
    techs = list(range(2000, 2200))             # rare side cards
    archetypes = {}
    for a in range(n_archetypes):
        core = list(range(10_000 + 100 * a, 10_000 + 100 * a + 14))
        engine = list(range(10_000 + 100 * a + 50, 10_000 + 100 * a + 56))   # optional 6-card package
        archetypes[f"Arch{a}"] = (core, engine)
    start = date(2025, 1, 4)
    rows = []
    for i in range(n_decks):
        name = rng.choice(list(archetypes))
        core, engine = archetypes[name]
        cards = set(rng.sample(core, rng.randint(10, 14)))
        if rng.random() < 0.5:
            cards |= set(engine)                 # the package comes as a whole
        cards |= set(rng.sample(staples, rng.randint(6, 10)))
        cards |= set(rng.sample(techs, rng.randint(1, 4)))
        event = i // 16
        d = start + timedelta(days=14 * event)
        for c in sorted(cards):
            rows.append({
                "deck_id": i + 1, "deck_key": f"syn-{i + 1}", "deck_name": f"{name} #{i + 1}", "source": "SYNTHETIC",
                "origin": "tournament", "results_verified": "true", "event_name": f"Synthetic Event {event}",
                "event_date": d.isoformat(), "event_tier": "regional", "placement": "", "placement_rank": "",
                "archetype_label": name, "format": "tcg", "banlist_date": "", "section": "main", "card_id": c,
                "card_name": f"Card {c}", "quantity": rng.choice([1, 2, 3]), "frame_type": "effect",
                "card_archetype": name if c >= 10_000 else "", "is_placeholder": "false", "is_legal": "true",
                "is_valid_partial": "true",
            })
    return rows


def write(path: str, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--decks", type=int, default=400)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    write(a.out, generate(a.decks, seed=a.seed))
    print(f"wrote {a.decks} SYNTHETIC decks to {a.out}")
