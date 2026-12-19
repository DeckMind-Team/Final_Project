"""Read-only checks for David's interim review. No DB, DVC or training calls."""
import csv
import hashlib
import io
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
david = Path(__file__).resolve().parents[1]
root = david.parents[1]
exports = root / "data/exports"
eda = david / "phase_3"
holdout = exports / "david_plan_b/holdout"
team = root / "docs/reports/interim/sections"


def rows(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def text(p):
    return p.read_text(encoding="utf-8-sig")


schema = text(root / "db/schema.sql")
dictionary = rows(david / "dictionary.csv")
appendix = text(david / "database.md")
tables = {r["Table"] for r in dictionary}
assert len(tables) == 7 and len(dictionary) == 82
for table in sorted(tables):
    ddl = schema.split(f"CREATE TABLE {table} (")[1].split("\n);")[0]
    fields = {col: typ for col, typ in re.findall(
        r"^ +([a-z]\w*)\s+([a-z][\w(),\[\]]*)", ddl, re.M)}
    documented = {r["Column"]: r["Type"] for r in dictionary if r["Table"] == table}
    section = appendix.split(f"\n## {table}\n")[1].split("\n## ")[0]
    assert fields.keys() == documented.keys(), (table, fields.keys() ^ documented.keys())
    assert set(re.findall(r"^(\w+) \| ", section, re.M)) - {"Column"} == fields.keys()
    for col, typ in fields.items():
        assert documented[col].startswith(typ.rstrip(",")), (table, col, typ, documented[col])
    diagram = appendix.split(f"    {table} {{")[1].split("}")[0]
    for line in diagram.splitlines():
        if line.strip():
            assert line.split()[1] in fields
    for col, parent in re.findall(r"^ +(\w+) +[^\n]*?REFERENCES (\w+)\(", ddl, re.M):
        if parent in tables:
            assert re.search(rf"^ +{parent} \S+ {table} :", appendix, re.M), (parent, table)
print("B: 7 tables, 82 fields, diagram links")

files = re.findall(r"!\[.*?\]\((.*?\.png)\)", text(team / "appendices_ziv.md").split("## Appendix C")[1].split("## Appendix D")[0])
assert len(set(files)) == 6
for f in files:
    assert (team / f).resolve().parent == eda
    with Image.open(team / f) as img:
        img.verify()
for line in text(holdout / "SHA256.txt").splitlines():
    sha, name = line.split()
    assert hashlib.sha256((holdout / name).read_bytes()).hexdigest() == sha
community = rows(exports / "david_20261215/decks_export.csv")
checks = rows(exports / "david_20261215/checks.csv")
assert Counter((int(r["extra_count"]) > 15, int(r["copy_violations"]) > 0,
                r["is_legal"]) for r in checks) == {
    (False, False, "true"): 206, (True, False, "false"): 29, (False, True, "false"): 10}
catalogue = rows(exports / "david_20261215/cards_export.csv")
assert len(catalogue) == 14683 and sum(not r["tcg_release_date"] for r in catalogue) == 512
assert len({r["group"] for r in rows(exports / "david_20261215/group_check.csv")}) == 202
groups = Counter(r["test_jaccard_group"] for r in rows(holdout / "test_groups.csv"))
assert len(groups) == 38 and max(groups.values()) == 18
events = rows(holdout / "events.csv")
assert len(events) == 4 and all(int(r["selected"]) == 25 for r in events)
assert [sum(int(r[k]) for r in events) for k in ("hf_structural", "eligible", "reserve")] == [127,109,9]
audit = rows(david / "hidden_audit.csv")
assert len({r["model"] for r in audit}) == 5
for model in {r["model"] for r in audit}:
    buckets = [r for r in audit if r["model"] == model]
    assert sum(int(r["size"]) for r in buckets) == 682
    assert [(int(r["size"]), int(r["sum"])) for r in buckets if r["bucket"] == "unseen"] == [(230,0)]
assert len({r["deck_id"] for r in community}) == 245
community = [r for r in community if r["is_legal"].lower() in {"true", "t", "1"}]
assert not any(r["event_date"] for r in community)
test = rows(holdout / "test_100.csv")
assert len(test) == 4281 and sum(int(r["quantity"]) for r in test) == 7225
assert set(r["role"] for r in test) == {"test_only"}
sets = []
for sample, data, count in [("Community", community, 206), ("YCS", test, 100)]:
    decks = defaultdict(set)
    copies = Counter()
    for r in data:
        if r["section"] == "main":
            decks[r["card_name"]].add(r["deck_id"])
            copies[r["card_name"]] += int(r["quantity"])
    assert len(set.union(*decks.values())) == count
    summary = next(r for r in rows(eda / "summary.csv") if r["sample"] == sample)
    staple = {k for k,v in decks.items() if 10*len(v) >= 3*count}
    pct = 100 * sum(copies[k] for k in staple) / sum(copies.values())
    assert abs(pct - float(summary["staple_slot_pct"])) < 0.0001
    assert (count, sum(copies.values()), len(decks), len(staple)) == tuple(
        int(summary[k]) for k in ["decks", "main_slots", "distinct", "staples"])
    matrix = rows(eda / f"pairs_{sample}.csv")
    names = {r["card_name"] for r in matrix}
    assert len(matrix) == len(names) == 30
    assert min(len(decks[k]) for k in names) >= max(len(v) for k,v in decks.items() if k not in names)
    for r in matrix:
        assert all(int(r[k]) == len(decks[k] & decks[r["card_name"]]) for k in names)
    sets.append(set(decks))
assert len(sets[0] & sets[1]) == 34
assert len(sets[0] | sets[1]) == 2036 and len(sets[1] - sets[0]) == 255
print("C: six figures, both samples, 1,800 co-occurrences")
history = rows(holdout / "banlists_reviewed.csv")
assert len(history) == 2230 and len({r["effective_date"] for r in history}) == 10
latest = {r["card_id"]: r["status"] for r in history if r["effective_date"] == "2026-11-11"}
shared = {r["card_id"]: r["status"] for r in rows(exports / "david_20261215/db_banlist.csv")}
expected = {"32061192": "limited", "69272449": "limited", "95454996": "forbidden"}
assert len(shared) == 253 and len(latest) == 256 and shared | expected == latest
observed = Counter()
for r in test:
    if r["card_id"] in expected:
        observed[r["card_id"]] += int(r["quantity"])
        assert r["event_name"] == "YCS Columbus"
assert observed == {"32061192": 1, "69272449": 1}
summary = rows(david / "ycs_2025/official_summary.csv")
assert len(summary) == 16 and [sum(int(r[k]) for r in summary) for k in
                               ("checked", "matched", "both", "exact")] == [364, 68, 53, 47]
print("Rules and tournament audit totals checked")
for file, count in [("david_phase_3/Ziv_phase3.zip", 23), ("david_phases_1_2/Ziv_summary.zip", 4)]:
    path = exports / file
    with ZipFile(path) as z:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist()) == count
        manifest = {n: h for h,n in (line.split() for line in z.read("SHA256.txt").decode().splitlines())}
        assert set(z.namelist()) == set(manifest) | {"SHA256.txt"}
        for n, sha in manifest.items():
            b = z.read(n)
            assert hashlib.sha256(b).hexdigest() == sha
            assert not re.search(rb"PB[0-9a-f]{16}", b)
            if n.endswith(".csv"):
                header = next(csv.reader(io.StringIO(b.decode("utf-8-sig"))))
                assert not set(header) & {"deck_id", "player_name", "email", "password_hash", "username"}
            if n.endswith(".md"):
                assert all(x.startswith("https://") or x in manifest for x in re.findall(r"\]\(([^)]+)\)",b.decode()))
            if n == "README.md":
                continue
            source = {"core_dictionary.csv": david/"dictionary.csv",
                      "core_erd.png": david/"extension/delivery/ERD.png"}.get(n, eda/n)
            if not source.exists():
                source = david/"phases_1_2"/n
            original = source.read_bytes()
            if n == "FINDINGS.md":
                original = original.replace(b"../phases_1_2/", b"")
            if not n.endswith(".png"):
                original, b = (v.replace(b"\r\n", b"\n") for v in (original,b))
            assert b == original, n
    print(path.name, count, hashlib.sha256(path.read_bytes()).hexdigest())
tracked = subprocess.check_output(["git","ls-files","--","data/exports"], cwd=root, text=True)
assert all(Path(p).name in {".gitignore",".gitkeep","README.md"} for p in tracked.splitlines())
print("Git export tree: metadata only. No remote storage inspected.")
