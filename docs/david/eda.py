# %% Data scope and integrity
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
root=next(x for x in [Path.cwd(),*Path.cwd().parents] if (x/'db/schema.sql').exists())
p=root/'data/exports/david_20261215'
out=root/'docs/david/figures'
out.mkdir(exist_ok=True)
df=pd.read_csv(p/'decks_export.csv',keep_default_na=False)
checks=pd.read_csv(p/'checks.csv')
assert not df.duplicated(['deck_id','card_id','section']).any()
assert df.quantity.between(1,3).all()
assert set(df.deck_id)==set(checks.deck_id)
assert df.groupby('deck_id').is_legal.nunique().max()==1
assert df.groupby('deck_id').is_legal.first().equals(checks.set_index('deck_id').is_legal.sort_index())
assert df.origin.eq('community').all()
assert df.source.nunique()==1
figures=[]
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=155,bbox_inches='tight',facecolor='white')
    figures.append(name)
    plt.close(fig)
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'font.size':10,'text.color':'#173456','axes.labelcolor':'#173456','axes.titleweight':'bold','axes.titlelocation':'left','axes.titlepad':13})
blue,green='#235799','#008474'
print(df.source.iloc[0],len(df),'rows,',len(checks),'decks')
# %% Missing values by field and unit
meta=df.drop_duplicates('deck_id')
fields=[]
for k in df:
    x=df if k in ['section','quantity','card_id','card_name','card_archetype','frame_type','is_placeholder'] else meta
    missing=x[k].astype(str).str.strip().eq('')
    fields.append([k,'entry' if x is df else 'deck',len(x),int(missing.sum()),round(100*missing.mean(),2)])
miss=pd.DataFrame(fields,columns=['field','unit','n','missing','percent'])
miss.to_csv(out/'missing.csv',index=False)
print(miss[miss.missing>0].to_string(index=False))
# %% Validation funnel and overlapping rejection reasons
flags=pd.DataFrame(dict(main=~checks.main_count.between(40,60),extra=checks.extra_count>15,side=checks.side_count>15,copies=checks.copy_violations>0,section=checks.section_violations>0))
assert (flags.any(axis=1)==~checks.is_legal).all()
print('Failures by rule',flags.sum().to_dict(),'multiple',int((flags.sum(axis=1)>1).sum()))
flags.assign(deck_id=checks.deck_id).loc[flags.any(axis=1)].to_csv(p/'rejections.csv',index=False)
valid=checks[checks.is_legal]
fig,ax=plt.subplots(1,2,figsize=(11,3.7),layout='constrained')
nums=[324,261,255,len(checks),len(valid)]
ax[0].barh(['Source*','First filter*','Second filter*','In database','Pass checks'],nums,color=['#a7bdd3']*3+[blue,green])
ax[0].invert_yaxis()
ax[0].bar_label(ax[0].containers[0],padding=4)
ax[0].set(xlim=(0,365),xlabel='Decks   ·   * team records before import',title='Community sample')
for j,(dat,col,title) in enumerate([(checks,blue,'Imported'),(valid,green,'Pass checks')]):
    v=dat.main_count.value_counts()
    ax[1].bar(v.index+(j-.5)*.39,v,width=.39,label=title,color=col)
ax[1].legend(frameon=False)
ax[1].set(xticks=range(40,61,4),xlabel='Cards including copies',ylabel='Decks',title='Main Deck size')
save(fig,'quality')
# %% Size, correlations and unusual observations
sizes=valid.set_index('deck_id')[['main_count','extra_count','side_count']].copy()
main=df[df.is_legal & df.section.eq('main') & ~df.is_placeholder]
sizes['unique_main']=main.groupby('deck_id').card_id.nunique()
sizes['repeat_slots']=sizes.main_count-sizes.unique_main
assert sizes.notna().all().all()
sizes.corr('spearman').round(3).to_csv(out/'spearman.csv')
q1,q3=sizes.quantile(.25),sizes.quantile(.75)
odd=(sizes<q1-1.5*(q3-q1))|(sizes>q3+1.5*(q3-q1))
sizes[odd.any(axis=1)].to_csv(p/'review_sizes.csv')
print(sizes.describe().round(2).to_string())
print('Outside 1.5 IQR fences',odd.sum().to_dict(),'review only')
print('40 cards',int((sizes.main_count==40).sum()),'placeholder rows',int(df.is_placeholder.sum()))
# %% Card usage, concentration and deck labels
def profile(data):
    x=data[data.is_legal & data.section.eq('main') & ~data.is_placeholder]
    counts=x.groupby('card_name').agg(decks=('deck_id','nunique'),slots=('quantity','sum')).sort_values(['decks','slots'],ascending=False)
    counts['share']=counts.decks/x.deck_id.nunique()
    counts['slot_share']=counts.slots/counts.slots.sum()
    def label(s):
        a=s[s!=''].value_counts()
        if a.empty: return 'Untagged'
        return 'Tie' if (a==a.iloc[0]).sum()>1 else a.index[0]
    labels=x.groupby('deck_id').card_archetype.apply(label).value_counts()
    return counts,labels
freq,labels=profile(df)
st=freq[freq.share>=.30]
print(len(freq),'distinct cards,',int((freq.decks==1).sum()),'singletons,',int(freq.slots.sum()),'slots')
print('Staples',len(st),int(st.slots.sum()),round(st.slot_share.sum(),4))
print(freq.head(10).round(3).to_string(),labels.head(10).to_string(),sep='\n')
freq.head(30).to_csv(out/'top30.csv')
labels.to_csv(out/'archetypes.csv')
fig,ax=plt.subplots(1,2,figsize=(11,4.1),layout='constrained')
ax[0].loglog(np.arange(1,len(freq)+1),freq.decks,color=blue,lw=2.4)
ax[0].axhline(.3*len(valid),ls='--',c=green,label='30% prevalence')
ax[0].legend(frameon=False)
ax[0].set(title='Most cards appear in few decks',xlabel='Card rank by deck count (log)',ylabel='Decks using the card (log)')
labels.head(10).sort_values().plot.barh(ax=ax[1],color=green)
ax[1].bar_label(ax[1].containers[0],padding=3)
ax[1].set(title='Most frequent inferred labels',xlabel='Decks · one vote per unique tagged card',ylabel='',xlim=(0,labels.max()*1.22))
save(fig,'distribution')
# %% Joint presence across decks
m=pd.crosstab(main.deck_id,main.card_name)[freq.head(30).index].clip(upper=1).astype('int64')
co=m.T@m
assert (np.diag(co)==freq.head(30).decks.values).all()
co.to_csv(out/'cooccurrence.csv')
fig,ax=plt.subplots(figsize=(11,9))
heat=ax.imshow(co,cmap='YlGnBu',vmin=0)
ax.set(xticks=range(30),xticklabels=co.columns,yticks=range(30),yticklabels=co.columns,title='Top 30 Main Deck cards   /   shared decks')
ax.tick_params(axis='x',rotation=90,labelsize=8)
ax.tick_params(axis='y',labelsize=8)
fig.colorbar(heat,ax=ax,shrink=.68,label='Decks containing both cards')
save(fig,'pairs')
i,j=np.unravel_index(np.triu(co.to_numpy(),1).argmax(),co.shape)
print(co.index[i],'+',co.index[j],int(co.iloc[i,j]))
# %% Tournament comparison only when a validated, dated export exists
future=p/'validated_tournaments.csv'
if future.exists():
    events=pd.read_csv(future,keep_default_na=False)
    assert events.origin.eq('tournament').all() and events.format.eq('tcg').all()
    assert events.is_legal.all() and events.banlist_date.ne('').all()
    dates=pd.to_datetime(events.drop_duplicates('deck_id').event_date,errors='raise')
    assert dates.notna().all()
    ef,el=profile(events)
    fig,ax=plt.subplots(3,1,figsize=(10,13),layout='constrained')
    dates.dt.to_period('M').value_counts().sort_index().plot.bar(ax=ax[0],color=blue,title='Validated decks per event month')
    for a,b,z,title in [(freq.share,ef.share,ax[1],'Card prevalence'),(labels/labels.sum(),el/el.sum(),ax[2],'Inferred archetype share')]:
        pair=pd.concat([a,b],axis=1,keys=['Community','TCG']).fillna(0)
        pair.loc[pair.max(axis=1).nlargest(10).index].plot.barh(ax=z,color=[blue,green],title=title)
    save(fig,'comparison')
else:
    print('No validated event sample. Monthly counts and a cross-period comparison cannot be estimated.')
