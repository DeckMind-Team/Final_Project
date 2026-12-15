"""Recover only event facts from the pinned HF community corpus in memory."""
import sys,html,re,datetime as dt
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'extension'))
from collect import *
from expand import fingerprint
folder=Path('data/exports/david_plan_b')
evidence=Path('docs/david/plan_b')
manifest={int(r['file'][:8]):r['sha256'] for r in csv.DictReader((HERE/'evidence/manifest.csv').open())}
cards={int(r['card_id']):r for r in read('cards_export.csv')}
alias={int(k):int(v) for k,v in json.loads((OUT/'aliases.json').read_text()).items()}
def extract(i):
    dest=folder/f'{i}.json'
    if dest.exists():return
    for attempt in range(3):
        try:
            b=subprocess.check_output(['node',str(HERE/'fetch.mjs'),str(i)],timeout=110)
            assert hashlib.sha256(b).hexdigest()==manifest[i]
            break
        except Exception:
            if attempt==2:raise
            time.sleep(3)
    facts=[];counts=Counter()
    for n,r in enumerate(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))),1):
        if r['format']!='Tournament Meta Decks':continue
        counts['tag']+=1
        desc=html.unescape(r['deck_description'])
        m=re.search(r'<p>Tournament:\s*(YCS [^<]{1,60}?)\s+[–—-]\s+([A-Za-z]+ \d{1,2})(?:st|nd|rd|th)?[,]? (202[56])</p>',desc)
        t=re.search(r'<p>Placement:\s*((?:Top \d+)|(?:\d+(?:st|nd|rd|th) Place))</p>',desc)
        if not m or not t or 'Tournament Meta Decks (TCG)' not in desc:continue
        date=dt.datetime.strptime(m[2]+' '+m[3],'%B %d %Y').date().isoformat()
        if date>'2026-11-29':continue
        counts['dated_ycs']+=1
        parts=normalize(r,cards,alias)
        if isinstance(parts,str):counts[parts]+=1;continue
        facts.append([m[1],date,t[1],fingerprint(parts),i,n,parts])
    with dest.open('x') as f:json.dump([counts,facts],f)
def pool():
    return [row for i in range(1,75) for row in json.loads((folder/f'{i}.json').read_text())[1]]
if __name__=='__main__':
    csv.field_size_limit(8000000)
    folder.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(3) as workers:list(workers.map(extract,range(74,0,-1)))
    print(Counter((r[0],r[1]) for r in pool()))
