from collect import *
from collections import defaultdict
import sqlite3
report=HERE/'evidence'
report.mkdir(exist_ok=True)
def history():
    lists=defaultdict(dict)
    for r in read('banlists.csv'):lists[r['effective_date']][int(r['card_id'])]=r['status']
    with (report/'comparison.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['date','project','omega','matched','only_project','only_omega','different_status','source'])
        for d in sorted(lists)[:6]:
            a=lists[d]
            b={cid:s for s,ids in json.loads((OUT/(d+'.json')).read_text()).items() for cid in ids}
            w.writerow([d,len(a),len(b),len(a.items()&b.items()),sorted(a.keys()-b.keys()),sorted(b.keys()-a.keys()),sorted(i for i in a.keys()&b.keys() if a[i]!=b[i]),'https://omega.duelistsunite.org/banlist-timeline/'+d])
def fingerprint(parts):
    return hashlib.sha256(json.dumps(parts,separators=(',',':')).encode()).hexdigest()
def build():
    old=defaultdict(lambda:[[],[],[]])
    for r in read('decks_export.csv'):
        old[r['deck_id']][SECTIONS.index(r['section'])].extend([int(r['card_id'])]*int(r['quantity']))
    existing={fingerprint(list(map(sorted,v))) for v in old.values()}
    path=OUT/'community.sqlite'
    if path.exists():raise FileExistsError(path)
    c=sqlite3.connect(path)
    c.execute('CREATE TABLE sample(hash TEXT PRIMARY KEY, category TEXT, sections TEXT, shard INTEGER)')
    counts=Counter()
    with (report/'manifest.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['file','sha256','source','selected','pass','unique_added'])
        for n in range(1,75):
            with gzip.open(OUT/f'{n:02}.jsonl.gz','rt') as stream:
                sha,stats=json.loads(next(stream))
                counts.update(stats)
                start=c.total_changes
                for line in stream:
                    category,sections=json.loads(line)
                    key=fingerprint(sections)
                    if key in existing:
                        counts['original_overlap']+=1
                        continue
                    c.execute('INSERT OR IGNORE INTO sample VALUES (?,?,?,?)',(key,category,json.dumps(sections),n))
                w.writerow([f'{n:08}.csv',sha,stats['source'],stats['source']-stats.get('other_format',0),stats['passed'],c.total_changes-start])
    c.commit()
    counts['new']=c.total_changes
    counts['duplicate']=counts['passed']-counts['original_overlap']-counts['new']
    assert counts['source']==sum(counts[k] for k in ('other_format','malformed','bad_ids','size','unknown','section','placeholder','copies','passed'))
    print(counts)
    stats=dict(c.execute('SELECT category,count(*) FROM sample GROUP BY category'))
    print(stats)
    (report/'counts.json').write_text(json.dumps(dict(counts=counts,categories=stats),indent=2))
    cards={int(r['card_id']):r for r in read('cards_export.csv')}
    with (OUT/'community_1500.csv').open('x',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow('deck_id,source,origin,format,section,card_id,card_name,quantity,card_archetype,is_placeholder,is_legal,event_date,banlist_date'.split(','))
        for j,(key,raw) in enumerate(c.execute('SELECT hash,sections FROM sample ORDER BY hash LIMIT 1500')):
            for name,ids in zip(SECTIONS,json.loads(raw)):
                for i,q in Counter(ids).items():
                    w.writerow([key[:20],'HF structural sample','community','tcg',name,i,cards[i]['name'],q,cards[i]['archetype'],'false','true','',''])
    assert j==1499
    c.close()
if __name__=='__main__':build()
