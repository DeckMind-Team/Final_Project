"""Build an allowlisted de-identified payload for the private evaluation schema."""
import csv, hashlib, json
from collections import defaultdict, Counter
from pathlib import Path

root = Path("data/exports")
src = root/"david_plan_b/holdout"
dest = root/"david_phases_1_2"
dest.mkdir(exist_ok=True)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
for line in (src/"SHA256.txt").read_text().splitlines():
    checksum,name=line.split(" ",1)
    assert sha((src/name).read_bytes())==checksum
events=read(src/"events.csv")
entries=read(src/"banlists_reviewed.csv")
meta=read(src/"test_100_index.csv")
members=read(src/"test_100.csv")
groups={r["deck_id"]:int(r["test_jaccard_group"]) for r in read(src/"test_groups.csv")}
issues=read(src/"exclusions.csv")
assert (len(events),len(entries),len(meta),len(members),len(issues))==(4,2230,100,4281,18)
assert sum(int(r['quantity']) for r in members)==7225
assert len(set(groups.values()))==38
catalog={int(r['card_id']):r for r in read(root/"david_20261215/cards_export.csv")}
ids={int(r['card_id']) for r in entries+members}
assert all(catalog[int(r['card_id'])]['name']==r['card_name'] for r in entries+members)
assert all(catalog[i]['is_placeholder']=='false' for i in ids)
cards=[dict(id=i,extra=catalog[i]['is_extra_deck']=='true',released=catalog[i]['tcg_release_date'] or None) for i in sorted(ids)]
dates=sorted(set(r['effective_date'] for r in entries))
assert len(dates)==10
ev={r['event']:r for r in events}
parts=defaultdict(lambda:[[],[],[]])
for r in members:
    assert r['role']=='test_only' and r['results_verified']=='false'
    parts[r['deck_id']][['main','extra','side'].index(r['section'])].extend([int(r['card_id'])]*int(r['quantity']))
decks=[]
for r in meta:
    k=r['deck_id']
    arrays=list(map(sorted,parts[k]))
    assert sha(json.dumps(arrays,separators=(',',':')).encode())==r['content_sha256']
    assert ev[r['event_name']]['event_date']==r['event_date']
    assert r['banlist_date']==max(x for x in dates if x<=r['event_date'])
    assert list(map(len,arrays))==[int(r[s]) for s in ('main','extra','side')]
    decks.append(dict(id=k,event=r['event_name'],placement=r['placement'],shard=int(r['shard']),record=int(r['record']),digest=r['content_sha256'],grp=groups[k]))
assert len({r['digest'] for r in decks})==100
assert set(Counter(r['event'] for r in decks).values())=={25}
payload=dict(cards=cards,events=events,decks=decks,dates=dates,
    entries=[dict(day=r['effective_date'],cid=int(r['card_id']),status=r['status']) for r in entries],
    members=[dict(id=r['deck_id'],cid=int(r['card_id']),section=r['section'],qty=int(r['quantity'])) for r in members],
    issues=[dict(event='YCS '+r['event'],shard=int(r['shard']),record=int(r['record']),reasons=sorted({x[0] for x in json.loads(r['flags'])})) for r in issues])
raw=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
path=dest/'input.json'
if path.exists():assert path.read_bytes()==raw
else:
    with path.open('xb') as f:f.write(raw)
print('verified',len(ids),'IDs',len(raw),'bytes',sha(raw))
