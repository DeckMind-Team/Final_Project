# %% Scope and integrity
from pathlib import Path
import hashlib, os, sys
import numpy as np
import pandas as pd
root=next(x for x in [Path.cwd(),*Path.cwd().parents] if (x/'db/schema.sql').exists())
data=root/'data/exports'
base=data/'david_20261215'
pb=data/'david_plan_b/holdout'
private=data/'david_phase_3'
out=root/'docs/david/phase_3'
libs=private/'libs'
if libs.exists(): sys.path.insert(0,str(libs))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'font.size':10,'text.color':'#163456','axes.titleweight':'bold','axes.titlepad':14,'axes.titlelocation':'left','axes.labelcolor':'#163456'})
blue,green='#35588b','#00816f'
def save(fig,name):
    path=out/(name+'.png')
    fig.savefig(path,dpi=145,bbox_inches='tight',facecolor='white')
    plt.close(fig)
    if 'capture' in globals(): capture(path)
    elif 'get_ipython' in globals():
        from IPython.display import display,Image
        display(Image(filename=str(path)))
def export(frame,key):
    frame.to_csv(out/(key+'.csv'),float_format='%.4f')
def read(p):return pd.read_csv(p,keep_default_na=False,dtype={'deck_id':str})
for line in (pb/'SHA256.txt').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256((pb/name).read_bytes()).hexdigest()==digest
raw=read(base/'decks_export.csv')
c=raw[raw.is_legal].copy()
y=read(pb/'test_100.csv')
events=read(pb/'events.csv').set_index('event')
assert raw.deck_id.nunique()==245 and c.deck_id.nunique()==206 and c.event_date.eq('').all()
assert y.role.eq('test_only').all() and not y.results_verified.any() and y.is_legal.all()
assert y.deck_id.nunique()==100 and y.quantity.sum()==7225 and len(y)==4281
assert not set(c.deck_id)&set(y.deck_id)
assert y.groupby('event_name').deck_id.nunique().eq(25).all()
for key in ['event_date','banlist_date']:
    assert y[key].eq(y.event_name.map(events[key])).all()
assert (events.hf_structural.sum(),events.eligible.sum(),events.selected.sum(),events.reserve.sum())==(127,109,100,9)
assert len(read(pb/'exclusions.csv'))==18
both=pd.concat([c,y],ignore_index=True)
assert not both.duplicated(['deck_id','section','card_id']).any()
assert both.quantity.between(1,3).all() and not both.is_placeholder.any()
assert both.groupby('card_id').card_name.nunique().max()==1 and both.groupby('card_name').card_id.nunique().max()==1
samples={'Community':c,'YCS':y,**{k:y[y.event_name==k] for k in events.index}}
print('Community 245 imported / 206 retained. YCS 127 structural / 109 eligible / 100 selected / 9 reserve.')
print(events[['event_date','hf_structural','publication_match','rule_release_pass','eligible','selected','reserve']].to_string())
print('Match and rule checks overlap. Community dates are unknown. YCS results are unverified.')
# %% Missing values, sizes, outliers and rank correlations
def sizes(d):
    z=d.groupby(['deck_id','section']).quantity.sum().unstack(fill_value=0)
    z['unique_main']=d[d.section=='main'].groupby('deck_id').size()
    z['repeat_slots']=z.main-z.unique_main
    assert z.main.between(40,60).all() and z[['extra','side']].le(15).all().all()
    return z
missing=[]; spread=[]; corr={}
for name,d in samples.items():
    for field in d:
        unit='entry' if field in ['section','quantity','frame_type','card_id','card_name','card_archetype','is_placeholder'] else 'deck'
        v=(d if unit=='entry' else d.drop_duplicates('deck_id'))[field]
        n=v.astype(str).str.strip().eq('').sum()
        missing.append([name,field,unit,len(v),n,100*n/len(v)])
    z=sizes(d)
    if name=='YCS':assert z.extra.eq(15).all() and z.side.eq(15).all()
    corr[name]=z.rank().corr()
    for key,v in z.items():
        a,b=v.quantile([.25,.75])
        odd=~v.between(a-1.5*(b-a),b+1.5*(b-a))
        spread.append([name,key,len(v),v.min(),a,v.median(),b,v.max(),v.mean(),odd.sum()])
mis=pd.DataFrame(missing,columns=['sample','field','unit','n','missing','pct']).set_index('sample')
dist=pd.DataFrame(spread,columns=['sample','measure','n','min','q1','median','q3','max','mean','outside_iqr_fences']).set_index('sample')
export(mis,'missing');export(dist,'sizes');export(pd.concat(corr,names=['sample','measure']),'spearman')
print(dist[dist.measure=='main'].round(2).to_string())
print(mis.loc[['Community','YCS']].query('missing>0').round(1).to_string())
print('Outliers are retained. Blank correlations indicate a constant field.')
# %% Card concentration and inferred archetypes
def infer(series):
    v=series[series!=''].value_counts()
    if v.empty:return 'Untagged'
    return 'Tie' if v.eq(v.max()).sum()>1 else v.index[0]
summary=[]; freq={}; labels={}; matrices={}
for name,d in samples.items():
    m=d[d.section=='main']
    mat=pd.crosstab(m.deck_id,m.card_name).clip(upper=1)
    matrices[name]=mat
    freq[name]=100*mat.mean()
    tags=m.groupby('deck_id').card_archetype.apply(infer)
    labels[name]=100*tags.value_counts(normalize=True)
    tagged=tags[~tags.isin(['Tie','Untagged'])]
    staple=freq[name][freq[name]>=30].index
    summary.append([name,len(mat),m.quantity.sum(),len(mat.columns),mat.sum().eq(1).sum(),len(staple),
        100*m[m.card_name.isin(staple)].quantity.sum()/m.quantity.sum(),100*m.card_archetype.eq('').mean(),
        len(tagged),tagged.nunique(),tagged.value_counts().idxmax() if len(tagged) else '-',tagged.value_counts().max() if len(tagged) else 0])
overview=pd.DataFrame(summary,columns=['sample','decks','main_slots','distinct','singletons','staples','staple_slot_pct','untagged_entry_pct','classified','labels','top_label','top_n']).set_index('sample')
print(overview.round(2).to_string())
export(overview,'summary')
def compare(values,key):
    a=pd.DataFrame(values).fillna(0)
    a['YCS_minus_community_pp']=a.YCS-a.Community
    a.index.name=key
    export(a,key)
    return a
cards=compare(freq,'card_pct')
arch=compare(labels,'label_pct')
shared=len(set(freq['Community'].index)&set(freq['YCS'].index))
print('Shared Main identities',shared,'of',len(cards),'in union. YCS-only',len(freq['YCS'])-shared)
print('Top YCS cards by prevalence (%)')
print(cards.nlargest(8,'YCS').round(1).to_string())
print(arch.nlargest(8,'YCS').round(1).to_string())
# %% Comparison across samples and events
fig,axes=plt.subplots(1,2,figsize=(14,5.7),layout='constrained')
for ax,tab,n,title in [(axes[0],cards,6,'Main cards present'),(axes[1],arch.drop(index=['Untagged','Tie'],errors='ignore'),5,'Inferred deck labels')]:
    pair=tab[['Community','YCS']]
    idx=pair.nlargest(n,'Community').index.union(pair.nlargest(n,'YCS').index)
    a=pair.loc[idx].sort_values('YCS')
    a.plot.barh(ax=ax,color=[blue,green],width=.78,legend=False)
    ax.set(title=title,ylabel='',xlabel='Share of decks (%)')
    ax.grid(axis='x',alpha=.16)
    ax.set_axisbelow(True)
fig.suptitle('Undated community (blue, 206) and 2026 YCS (green, 100)',weight='bold',fontsize=15)
save(fig,'comparison')
dates=pd.to_datetime(y.drop_duplicates('deck_id').event_date)
months=dates.dt.to_period('M').value_counts().reindex(pd.period_range(dates.min(),dates.max(),freq='M'),fill_value=0)
export(months.rename_axis('month').rename('selected_decks'),'months')
fig,ax=plt.subplots(1,2,figsize=(13,5),layout='constrained',gridspec_kw={'width_ratios':[1,1.6]})
ax[0].bar(months.index.strftime('%b'),months,color=green)
ax[0].set(title='Selected decks per month in 2026',ylabel='Decks',xlabel='Zero means no event sampled',ylim=(0,30))
a=cards.nlargest(10,'YCS')[events.index]
ax[1].imshow(a,cmap='GnBu',aspect='auto',vmin=0,vmax=100)
ax[1].set(yticks=range(len(a)),yticklabels=a.index,xticks=range(4),xticklabels=[n[4:] for n in events.index],title='Top YCS Main cards by event  ·  % of 25 decks')
for i,j in np.ndindex(a.shape):ax[1].text(j,i,f'{a.iloc[i,j]:.0f}',ha='center',va='center',color='white' if a.iloc[i,j]>65 else '#152b40')
save(fig,'events')
# %% Deck size, long tail and co-occurrence
fig,ax=plt.subplots(1,2,figsize=(12,4),layout='constrained')
for name,color,offset in [('Community',blue,-.19),('YCS',green,.19)]:
    z=100*sizes(samples[name]).main.value_counts(normalize=True)
    ax[0].bar(z.index+offset,z,width=.38,color=color,label=name)
    ax[1].loglog(np.arange(1,len(freq[name])+1),freq[name].sort_values(ascending=False),color=color,lw=2.2,label=name)
ax[0].set(title='Main Deck size',xticks=range(40,61,4),xlabel='Copies',ylabel='Decks (%)')
ax[1].set(title='Card prevalence by rank',xlabel='Rank (log)',ylabel='Decks using card (% · log)')
for a in ax:a.legend(frameon=False)
save(fig,'distribution')
for name in ['Community','YCS']:
    m=matrices[name][freq[name].nlargest(30).index].astype('int64')
    pairs=m.T@m
    assert np.array_equal(np.diag(pairs),m.sum())
    export(pairs,'pairs_'+name)
    fig,ax=plt.subplots(figsize=(10,9),layout='constrained')
    im=ax.imshow(100*pairs/len(m),vmin=0,vmax=100,cmap='GnBu')
    ax.set(xticks=range(30),yticks=range(30),title=name+'   /   Top 30 Main cards appearing together')
    ax.set_xticklabels(m.columns,rotation=90,fontsize=8)
    ax.set_yticklabels(m.columns,fontsize=8)
    fig.colorbar(im,ax=ax,shrink=.7,label='Share of decks (%)')
    save(fig,'pairs_'+name)
# %% Similarity sensitivity and three disputed restrictions
g=read(pb/'test_groups.csv').set_index('deck_id').test_jaccard_group
assert g.index.is_unique and set(g.index)==set(matrices['YCS'].index) and g.nunique()==38
weighted=100*matrices['YCS'].groupby(g).mean().mean()
diff=(weighted-freq['YCS']).sort_values(key=abs,ascending=False)
export(diff.rename('equal_group_minus_deck_pp'),'group_sensitivity')
print('Groups',g.nunique(),'largest',g.value_counts().max(),'decks. Largest changes under equal group weighting (pp)')
print(diff.head(5).round(2).to_string())
history=read(pb/'banlists_reviewed.csv')
live=read(base/'db_banlist.csv').set_index('card_id').status
latest=history[history.effective_date==history.effective_date.max()].set_index('card_id').status
delta=latest[~latest.eq(live.reindex(latest.index))]
assert set(delta.index)=={32061192,69272449,95454996} and set(live.index)<=set(latest.index)
assert not set(delta.index)&set(live.index)
audit=[]
for cid,status in delta.items():
    rows=history[history.card_id==cid].set_index('effective_date')
    for event,r in events.iterrows():
        state=rows.loc[r.banlist_date,'status']
        v=samples[event].query('card_id==@cid').groupby('deck_id').quantity.sum()
        limit={'limited':1,'forbidden':0}[state]
        assert v.le(limit).all()
        audit.append([event,cid,rows.card_name.iloc[0],r.banlist_date,state,len(v),v.sum(),int(v.gt(limit).sum())])
audit=pd.DataFrame(audit,columns=['event','card_id','card','list','status','decks','copies','violations']).set_index('event')
export(audit,'restrictions')
print(len(live),'shared rows vs',len(latest),'historical rows. Matched rule checks across all sections')
print(audit.groupby('card')[['decks','copies','violations']].sum().to_string())
assert y[y.card_id.isin(delta.index)].deck_id.nunique()==1
# %% Same-size check and changes within YCS
rng=np.random.default_rng(20261215)
mask=matrices['Community'].to_numpy(dtype=bool)
draws=[mask[rng.choice(len(mask),100,replace=False)].any(axis=0).sum() for _ in range(500)]
print('Distinct Main cards in 500 samples of 100 community decks, 5th / 50th / 95th percentiles')
print(np.percentile(draws,[5,50,95]),'compared with',len(freq['YCS']),'in YCS')
print('Subsampling describes sensitivity to unequal counts. These are not confidence limits.')
trend=arch.loc[['Elfnote','Kewl Tune','Angelechy'],events.index].T
fig,ax=plt.subplots(1,2,figsize=(12,4.3),layout='constrained')
trend.rename(index=lambda x:x[4:]).plot.bar(ax=ax[0],rot=0,color=[green,blue,'#cf8233'])
ax[0].set(title='Inferred labels across YCS events',ylabel='Decks (%)',xlabel='')
ax[0].legend(frameon=False,fontsize=9)
ax[1].hist(draws,bins=16,color=blue)
ax[1].axvline(len(freq['YCS']),color=green,lw=3)
ax[1].set(title='Card diversity at 100 decks per sample',xlabel='Distinct Main cards',ylabel='Community draws',xlim=(200,max(draws)+30))
ax[1].text(312,ax[1].get_ylim()[1]*.72,'YCS sample\n289 cards',color=green,weight='bold')
save(fig,'sensitivity')
