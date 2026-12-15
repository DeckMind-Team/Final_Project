"""Render the executed notebook and verify the local handoff. Run from the repo root."""
from pathlib import Path
import base64, contextlib, hashlib, io, json, re, sqlite3
import pandas as pd
from ml.preprocessing.decks import load_decks
from ml.preprocessing.splits import jaccard_groups, grouped_split
out=Path('docs/david')
p=Path('data/exports/david_20261215')
src=(out/'eda.py').read_text(encoding='utf8')
cells=[]
def cell(kind,body,**other):
    cells.append(dict(id='david-%02d'%len(cells),cell_type=kind,metadata={},source=body.splitlines(True),**other))
cell('markdown','# DeckMind · Data audit | 15 December 2026\n\nCommunity sample only. A passing deck meets the checks available in the database. Historical tournament legality is unknown. Run from this checkout with the private CSV export available.')
ns={}
for n,block in enumerate(src.split('# %% ')[1:],1):
    title,code=block.split('\n',1)
    cell('markdown','## '+title)
    start=len(ns.get('figures',[]))
    log=io.StringIO()
    with contextlib.redirect_stdout(log):
        exec(code,ns)
    outputs=[dict(output_type='stream',name='stdout',text=log.getvalue())]
    for name in ns['figures'][start:]:
        data=base64.b64encode((out/'figures'/(name+'.png')).read_bytes()).decode()
        outputs.append(dict(output_type='display_data',metadata={},data={'image/png':data,'text/plain':name}))
    code+='\nfrom IPython.display import Image, display\nfor name in figures[%d:]: display(Image(filename=str(out/(name+".png"))))'%start
    cell('code',code,execution_count=n,outputs=outputs)
cell('markdown','## Interpretation\n\nExtra Deck size and copy limits account for all 39 rejections. Two staples take 2.55% of Main Deck slots. A single occurrence is common, so a new deck can contain cards absent from training. Missing tags and tied labels limit archetype comparisons. These statistics describe the full community sample. Model features and popularity thresholds must be recomputed inside each training fold.')
nb=dict(cells=cells,nbformat=4,nbformat_minor=5,metadata={'kernelspec':dict(display_name='Python 3',language='python',name='python3')})
(out/'EDA_v2.ipynb').write_text(json.dumps(nb,indent=1),encoding='utf8')
decks=load_decks(str(p/'decks_export.csv'))
groups=jaccard_groups(decks)
assert len(decks)==206 and len(set(groups))==202
for seed in range(5):
    s=grouped_split(groups,seed=seed)
    a,b,c=[set(groups[ix]) for ix in [s.train,s.val,s.test]]
    assert not (a&b or b&c or a&c)
    assert sorted(s.train+s.val+s.test)==list(range(206))
pd.DataFrame({'deck_id':[d.deck_id for d in decks],'group':groups}).to_csv(p/'group_check.csv',index=False)
summary=(p/'hf_verified/results_table.md').read_text(encoding='utf8')
(out/'community_results.md').write_text('# Community evaluation · default parameters\n\nNo historical legality score. Seed-level means and paired deck-level comparisons use different aggregation. The repeated samples overlap.\n\n'+summary,encoding='utf8')
# A separate local database for checking history and joins, never a replacement for Neon.
path=p/'audit.sqlite'
if not path.exists():
    with sqlite3.connect(path) as db:
        for f in ['decks_export','cards_export','checks','issues','db_banlist','banlists']:
            pd.read_csv(p/(f+'.csv'),keep_default_na=False).to_sql(f,db,index=False)
        db.execute('CREATE UNIQUE INDEX entry ON banlists(format,effective_date,card_id)')
        db.execute('CREATE UNIQUE INDEX slot ON decks_export(deck_id,section,card_id)')
        db.execute('CREATE UNIQUE INDEX card ON cards_export(card_id)')
with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
    assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
    assert db.execute('select count(*), count(distinct effective_date) from banlists join cards_export using(card_id)').fetchone()==(2230,10)
    assert db.execute('select count(*) from decks_export join cards_export using(card_id)').fetchone()[0]==9904
(p/'SHA256.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(p).as_posix()+'\n' for f in sorted(p.rglob('*')) if f.is_file() and f.name!='SHA256.txt'),encoding='utf8')
print('Notebook, local database, 5 splits and checksums verified')
