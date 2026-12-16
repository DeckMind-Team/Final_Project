"""Read public evidence in memory only. Write private verdicts and aggregate counts."""
import csv,html,io,hashlib,subprocess,re,unicodedata,sys
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[2]/'data/exports/david_ycs_2025'
dest=out/'official_v2'
if dest.exists():raise FileExistsError(dest)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',t.casefold().replace('∞','infinity').replace('ø','0')))
def clean(t):
    return ' '.join(html.unescape(re.sub('<[^>]*>','',t)).split())
def sig(a):return tuple(tuple(sorted(s)) for s in a)
if not __debug__:raise ValueError('Run with assertions')
for line in (out/'SHA256.txt').read_text().splitlines():
    h,f=line.split()
    assert sha((out/f).read_bytes())==h
idx=read(out/'index.csv')
cards=defaultdict(lambda:[[],[],[]])
ids=defaultdict(set)
for r in read(out/'decks_export.csv'):
    k=norm(r['card_name'])
    ids[k].add(r['card_id'])
    cards[r['deck_id']][['main','extra','side'].index(r['section'])].extend([k]*int(r['quantity']))
assert len(idx)==len(cards)==364 and max(map(len,ids.values()))==1
sources=read(here/'coverage.csv')
def page(r):
    assert r['url'].startswith('https://yugiohblog.konami.com/2025/ycs/')
    code="fetch(process.argv[1],{signal:AbortSignal.timeout(30000)}).then(async r=>{if(!r.ok||new URL(r.url).hostname!='yugiohblog.konami.com')throw Error(r.status);process.stdout.write(await r.text())})"
    raw=subprocess.check_output(['node','-e',code,r['url']]).decode()
    return raw.split('itemprop="articleBody"')[1].split('>',1)[1].split('Previous post')[0]
def parse(s,event):
    bodies=[]
    lines=[clean(z) for z in re.split(r'<br\s*/?>|</p>|</div>|</h[1-5]>',s,flags=re.I) if clean(z)]
    last='';section=None
    for t in lines:
        if event=='YCS Anaheim' and re.match(r'^(?:1st Place|2nd Place|Top [48])',t,re.I):
            bodies.append([t,[[],[],[]],{}]);section=0
        h=re.match(r'^(Main|Extra|Side) Deck(?: Total)?\s*[:(–-]?\s*(\d+)',t,re.I)
        if h:
            section=['main','extra','side'].index(h[1].lower())
            if section==0:bodies.append([last,[[],[],[]],{}])
            if section in bodies[-1][2]:bodies[-1][2][section]=-1
            else:bodies[-1][2][section]=int(h[2])
        m=re.fullmatch(r'([123])\s+(.+)',t)
        if m and section is not None:bodies[-1][1][section].extend([norm(m[2])]*int(m[1]))
        if event!='YCS Orlando' or re.match(r'^\d+(st|nd|rd|th) Place',t):last=t
    return bodies
official=defaultdict(list)
pages=[r for r in sources if r['kind']=='list']
with ThreadPoolExecutor(2) as ex:
    for r,s in zip(pages,ex.map(page,pages)):
        e=r['event'];bodies=parse(s,e)
        assert len(bodies)==int(r['top']),e
        for head,parts,sizes in bodies:
            m=re.search(r'\b(\d+)(?:st|nd|rd|th) Place\b',head,re.I)
            top=re.match(r'Top ([48])',head)
            number=re.search(r'[–—-]\s*(\d+)$',head)
            label=('place '+m[1] if m else 'Top '+top[1] if top else 'number '+number[1] if number else 'unknown')
            valid=all(sizes.get(j)==len(parts[j]) for j in range(1 if e=='YCS Anaheim' else 0,3))
            owner=norm(re.split(r'[–—-]\s*\d+\s*$',head)[0]) if number else ''
            official[e].append((sig(parts),label,valid,owner))
        print(e,len(bodies),sum(v for _,_,v,_ in official[e]),flush=True)
if 'inspect' in sys.argv:
    for e in official:
        for parts,l,v,_ in official[e]:
            diff,r=min(((sum(sum((Counter(x)-Counter(y)).values())+sum((Counter(y)-Counter(x)).values()) for x,y in zip(cards[r['deck_id']],parts)),r) for r in idx if r['event_name']==e),key=lambda x:x[0])
            if 0<diff<8 or not v:print(e,l,v,diff,[list((Counter(x)-Counter(y)).elements())[:3] for x,y in zip(cards[r['deck_id']],parts)],[list((Counter(y)-Counter(x)).elements())[:3] for x,y in zip(cards[r['deck_id']],parts)])
    sys.exit()

csv.field_size_limit(8000000)
manifest={int(r['file'][:8]):r['sha256'] for r in read(here.parent/'extension/evidence/manifest.csv')}
def creator(i):
    wanted={int(r['record']):r for r in idx if int(r['shard'])==i}
    data=subprocess.check_output(['node',str(here.parent/'extension/fetch.mjs'),str(i)],timeout=100)
    assert sha(data)==manifest[i]
    found={}
    for n,row in enumerate(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))),1):
        if n not in wanted:continue
        desc=html.unescape(row['deck_description'])
        m=re.search(r'<p>Creator:\s*([^<]+)</p>',desc)
        if m:found[wanted[n]['deck_id']]=m[1].strip()
    return found
def roster(r):
    s=page(r)
    if r['kind']=='winner':
        return r,clean(s.split('</article>')[0].split('post-navigation')[0])[:320]
    names=[]
    for line in re.findall(r'<tr\b[^>]*>(.*?)</tr>',s,re.S|re.I):
        cells=[clean(x) for x in re.findall(r'<td\b[^>]*>(.*?)</td>',line,re.S|re.I)]
        if not cells or not cells[0].isdigit():continue
        if r['kind']=='final':
            if int(cells[0])<=32 and int(cells[0])==len(names)+1:names.append(cells[1])
        else:
            for j,item in enumerate(cells):
                if item.lower().strip('.')=='vs' and j+1<len(cells):
                    names.extend([cells[1],cells[j+1]])
    return r,names
rosters=defaultdict(dict)
winners={}
final={}
with ThreadPoolExecutor(3) as ex:
    for r,who in ex.map(roster,[s for s in sources if s['kind']!='list']):
        e=r['event'];n=int(r['top'])
        if r['kind']=='winner':
            winners[e]=who
        elif len(who)!=n or len(set(who))!=n or '' in who:
            print('incomplete',e,n,len(who),flush=True)
        elif r['kind']=='final':final[e]=who
        else:rosters[e][n]=set(who)
names={}
with ThreadPoolExecutor(2) as ex:
    for block in ex.map(creator,sorted(set(int(r['shard']) for r in idx))):names.update(block)
print('Creator field',len(names))

assert len(names)==364
def short(t):
    words=[norm(x) for x in t.split() if norm(x)]
    return (words[0],words[-1]) if len(words)>=2 and min(len(words[0]),len(words[-1]))>=3 else None
def match(t,roster):
    if not t:return ''
    if sum(norm(t)==norm(v) for v in roster)==1:return 'full'
    if short(t) and sum(short(t)==short(v) for v in roster)==1:return 'partial'
    return ''
def compatible(place,num):
    x=int(re.search(r'\d+',place)[0])
    if place.startswith('Top'):return x//2<num<=x
    return x==num
def distance(a,b):
    return sum(sum((Counter(x)-Counter(y)).values())+sum((Counter(y)-Counter(x)).values()) for x,y in zip(a,b))
def player(t):
    return norm(re.sub(r'(?<=\s)(ON|BC|QC|NC|DEU|PA|AB|NY)(?=\s)', '', t))
for e,table in final.items():
    assert len(set(map(player,table)))==32
pit='YCS Pittsburgh'
order={int(label.split()[1]):owner for _,label,_,owner in official[pit]}
assert len(set(order.values()))==len(order)==32
for size in (2,4,8):
    assert set(map(player,rosters[pit][size]))=={order[i] for i in range(1,size+1)}
def check(r):
    k=r['deck_id'];e=r['event_name'];place=r['placement']
    cut=int(re.search(r'\d+',place)[0]);t=names[k]
    stage=rosters[e];entry=sig(cards[k])
    matches=[(label,owner) for p,label,v,owner in official[e] if v and entry==p]
    reason='no_list_located'
    result='unknown';label='';rank='';signal=''
    if official[e]:
        dist,complete=min((distance(p,entry),v) for p,_,v,_ in official[e])
        reason='review_difference' if dist<=6 and complete else 'incomplete_source' if dist<=6 else 'no_match_in_publication'
    if len(matches)==1:
        reason='matched'
        label,owner=matches[0]
        kind,num=label.split();num=int(num)
        if kind=='place':
            rank=num
            result='confirmed' if compatible(place,num) else 'conflict'
        if kind=='Top':
            result='confirmed' if label==place else 'conflict'
        if kind=='number':
            result='number_consistent' if compatible(place,num) else 'number_differs'
            if e in final and owner==player(final[e][num-1]):
                rank=num
                result='confirmed' if compatible(place,num) else 'conflict'
            if e==pit and cut in (4,8) and place.startswith('Top') and compatible(place,num):
                result='confirmed'
            if (e==pit and num==1 and cut==1 and owner==norm('Aditya Shirish Dharap')
                    and re.search(r'Aditya Dharap used .*?win YCS Pittsburgh!',winners[e])):
                rank=1
                result='confirmed'
    elif len(matches)>1:reason='ambiguous'
    if e in final:
        key=match(t,final[e])
        if key=='full':
            pos=next(i for i,v in enumerate(final[e],1) if norm(v)==norm(t))
            signal='creator_final_agrees' if compatible(place,pos) else 'creator_final_differs'
        elif key:signal='possible_name'
    if not signal and cut==1 and e in winners and short(t):
        if re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',winners[e],re.I):signal='creator_winner'
    if not signal and cut in stage:
        method=match(t,stage[cut])
        if method=='full':
            signal='creator_reached_cut'
            if cut>=4 and cut//2 in stage and not match(t,stage[cut//2]):
                signal='creator_band_supported'
        elif method:signal='possible_name'
    if not signal and cut==1 and match(t,stage.get(2,[]))=='full':signal='creator_finalist'
    return dict(deck_id=k,event=e,reported=place,composition=reason,publication_label=label,
                exact_rank=rank,placement=result,indirect_evidence=signal or 'none',
                joint_verified=int(reason=='matched' and result=='confirmed'))
audit=[check(r) for r in idx]
assert len({r['deck_id'] for r in audit})==364
def write(file,rows):
    with (dest/file).open('x',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
summary=[]
for e in sorted(set(r['event'] for r in audit)):
    rows=[r for r in audit if r['event']==e]
    summary.append(dict(event=e,checked=len(rows),published_lists=len(official[e]),
        complete_lists=sum(v for _,_,v,_ in official[e]),matched=sum(r['composition']=='matched' for r in rows),
        both=sum(r['joint_verified'] for r in rows),exact=sum(bool(r['exact_rank']) for r in rows),
        numbered_only=sum(r['placement']=='number_consistent' for r in rows),
        review=sum(r['composition'] in ('review_difference','incomplete_source') for r in rows),
        creator_only=sum(r['indirect_evidence'].startswith('creator_') and not r['joint_verified'] for r in rows)))
for key in ['composition','placement','indirect_evidence']:print(key,Counter(r[key] for r in audit))
dest.mkdir()
write('official_audit.csv',audit)
write('joint_verified.csv',[r for r in audit if r['joint_verified']])
write('official_summary.csv',summary)
