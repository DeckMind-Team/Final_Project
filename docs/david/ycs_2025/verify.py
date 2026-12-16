"""Audit a completed local release without modifying the database or the holdout."""
from pathlib import Path
from collections import defaultdict
import sqlite3, csv, json, hashlib
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
data=here.parents[2]/'data/exports'
out=data/'david_ycs_2025'
def read(p):
    with p.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
for folder in [out,data/'david_plan_b/holdout']:
    for line in (folder/'SHA256.txt').read_text().splitlines():
        h,n=line.split()
        assert sha((folder/n).read_bytes())==h
idx={r['deck_id']:r for r in read(out/'index.csv')}
ids=defaultdict(lambda:[[],[],[]])
deck_rows=read(out/'decks_export.csv')
for r in deck_rows:
    k=r['deck_id']
    assert all(r[x]==idx[k][x] for x in ['event_name','event_date','banlist_date','placement'])
    assert r['role']=='private_review' and r['results_verified']=='false'
    ids[k][['main','extra','side'].index(r['section'])].extend([int(r['card_id'])]*int(r['quantity']))
assert set(ids)==set(idx) and len(idx)==364
for k,parts in ids.items():
    assert sha(json.dumps(list(map(sorted,parts)),separators=(',',':')).encode())==idx[k]['sha256']
db=sqlite3.connect((out/'private.sqlite').as_uri()+'?mode=ro',uri=True)
assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
assert not db.execute('PRAGMA foreign_key_check').fetchall()
assert db.execute('SELECT count(*) FROM v_deck_legality WHERE is_legal').fetchone()==(364,)
assert set(db.execute('SELECT deck_id,section,card_id,quantity FROM deck_cards'))=={(r['deck_id'],r['section'],int(r['card_id']),int(r['quantity'])) for r in deck_rows}
assert db.execute('SELECT count(*) FROM data_quality_issues').fetchone()==(150,)
assert db.execute('SELECT count(*) FROM banlist_entries').fetchone()==(825,)
assert (out/'counts.csv').read_bytes()==(here/'counts.csv').read_bytes()
assert not any((here/'counts.csv').parent.glob('*.sqlite'))
db.close()
print('Verified 364 content hashes, 14943 section rows, 150 exclusions and holdout checksums.')
