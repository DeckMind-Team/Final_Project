"""Freeze a private evaluation cohort before running any model on it."""
from verify import *
import shutil
import sqlite3
import zipfile
flags=json.loads((folder/'matches.json').read_text())
batch=folder/'holdout'
batch.mkdir(exist_ok=False)
sources={r['event']:(r['calendar'],r['deck_publication']) for r in csv.DictReader(open('docs/david/events.csv'))}
sources['Montreal']=('https://www.yugioh-card.com/en/events-item/2026-ycs-montreal/','https://yugiohblog.konami.com/2026/ycs/2026-08-quebec/ycs-montreal-top-32-deck-lists/')
selected=[];reserves=[];checks=[];summ=[]
def save(path,cols,values):
    with path.open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(cols.split(','));w.writerows(values)
for city in ['Columbus','Montreal','Houston','Orlando']:
    name='YCS '+city
    day=events[name]
    date=max(d for d in limits if d<=day)
    rows=[r for r in pool() if r[:2]==[name,day]]
    counts=Counter(r[3] for r in rows)
    valid=[]
    for r in rows:
        reasons=violations(r)
        if not flags[name+r[3]]:reasons.append(('composition_unconfirmed',))
        if counts[r[3]]>1:reasons.append(('repeated_composition',))
        if reasons:checks.append([city,r[4],r[5],json.dumps(reasons)])
        else:valid.append(r)
    valid.sort(key=lambda r:hashlib.sha256(('DeckMind-PlanB-20261215|'+r[3]).encode()).hexdigest())
    assert len(valid)>=25
    selected.extend(valid[:25]);reserves.extend(valid[25:])
    summ.append([name,day,date,len(rows),sum(flags[name+r[3]] for r in rows),sum(not violations(r) for r in rows),len(valid),25,len(valid)-25,*sources[city]])
assert len(selected)==100 and len(set(r[3] for r in selected+reserves))==100+len(reserves)
save(batch/'events.csv','event,event_date,banlist_date,hf_structural,publication_match,rule_release_pass,eligible,selected,reserve,calendar,publication',summ)
save(batch/'exclusions.csv','event,shard,record,flags',checks)
def emit(rows,filename):
    meta=[];flat=[]
    for name,day,place,key,i,n,parts in rows:
        date=max(d for d in limits if d<=day)
        uid='PB'+key[:16]
        meta.append([uid,name,day,place,date,*map(len,parts),i,n,key,sources[name[4:]][1]])
        for sec,a in zip(SECTIONS,parts):
            for cid,q in sorted(Counter(a).items()):
                c=cards[cid]
                flat.append([uid,'HF YCS composition checked','tournament',name,day,'ycs',place,'tcg',date,sec,cid,c['name'],q,c['archetype'],'false','true','false','test_only'])
    save(batch/(filename+'_index.csv'),'deck_id,event_name,event_date,placement,banlist_date,main,extra,side,shard,record,content_sha256,official_list',meta)
    save(batch/(filename+'.csv'),'deck_id,source,origin,event_name,event_date,event_tier,placement,format,banlist_date,section,card_id,card_name,quantity,card_archetype,is_placeholder,is_legal,results_verified,role',flat)
    print(filename,len(rows),len(flat),sum(r[12] for r in flat),Counter(r[3] for r in meta))
emit(selected,'test_100')
emit(reserves,'reserve')
mains=[set(r[-1][0]) for r in selected]
pairs=[(j,i) for j,a in enumerate(mains) for i,b in enumerate(mains[:j]) if sim(a,b)>=.7]
print('internal pairs',len(pairs))
for label,tr in [('original',old),('1500',new)]:
    direct=[(k,'PB'+selected[j][3][:16],sim(a,b)) for k,a in tr.items() for j,b in enumerate(mains) if sim(a,b)>=.70]
    print(label,'direct train',len(set(r[0] for r in direct)),'affected test',len(set(r[1] for r in direct)))
    save(batch/(label+'_overlaps.csv'),'train_id,test_id,jaccard',direct)
    if label=='original':assert not direct
# connected components over training and test, to handle indirect links too
from ml.preprocessing.splits import jaccard_groups
from ml.preprocessing.decks import load_decks
test=load_decks(str(batch/'test_100.csv'))
training=load_decks(str(OUT/'community_1500.csv'))
assert len(test)==100 and len(training)==1500
g=jaccard_groups(test+training)
ban=set(g[:100])
excluded={d.deck_id for d,x in zip(training,g[100:]) if x in ban}
print('test only groups',len(set(jaccard_groups(test))),'combined test groups',len(ban),'excluded training',len(excluded))
save(batch/'exclude_1500.csv','deck_id',[[x] for x in sorted(excluded)])
save(batch/'test_groups.csv','deck_id,test_jaccard_group',[[d.deck_id,int(x)] for d,x in zip(test,jaccard_groups(test))])
with (OUT/'community_1500.csv').open(encoding='utf8',newline='') as src,(batch/'training_screened.csv').open('x',encoding='utf8',newline='') as dest:
    reader=csv.DictReader(src);w=csv.DictWriter(dest,fieldnames=reader.fieldnames);w.writeheader()
    w.writerows(r for r in reader if r['deck_id'] not in excluded)
assert len(load_decks(str(batch/'training_screened.csv')))==1500-len(excluded)
shutil.copyfile(OUT/'banlists_reviewed.csv',batch/'banlists_reviewed.csv')
print(summ)
