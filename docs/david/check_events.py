from event_audit import chronological,review
from datetime import date,timedelta
from ml.preprocessing.decks import Deck
import pandas as pd
import tempfile,json
from pathlib import Path
decks=[Deck(str(i),frozenset({i}),event_date=date(2025,1,1)+timedelta(days=i//2)) for i in range(20)]
groups=list(range(20))
groups[-1]=0
parts=chronological(decks,groups)
assert parts['excluded']==[19] and len(parts['test'])==3
assert len(set(groups[i] for i in parts['train'])&set(groups[i] for i in parts['test']))==0
p=Path('data/exports/david_20261215')
c=pd.read_csv(p/'cards_export.csv',keep_default_na=False)
ids=c[(~c.is_extra_deck)&(~c.is_placeholder)&(c.tcg_release_date!='')&(c.tcg_release_date<'2024-01-01')&(~c.card_id.isin(pd.read_csv(p/'banlists.csv').card_id))].card_id.head(40)
fields=dict(event_name='Demo',event_date='2025-05-03',format='tcg',section='main',quantity=1,placement='Top 32',source='Test only',section_confirmed='yes',region_checked='yes')
rows=[dict(fields,card_id=i,deck_key=k) for k in 'abcdef' for i in ids]
rows[80]['card_id']=999999999
rows[120]['event_date']=''
rows[160]['quantity']=4
rows[200]['section']='extra'
with tempfile.TemporaryDirectory() as t:
    path=Path(t)
    pd.DataFrame(rows).to_csv(path/'input.csv',index=False)
    review(path/'input.csv',path/'output')
    result=json.loads((path/'output/review.json').read_text())
    assert result['provisional_pass']==1 and result['rejected_or_review']==5
    assert {'section','exact_duplicate','unmapped_card','event_date','malformed_id_or_quantity'}<=set(pd.read_csv(path/'output/issues.csv').issue)
print('Passed chronology and six synthetic intake cases')
