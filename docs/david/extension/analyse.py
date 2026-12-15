from collect import *
from expand import history,report
import pandas as pd,sqlite3
from ml.preprocessing.decks import load_decks,load_banlists
from ml.preprocessing.splits import jaccard_groups,grouped_split
from shutil import copyfile
history()
alias={int(k):int(v) for k,v in json.loads((OUT/'aliases.json').read_text()).items()}
rows=read('banlists.csv')
dates=sorted(set(r['effective_date'] for r in rows))
for d in dates[:6]:
    omega={alias.get(i,i):s for s,v in json.loads((OUT/(d+'.json')).read_text()).items() for i in v}
    ref={int(r['card_id']):r['status'] for r in rows if r['effective_date']==d}
    assert omega.keys()==ref.keys()
    delta={k for k in ref if ref[k]!=omega[k]}
    assert delta==({6728559} if d=='2025-10-27' else set())
    print(d,len(ref),len(delta))
    if delta:assert omega[6728559]=='forbidden'
for r in rows:
    if r['effective_date']=='2025-10-27' and r['card_id']=='6728559':r['status']='forbidden'
with (OUT/'banlists_reviewed.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
assert load_banlists(str(OUT/'banlists_reviewed.csv'))[3][1][6728559]==0
db=sqlite3.connect((OUT/'community.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
freq=Counter();pairs=[];seen=set();slot=0
for key,category,sections in db.execute('select hash,category,sections from sample'):
    m,e,s=json.loads(sections)
    assert 40<=len(m)<=60 and len(e)<=15 and len(s)<=15 and max(Counter(m+e+s).values())<=3
    freq.update(set(m));slot+=len(m);seen.add(tuple(m))
    pairs.append([category,len(m),len(e),len(s),len(set(m))])
df=pd.DataFrame(pairs,columns=['category','main','extra','side','unique_main'])
df['at40']=df.main.eq(40)
df.groupby('category').agg({'main':['size','mean','median'],'at40':'mean','extra':'mean','side':'mean','unique_main':'mean'}).round(4).to_csv(report/'categories.csv')
print('n,slot,unique mains,ids,oneoffs,40,top',len(df),slot,len(seen),len(freq),list(freq.values()).count(1),int(df.at40.sum()),freq.most_common(4))
print(df.corr(method='spearman',numeric_only=True).round(3))
decks=load_decks(str(OUT/'community_1500.csv')); groups=jaccard_groups(decks)
assert len(decks)==1500 and len(set(groups))==1326
for seed in range(5):
    s=grouped_split(groups,seed=seed)
    a,b,c=[set(groups[ix]) for ix in [s.train,s.val,s.test]]
    assert not(a&b or a&c or b&c)
h=pd.read_csv(OUT/'run/per_hidden.csv')
assert h.groupby(['seed','deck_id','card_id']).model.nunique().eq(5).all()
h['hit']=h['rank'].between(1,20)
z=h.groupby(['model',h.train_pop.eq(0)]).hit.agg(['size','sum','mean'])
print(z);z.to_csv(report/'cold.csv')
for f in ['results_table.md','summary.csv','significance.csv']:copyfile(OUT/'run'/f,report/f)
print('verified')
