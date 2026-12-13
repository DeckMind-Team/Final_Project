"""Load decks for the ML pipeline from the CSV that etl/loaders/export_decks.py writes.

One row per (deck, section, card). We keep the Main Deck as a set of unique card ids
(quantities are kept separately): the recommender suggests *which* cards to add, and a
hidden card counts as recovered whatever its copy count.

    from ml.preprocessing.decks import load_decks
    decks = load_decks("data/exports/decks_export.csv", legal_only=True)
"""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date


@dataclass
class Deck:
    deck_id: str
    cards: frozenset[int]                       # unique Main Deck card ids
    quantities: dict[int, int] = field(default_factory=dict)
    event_date: date | None = None
    event_name: str | None = None
    source: str | None = None
    archetype_label: str | None = None          # label given by the source, if any
    card_archetypes: dict[int, str] = field(default_factory=dict)  # card_id -> archetype name

    @property
    def dominant_archetype(self) -> str | None:
        """Most common card archetype among the deck's cards (None if no card has one)."""
        counts = Counter(a for a in self.card_archetypes.values() if a)
        return counts.most_common(1)[0][0] if counts else None


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def _truthy(value: str | None) -> bool | None:
    if value is None or value == "":
        return None
    return value.strip().lower() in {"t", "true", "1", "yes"}


def load_decks(
    path: str,
    section: str = "main",
    legal_only: bool = True,
    min_cards: int = 10,
    sources: set[str] | None = None,
    drop_placeholders: bool = True,
) -> list[Deck]:
    """Read the export CSV into Deck objects.

    legal_only   keep decks whose `is_legal` column is true (column missing -> keep all)
    min_cards    drop decks with fewer unique cards than this in `section`
    sources      keep only these `source` values (None = all)
    """
    rows: dict[str, list[dict]] = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows[row["deck_id"]].append(row)

    decks: list[Deck] = []
    for deck_id, deck_rows in rows.items():
        first = deck_rows[0]
        if sources is not None and first.get("source") not in sources:
            continue
        if legal_only and _truthy(first.get("is_legal")) is False:
            continue
        qty: dict[int, int] = defaultdict(int)
        arch: dict[int, str] = {}
        for r in deck_rows:
            if r.get("section", "main") != section:
                continue
            if drop_placeholders and _truthy(r.get("is_placeholder")):
                continue
            try:
                cid = int(r["card_id"])
            except (TypeError, ValueError):
                continue
            qty[cid] += int(r.get("quantity") or 1)
            if r.get("card_archetype"):
                arch[cid] = r["card_archetype"]
        if len(qty) < min_cards:
            continue
        decks.append(
            Deck(
                deck_id=str(deck_id),
                cards=frozenset(qty),
                quantities=dict(qty),
                event_date=_parse_date(first.get("event_date")),
                event_name=first.get("event_name") or None,
                source=first.get("source") or None,
                archetype_label=first.get("archetype_label") or None,
                card_archetypes=arch,
            )
        )
    decks.sort(key=lambda d: (d.event_date or date.min, d.deck_id))
    return decks


def load_banlists(path: str) -> list[tuple[date, dict[int, int]]]:
    """Read a ban-list history CSV (etl/templates/banlist_template.csv format:
    format,effective_date,card_id,card_name,status) into
    [(effective_date, {card_id: max_copies})] sorted by date. TCG rows only."""
    limit = {"forbidden": 0, "limited": 1, "semi_limited": 2, "semi-limited": 2}
    by_date: dict[date, dict[int, int]] = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if (row.get("format") or "tcg").lower() != "tcg":
                continue
            d = _parse_date(row.get("effective_date"))
            status = (row.get("status") or "").strip().lower()
            if d is None or status not in limit or not row.get("card_id"):
                continue
            by_date[d][int(row["card_id"])] = limit[status]
    return sorted(by_date.items())


def forbidden_at(banlists: list[tuple[date, dict[int, int]]], when: date | None) -> set[int]:
    """Cards forbidden under the list in force on `when` (latest list if `when` is None)."""
    if not banlists:
        return set()
    current = banlists[-1][1]
    if when is not None:
        in_force = [b for d, b in banlists if d <= when]
        current = in_force[-1] if in_force else banlists[0][1]
    return {cid for cid, n in current.items() if n == 0}
