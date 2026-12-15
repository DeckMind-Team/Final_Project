"""Compare published facts in memory. Keep only match flags for HF records."""
from screen import *
import subprocess,unicodedata
def canon(s):
    return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).lower().replace('∞','infinity'))
def sig(names):
    return tuple(tuple(sorted(x)) for x in names)
def hf(row):
    return sig([[canon(cards[c]['name']) for c in a] for a in row[-1]])
def published(url):
    data=subprocess.check_output(['node','-e',"fetch(process.argv[1]).then(async r=>{if(!r.ok)throw Error(r.status);process.stdout.write(await r.text())})",url],timeout=45).decode()
    lines=html.unescape(re.sub('<[^>]+>','',re.sub(r'(?i)<(?:br[^>]*|/p|/div|/h[12345])>','\n',data))).replace('\xa0',' ')
    decks=[];s=None
    for line in lines.splitlines():
        t=line.strip()
        h=re.match(r'^(Main|Side|Extra) Deck\s*[:(–-]?\s*(\d+)',t,re.I)
        if h:
            s=['main','extra','side'].index(h[1].lower())
            if s==0:decks.append([[],[],[]])
            continue
        m=re.fullmatch(r'([123])\s+(.+)',t)
        if m and s is not None:decks[-1][s].extend([canon(m[2])]*int(m[1]))
    return [sig(d) for d in decks]
if __name__=='__main__':
    urls={'YCS '+r['event']:r['deck_publication'] for r in csv.DictReader(open('docs/david/events.csv')) if r['weekend_start'].startswith('2026')}
    urls['YCS Montreal']='https://yugiohblog.konami.com/2026/ycs/2026-08-quebec/ycs-montreal-top-32-deck-lists/'
    flags={}
    for name,url in urls.items():
        official=published(url)
        rows=[r for r in pool() if r[:2]==[name,events[name]]]
        for r in rows:
            flags[name+r[3]]=hf(r) in official
        print(name,len(official),len(rows),sum(hf(r) in official for r in rows),sum(hf(r) in official and not violations(r) for r in rows),Counter(tuple(map(len,seq))[1:] for seq in official).most_common(4))
    with (folder/'matches.json').open('x') as f:json.dump(flags,f)
