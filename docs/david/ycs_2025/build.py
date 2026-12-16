"""Build a local-only, de-identified YCS 2025 candidate dataset from prior exports."""
import csv, json, sqlite3, hashlib, sys, re
from collections import Counter
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path.insert(0,str(root))
from ml.preprocessing.decks import load_decks,load_banlists
data=root/'data/exports'
out=data/'david_ycs_2025'
pb=data/'david_plan_b'
hold=pb/'holdout'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,header,rows):
    with (out/name).open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)
if not __debug__:raise RuntimeError('Assertions required')
for line in (hold/'SHA256.txt').read_text().splitlines():
    h,name=line.split()
    assert sha((hold/name).read_bytes())==h
catalog={int(r['card_id']):r for r in read(data/'david_20261215/cards_export.csv')}
calendar={r['event']:r for r in read(here/'calendar.csv')}
sections=['main','extra','side']
rules=[r for r in read(hold/'banlists_reviewed.csv') if r['effective_date']<'2026']
caps={(r['effective_date'],int(r['card_id'])):{'forbidden':0,'limited':1,'semi_limited':2}[r['status']] for r in rules}
dates=sorted(set(d for d,c in caps))
assert dates==['2024-12-09','2025-04-07','2025-09-15','2025-10-27']
def active(day):return max(x for x in dates if x<=day)
records=[]
for i in range(1,75):
    for r in json.loads((pb/f'{i}.json').read_text(encoding='utf8'))[1]:
        if r[1].startswith('2025-'):
            assert r[4]==i and calendar[r[0]]['event_date']==r[1]
            assert sha(json.dumps(r[-1],separators=(',',':')).encode())==r[3]
            records.append(r)
assert len(records)==514 and len({tuple(r[4:6]) for r in records})==514
def failures(r):
    event,day,place,h,i,n,parts=r
    assert len(parts)==3 and all(p==sorted(p) for p in parts)
    if not (40<=len(parts[0])<=60 and all(len(x)<=15 for x in parts[1:])):yield 'size'
    for j,p in enumerate(parts):
        for c in set(p):
            if c not in catalog or catalog[c]['is_placeholder']!='false':yield 'unknown'
            elif j<2 and (catalog[c]['is_extra_deck']=='true')!=(j==1):yield 'section'
    for c,q in Counter(sum(parts,[])).items():
        rel=catalog.get(c,{}).get('tcg_release_date')
        if not rel or rel>day:yield 'release'
        if q>caps.get((active(day),c),3):yield 'limit'
issues=[set(failures(r)) for r in records]
counts=Counter(r[3] for r,f in zip(records,issues) if not f)
for r,f in zip(records,issues):
    if not f and counts[r[3]]>1:f.add('duplicate')
test=read(hold/'test_100_index.csv')
lookup={(r[4],r[5]):r for i in range(1,75) for r in json.loads((pb/f'{i}.json').read_text(encoding='utf8'))[1]}
protected=[lookup[int(t['shard']),int(t['record'])] for t in test]
assert len(protected)==100 and all(r[3]==t['content_sha256']==sha(json.dumps(r[-1],separators=(',',':')).encode()) for r,t in zip(protected,test))
eligible=[i for i,f in enumerate(issues) if not f]
mains=[set(r[-1][0]) for r in protected+[records[i] for i in eligible]]
labels=list(range(len(mains)))
direct=set()
for i,a in enumerate(mains):
    for j,b in enumerate(mains[:i]):
        if 10*len(a&b)>=7*len(a|b):
            if j<100<=i:direct.add(i)
            if labels[i]!=labels[j]:labels=[labels[j] if x==labels[i] else x for x in labels]
groups={}
for k,i in enumerate(eligible,100):
    if labels[k] in labels[:100]:issues[i].add('direct' if k in direct else 'indirect')
    else:groups[i]=labels[k]
rows=[records[i] for i in groups]
assert len(rows)==len(set(r[3] for r in rows))>=300
assert not set(r[3] for r in rows)&set(r[3] for r in protected)
assert len(set(r[1] for r in rows))>=3
assert len(set(r[1] for r in sorted(rows,key=lambda r:r[1])[-int(.15*len(rows)):]))>=2
out.mkdir(exist_ok=True)
db=out/'private.sqlite'
if db.exists():raise FileExistsError('Existing release protected. Use a clean output folder.')
con=sqlite3.connect(db)
con.executescript("""
PRAGMA foreign_keys=ON;
CREATE TABLE data_sources(source TEXT PRIMARY KEY,url TEXT,scope TEXT);
CREATE TABLE ingestion_runs(source TEXT REFERENCES data_sources,screened INTEGER,accepted INTEGER,rejected INTEGER, CHECK(screened=accepted+rejected));
CREATE TABLE cards(card_id INTEGER PRIMARY KEY,is_extra_deck INTEGER,tcg_release_date TEXT);
CREATE TABLE banlists(banlist_id TEXT PRIMARY KEY);
CREATE TABLE banlist_entries(banlist_id TEXT REFERENCES banlists,card_id INTEGER REFERENCES cards,max_copies INTEGER,PRIMARY KEY(banlist_id,card_id));
CREATE TABLE tournaments(event_name TEXT PRIMARY KEY,event_date TEXT,banlist_id TEXT REFERENCES banlists,calendar TEXT,UNIQUE(event_name,event_date,banlist_id));
CREATE TABLE decks(deck_id TEXT PRIMARY KEY,event_name TEXT,event_date TEXT,banlist_id TEXT,placement TEXT,digest TEXT UNIQUE,shard INTEGER,record INTEGER,similarity_group INTEGER,FOREIGN KEY(event_name,event_date,banlist_id) REFERENCES tournaments(event_name,event_date,banlist_id));
CREATE TABLE deck_cards(deck_id TEXT REFERENCES decks,section TEXT,card_id INTEGER REFERENCES cards,quantity INTEGER CHECK(quantity BETWEEN 1 AND 3),PRIMARY KEY(deck_id,section,card_id));
CREATE TABLE data_quality_issues(shard INTEGER,record INTEGER,event_name TEXT,reason TEXT,PRIMARY KEY(shard,record,reason));
""")
con.execute("INSERT INTO data_sources VALUES('HF YCS 2025',?,'private review only')",('https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b',))
con.execute("INSERT INTO ingestion_runs VALUES('HF YCS 2025',?,?,?)",(len(records),len(rows),len(records)-len(rows)))
ids={c for d,c in caps}|{c for r in rows for p in r[-1] for c in p}
con.executemany('INSERT INTO cards VALUES(?,?,?)',[(c,catalog[c]['is_extra_deck']=='true',catalog[c]['tcg_release_date']) for c in sorted(ids)])
con.executemany('INSERT INTO banlists VALUES(?)',[(d,) for d in dates])
con.executemany('INSERT INTO banlist_entries VALUES(?,?,?)',[(d,c,q) for (d,c),q in caps.items()])
con.executemany('INSERT INTO tournaments VALUES(?,?,?,?)',[(e,v['event_date'],active(v['event_date']),v['calendar']) for e,v in calendar.items()])
for r,f in zip(records,issues):
    for reason in sorted(f):con.execute('INSERT INTO data_quality_issues VALUES(?,?,?,?)',(r[4],r[5],r[0],reason))
for i,group in groups.items():
    event,day,place,h,shard,n,parts=records[i]
    key='Y25'+h[:16]
    con.execute('INSERT INTO decks VALUES(?,?,?,?,?,?,?,?,?)',(key,event,day,active(day),place,h,shard,n,group))
    con.executemany('INSERT INTO deck_cards VALUES(?,?,?,?)',[(key,s,c,q) for s,p in zip(sections,parts) for c,q in sorted(Counter(p).items())])
schema=(root/'db/schema.sql').read_text(encoding='utf8')
for view in ['v_deck_summary','v_deck_legality']:
    sql=re.search('CREATE VIEW '+view+' AS[^;]+',schema)[0]
    con.execute(sql.replace('BOOL_OR(','MAX('))
assert con.execute('SELECT count(*) FROM v_deck_legality WHERE is_legal').fetchone()[0]==len(rows)
assert not con.execute('SELECT 1 FROM deck_cards JOIN cards USING(card_id) JOIN decks USING(deck_id) WHERE tcg_release_date IS NULL OR tcg_release_date>event_date').fetchall()
assert not con.execute('PRAGMA foreign_key_check').fetchall()
assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
con.commit()
def export():
    for k,e,d,b,p,s,c,q in con.execute('SELECT deck_id,event_name,event_date,banlist_id,placement,section,card_id,quantity FROM deck_cards JOIN decks USING(deck_id) ORDER BY 3,2,1,6,7'):
        yield k,'HF YCS 2025','tournament',e,d,'ycs',p,'tcg',b,s,c,catalog[c]['name'],q,catalog[c]['archetype'],'false','true','false','private_review'
write('decks_export.csv','deck_id source origin event_name event_date event_tier placement format banlist_date section card_id card_name quantity card_archetype is_placeholder is_legal results_verified role',export())
write('banlists.csv','format effective_date card_id card_name status',([r[k] for k in 'format effective_date card_id card_name status'.split()] for r in rules))
write('index.csv','deck_id event_name event_date banlist_date placement sha256 shard record similarity_group',con.execute('SELECT * FROM decks ORDER BY event_date,deck_id'))
loaded=load_decks(str(out/'decks_export.csv'))
assert len(loaded)==len(rows) and len(load_banlists(str(out/'banlists.csv')))==4
assert {d.deck_id:dict(d.quantities) for d in loaded}=={'Y25'+r[3][:16]:dict(Counter(r[-1][0])) for r in rows}
stats=[]
for e,v in calendar.items():
    fs=[f for f,r in zip(issues,records) if r[0]==e]
    stats.append([e,v['event_date'],active(v['event_date']),len(fs),*[sum(k in f for f in fs) for k in ['release','duplicate','direct','indirect']],fs.count(set())])
assert all(sum(s[4:])==s[3] for s in stats)
write('counts.csv','event day banlist screened release duplicate direct indirect retained',stats)
print('totals',list(map(sum,zip(*(s[3:] for s in stats)))),'groups',len(set(groups.values())),'rules',len(rules))
print(con.execute('SELECT count(*),sum(quantity) FROM deck_cards').fetchone())
print('dates',len(set(r[1] for r in rows)))
con.close()
with (out/'SHA256.txt').open('x') as f:
    for name in ['private.sqlite','decks_export.csv','index.csv','banlists.csv','counts.csv']:
        print(sha((out/name).read_bytes()),name,file=f)
