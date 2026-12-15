"""Stage an authorised CSV privately. Never writes to the shared database."""
import sys, csv, hashlib, sqlite3, json, tempfile
from pathlib import Path
from datetime import date
from collections import Counter
from collect import OUT,read,normalize,SECTIONS
from expand import fingerprint

def stage(source,dest):
    folder=dest.resolve()
    if not folder.is_relative_to(OUT.resolve()) or folder==OUT.resolve():
        raise ValueError('Use a new subfolder of data/exports/david_extension')
    cards={int(r['card_id']):r for r in read('cards_export.csv')}
    aliases={int(k):int(v) for k,v in json.loads((OUT/'aliases.json').read_text()).items()}
    limits={}
    with (OUT/'banlists_reviewed.csv').open(newline='',encoding='utf8') as f:
        for r in csv.DictReader(f):
            limits.setdefault(r['effective_date'],{})[int(r['card_id'])]={'forbidden':0,'limited':1,'semi_limited':2}[r['status']]
    groups={}
    required={'source','permission_ref','deck_key','event_name','event_date','placement','format','region_checked','section_confirmed','section','card_id','quantity'}
    with source.open(encoding='utf-8-sig',newline='') as f:
        rr=csv.DictReader(f)
        if not required<=set(rr.fieldnames):raise ValueError('Missing '+str(required-set(rr.fieldnames)))
        for row in rr:
            if not all(row[k] and row[k].strip() for k in ('permission_ref','source','deck_key')):raise ValueError('Permission or source key missing')
            key=hashlib.sha256(json.dumps([row['source'],row['deck_key']]).encode()).hexdigest()
            groups.setdefault(key,[]).append({k:row[k] for k in required})
    if not groups:raise ValueError('Empty file')
    folder.mkdir(exist_ok=False)
    db=sqlite3.connect(folder/'review.sqlite')
    db.executescript('''
    CREATE TABLE batch(review_id TEXT PRIMARY KEY, source TEXT, permission_ref TEXT, event_name TEXT, event_date TEXT, placement TEXT, list_date TEXT, content TEXT UNIQUE);
    CREATE TABLE members(review_id TEXT REFERENCES batch, section TEXT, card_id INTEGER, quantity INTEGER CHECK(quantity BETWEEN 1 AND 3), PRIMARY KEY(review_id,section,card_id));
    CREATE TABLE issues(review_id TEXT, reason TEXT);
    ''')
    db.execute('PRAGMA foreign_keys=ON')
    totals=Counter()
    for key,rows in sorted(groups.items()):
        head=rows[0]
        try:
            for k in required-{'quantity','card_id','section'}:
                if not head[k] or len({r[k] for r in rows})!=1:raise ValueError('inconsistent_metadata')
            if head['format']!='tcg' or head['region_checked']!='yes' or head['section_confirmed']!='yes':raise ValueError('scope_or_confirmation')
            try:day=date.fromisoformat(head['event_date']).isoformat()
            except ValueError:raise ValueError('invalid_date')
            if not '2025-01-01'<=day<='2026-11-29':raise ValueError('window')
            rule=max(d for d in limits if d<=day)
            deck={k:[] for k in SECTIONS}
            for r in rows:
                if r['section'] not in deck or r['quantity'] not in ('1','2','3') or not r['card_id'].isdigit():raise ValueError('bad_row')
                deck[r['section']].extend([r['card_id']]*int(r['quantity']))
            result=normalize({k+'_deck':json.dumps(v) for k,v in deck.items()},cards,aliases)
            if isinstance(result,str):raise ValueError(result)
            for cid,n in Counter(sum(result,[])).items():
                release=cards[cid]['tcg_release_date']
                if not release or release>day:raise ValueError('check_release')
                if n>limits[rule].get(cid,3):raise ValueError('restriction')
            sig=fingerprint(result)
            if db.execute('SELECT 1 FROM batch WHERE content=?',(sig,)).fetchone():raise ValueError('duplicate')
            db.execute('INSERT INTO batch VALUES (?,?,?,?,?,?,?,?)',(key,head['source'],head['permission_ref'],head['event_name'],day,head['placement'],rule,sig))
            db.executemany('INSERT INTO members VALUES (?,?,?,?)',[(key,k,i,n) for k,ids in zip(SECTIONS,result) for i,n in Counter(ids).items()])
            totals['staged']+=1
        except ValueError as err:
            db.execute('INSERT INTO issues VALUES (?,?)',(key,str(err)))
            totals[str(err)]+=1
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    db.commit();db.close()
    (folder/'counts.json').write_text(json.dumps(totals,indent=2))
    return totals
if __name__=='__main__':print(stage(Path(sys.argv[1]),Path(sys.argv[2])))
