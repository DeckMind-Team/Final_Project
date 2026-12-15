from recover import *
from collections import defaultdict
import csv
events={'YCS Columbus':'2026-05-23','YCS Montreal':'2026-08-15','YCS Paris':'2026-09-19','YCS Houston':'2026-10-17','YCS Orlando':'2026-11-07','YCS Guayaquil':'2026-10-03'}
limits=defaultdict(dict)
with (OUT/'banlists_reviewed.csv').open(encoding='utf8') as f:
    for r in csv.DictReader(f):limits[r['effective_date']][int(r['card_id'])]={'forbidden':0,'limited':1,'semi_limited':2}[r['status']]
def train(file):
    data=defaultdict(set)
    with file.open(encoding='utf8') as f:
        for r in csv.DictReader(f):
            if r['section']=='main' and r['is_legal'].lower()=='true':data[r['deck_id']].add(int(r['card_id']))
    return data
old=train(BASE/'decks_export.csv')
new=train(OUT/'community_1500.csv')
def sim(a,b):
    inter=len(a&b)
    return inter/(len(a)+len(b)-inter)
def violations(r):
    name,day,place,key,i,n,parts=r
    d=max(t for t in limits if t<=day)
    reasons=[]
    for c,q in Counter(sum(parts,[])).items():
        rel=cards[c]['tcg_release_date']
        if not rel or rel>day:reasons.append(('release',cards[c]['name'],rel))
        if q>limits[d].get(c,3):reasons.append(('rule',cards[c]['name'],q))
    return reasons
if __name__=='__main__':
    for event,day in events.items():
        rows=[r for r in pool() if r[:2]==[event,day]]
        ok=[r for r in rows if not violations(r)]
        print(event,len(rows),len(ok),Counter(m for r in rows for m in violations(r)).most_common(5),Counter(r[2] for r in rows))
        x=[set(r[-1][0]) for r in ok]
        print('overlap',*[sum(any(sim(a,b)>=.70 for b in z.values()) for a in x) for z in (old,new)],'internal pairs',sum(sim(a,b)>=.70 for i,a in enumerate(x) for b in x[:i]))
