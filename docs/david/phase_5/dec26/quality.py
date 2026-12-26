"""Local validation only. Never prints individual records."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from itertools import combinations

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "data/exports"


def read(path):
    with (DATA/path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def validate(rows, rule_file, required_role):
    cards = {r["card_id"]:r for r in read("david_20261215/cards_export.csv")}
    caps = defaultdict(dict)
    for r in read(rule_file):
        caps[r["effective_date"]][r["card_id"]] = dict(forbidden=0, limited=1, semi_limited=2)[r["status"]]
    decks = defaultdict(list)
    for row in rows:
        decks[row["deck_id"]].append(row)
    errors = Counter()
    signatures, mains = set(), []
    for deck, members in decks.items():
        flags = set()
        sections, amounts, seen, main = Counter(), Counter(), set(), set()
        day = members[0]["event_date"]
        version = max((v for v in caps if v <= day),default=None)
        if not deck or not version:
            flags.add("key/date")
        for r in members:
            cid, part, n = r["card_id"],r["section"],int(r["quantity"])
            if r["event_date"] != day or r["banlist_date"] != version or r["role"] != required_role:
                flags.add("metadata")
            if (cid,part) in seen or n not in (1,2,3):
                flags.add("duplicate row or invalid count")
            seen.add((cid,part))
            sections[part] += n
            amounts[cid] += n
            if part == "main":
                main.add(cid)
            card = cards.get(cid)
            if not card or card["is_placeholder"] != "false":
                flags.add("mapping")
                continue
            if not card["tcg_release_date"] or card["tcg_release_date"] > day:
                flags.add("release")
            if part not in ("main","side","extra") or (
                    part != "side" and (part=="extra") != (card["is_extra_deck"]=="true")):
                flags.add("section")
        if not 40 <= sections["main"] <= 60 or max(sections["side"],sections["extra"]) > 15:
            flags.add("size")
        if any(n > caps[version].get(cid,3) for cid,n in amounts.items()):
            flags.add("limits")
        sig = tuple(sorted((r["section"],r["card_id"],int(r["quantity"])) for r in members))
        if sig in signatures:
            flags.add("duplicate composition")
        signatures.add(sig)
        errors.update(flags)
        mains.append(main)
    return errors, mains


def compare(left,right=None):
    pairs = combinations(left,2) if right is None else ((a,b) for a in left for b in right)
    hits, peak = 0, 0
    for a,b in pairs:
        j = len(a & b)/max(1,len(a | b))
        hits += j >= .70
        peak = max(peak,j)
    return hits,round(peak,5)


if __name__ == "__main__":
    hold = "david_plan_b/holdout/"
    rules = hold+"banlists_reviewed.csv"
    candidates = read("david_ycs_2025/decks_export.csv")
    tests = read(hold+"test_100.csv")
    dates = {r["composition_id"]:r["day"] for r in read("david_2026_research/audit.csv")}
    versions = sorted({r["effective_date"] for r in read(rules)})
    research = read("david_2026_research/deck_cards.csv")
    for r in research:
        day = dates[r["composition_id"]]
        r.update(deck_id=r["composition_id"],event_date=day,role="research",
                 banlist_date=max(v for v in versions if v<=day))
    pools = []
    failed = False
    for rows,role,n in [(candidates,"private_review",364),(tests,"test_only",100),(research,"research",717)]:
        errors,mains = validate(rows,rules,role)
        print(role,len(mains),len(rows),dict(errors),"within",compare(mains))
        failed |= bool(errors) or len(mains)!=n
        for label,pool in pools:
            hits,peak = compare(pool,mains)
            print(label,role,hits,peak)
            failed |= hits>0
        pools.append((role,mains))
    raise SystemExit(int(failed))
