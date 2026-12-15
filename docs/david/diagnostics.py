from pathlib import Path
from datetime import date, timedelta
import pandas as pd
import numpy as np
from ml.preprocessing.decks import Deck
from ml.preprocessing.splits import time_split

p=Path('data/exports/david_20261215/hf_verified')
df=pd.read_csv(p/'per_hidden.csv')
assert df.groupby(['seed','deck_id','card_id']).model.nunique().eq(5).all()
df['bucket']=np.select([df.train_pop.eq(0),df.train_pop.ge(.30)],['unseen','staple'],default='other_seen')
df['found']=df['rank'].between(1,20)
stats=df.groupby(['model','bucket']).found.agg(['size','sum','mean'])
stats.to_csv('docs/david/hidden_audit.csv')
print(stats)
# A controlled counterexample for the time-split review. No synthetic performance data.
test=[Deck(str(i),frozenset({i}),event_date=date(2025,1,1)+timedelta(days=i//2)) for i in range(20)]
groups=np.arange(20)
groups[-1]=groups[0]
sp=time_split(test,groups)
print('Newest training date',max(test[i].event_date for i in sp.train))
print('Earliest test date',min(test[i].event_date for i in sp.test))
print('Dates in both',set(test[i].event_date for i in sp.train)&set(test[i].event_date for i in sp.test))
