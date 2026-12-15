"""Private, resumable extraction of card IDs from an immutable community dataset."""
import csv, io, json, subprocess, hashlib, time, sys, gzip
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
BASE=Path('data/exports/david_20261215')
OUT=Path('data/exports/david_extension')
CATEGORIES={'Non-Meta Decks','Meta Decks','Fun/Casual Decks','Tournament Meta Decks'}
SECTIONS=['main','extra','side']
def read(name):
    with (BASE/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))
def normalize(r,cards,alias):
    sections=[]
    for key in SECTIONS:
        try:
            a=json.loads(r[key+'_deck'])
            if not isinstance(a,list) or any(not str(v).isdigit() for v in a):return 'bad_ids'
            ids=[int(v) for v in a]
        except (ValueError,TypeError,KeyError):return 'malformed'
        if (key=='main' and not 40<=len(ids)<=60) or (key!='main' and len(ids)>15):return 'size'
        ids=[i if i in cards else alias.get(i,i) for i in ids]
        if any(i not in cards for i in ids):return 'unknown'
        if any(cards[i]['is_placeholder']=='true' for i in ids):return 'placeholder'
        if key!='side' and any((cards[i]['is_extra_deck']=='true')!=(key=='extra') for i in ids):return 'section'
        sections.append(sorted(ids))
    if max(Counter(sum(sections,[])).values())>3:return 'copies'
    return sections
def shard(i):
    target=OUT/f'{i:02}.jsonl.gz'
    if target.exists():return
    for j in range(3):
        try:
            b=subprocess.check_output(['node',str(HERE/'fetch.mjs'),str(i)],timeout=110)
            rows=csv.DictReader(io.StringIO(b.decode('utf-8-sig')))
            assert {'format','main_deck','extra_deck','side_deck'}<=set(rows.fieldnames)
            break
        except Exception:
            if j==2:raise
            time.sleep(3*(j+1))
    counts=Counter()
    lines=[]
    for r in rows:
        counts['source']+=1
        if r['format'] not in CATEGORIES:counts['other_format']+=1;continue
        result=normalize(r,cards,alias)
        if isinstance(result,str):counts[result]+=1;continue
        lines.append(json.dumps([r['format'],result],separators=(',',':')))
    counts['passed']=len(lines)
    lines.insert(0,json.dumps([hashlib.sha256(b).hexdigest(),dict(counts)]))
    data=gzip.compress(('\n'.join(lines)+'\n').encode(),mtime=0)
    with target.open('xb') as f:f.write(data)
    print(i,counts['source'],counts['passed'],flush=True)
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    cards={int(r['card_id']):r for r in read('cards_export.csv')}
    alias={int(k):int(v) for k,v in json.loads((OUT/'aliases.json').read_text()).items()}
    csv.field_size_limit(8000000)
    with ThreadPoolExecutor(3) as pool:list(pool.map(shard,range(1,75)))
