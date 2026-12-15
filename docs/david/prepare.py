"""Run from the repository root after export.mjs and history.mjs."""
from pathlib import Path
import hashlib, json, re, csv
import pandas as pd
from ml.preprocessing.decks import load_banlists
p=Path('data/exports/david_20261215')
out=Path('docs/david')
c=pd.read_csv(p/'cards_export.csv',keep_default_na=False)
ids={int(r.konami_id):r for r in c.itertuples() if r.konami_id}
assert len(ids)==sum(c.konami_id!='')
maps={}
for f in sorted((p/'history').glob('*.vector.json')):
    obj=json.loads(f.read_text())
    assert obj['date']==f.name[:10]
    maps[obj['date']]={int(k):v for k,v in obj['regulation'].items()}
assert [len(v) for v in maps.values()]==[196,207,208,214,216,226,225,256]
maps['2026-09-28']=maps['2026-09-21'].copy()
maps['2026-09-21'].update({11207:0,7714:0})
maps['2026-11-11']=maps['2026-10-19'].copy()
assert maps['2026-10-19'].pop(22743)==1
rows=[]
for date,v in sorted(maps.items()):
    for kid,n in sorted(v.items()):
        card=ids[kid]
        assert n in (0,1,2) and not card.is_placeholder
        rows.append(['tcg',date,card.card_id,card.name,['forbidden','limited','semi_limited'][n]])
hist=pd.DataFrame(rows,columns=['format','effective_date','card_id','card_name','status'])
assert not hist.duplicated(['effective_date','card_id']).any()
hist.to_csv(p/'banlists.csv',index=False)
check=load_banlists(p/'banlists.csv')
assert len(check)==10 and sum(len(v) for d,v in check)==len(hist)
assert check[6][1][17412721]==0 and 17412721 not in check[7][1]
assert 13203964 not in check[8][1] and check[9][1][13203964]==1
hist.groupby(['effective_date','status']).size().unstack(fill_value=0).to_csv(out/'history_counts.csv')
db=pd.read_csv(p/'db_banlist.csv')
diff=hist[hist.effective_date=='2026-11-11'].merge(db,on=['card_id','card_name'],how='outer',suffixes=('_archive','_db'))
diff=diff[diff.status_archive!=diff.status_db]
diff[['card_id','card_name','status_archive','status_db']].to_csv(out/'history_differences.csv',index=False)
print('history rows, differences',len(hist),len(diff))
print(diff[['card_name','status_archive','status_db']].head(10))
sql=Path('db/schema.sql').read_text(encoding='utf8')
tables='cards deck_cards decks tournaments banlists banlist_entries data_sources'.split()
sources=dict(cards='Card catalogue / load_cards',deck_cards='Deck CSV or YDK / load_decks',decks='Deck header / load_decks',tournaments='Event fields / load_decks',banlists='TCG snapshot / load_banlists',banlist_entries='TCG snapshot / load_banlists',data_sources='Project source register')
md=['# Database appendix · seven core tables','Generated from [schema.sql](../../db/schema.sql). The diagram shows keys and relationships within scope. Other foreign keys remain in the dictionary.','\n```mermaid'.replace('\\',''),'erDiagram']
table_rows=[]
for t in tables:
    block=sql.split('CREATE TABLE '+t+' (')[1].split('\n);')[0]
    fields=re.split(r',\s*\n(?=  \S)',block.strip())
    fields=[' '.join(x.split()) for x in fields]
    constraints=[x for x in fields if x.startswith(('PRIMARY KEY','UNIQUE','CHECK','FOREIGN KEY'))]
    md.append('    '+t+' {')
    for line in fields:
        if line in constraints: continue
        name,typ,*rest=' '.join(line.split()).split()
        rule=' '.join(rest)
        for constraint in constraints:
            if re.search(r'\b'+name+r'\b',constraint): rule+=' '+constraint
        comment=re.search(r'COMMENT ON COLUMN '+t+r'\.'+name+r"\s+IS '((?:''|[^'])*)';",sql)
        meaning=comment[1].replace("''","'") if comment else name.replace('_',' ')
        source=sources[t]
        if 'GENERATED' in rule or name in ('created_at','updated_at'): source='PostgreSQL · generated'
        elif name in ('terms_status','terms_reviewed_on','terms_notes','is_active'): source='Team review'
        elif name in ('banlist_id',) and t!='banlists': source='Format + event date lookup'
        elif name in ('owner_user_id','parent_deck_id','is_public','is_locked'): source='User action or DB default'
        elif name=='near_duplicate_group': source='Deduplication job (optional)'
        elif name=='content_hash': source='Loader · normalized content'
        table_rows.append([t,name,typ,meaning,rule.strip() or 'nullable',source])
        if 'PRIMARY KEY' in rule or 'REFERENCES' in rule or name in ('name','section','quantity','effective_date','event_date','status'):
            keys=', '.join(x for x,v in [('PK','PRIMARY KEY'),('FK','REFERENCES')] if v in rule)
            md.append(f'        {typ.split("(")[0]} {name} {keys}'.rstrip())
    md.append('    }')
md+=['    cards ||--o{ deck_cards : appears_in','    decks ||--o{ deck_cards : contains','    cards ||--o{ banlist_entries : restricted_by','    banlists ||--o{ banlist_entries : defines','    banlists |o--o{ tournaments : applies_to','    banlists |o--o{ decks : checks','    data_sources ||--o{ tournaments : supplies','    data_sources |o--o{ decks : supplies','    tournaments |o--o{ decks : hosts','    decks |o--o{ decks : parent','```'.replace('\\','')]
with (out/'dictionary.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['Table','Column','Type','Meaning','Constraints and defaults','Source'])
    w.writerows(table_rows)
for t in tables:
    md+=['','## '+t,'','Column | Type | Meaning | Constraints and defaults | Source','---|---|---|---|---']
    md+=[' | '.join(x.replace('|',r'\|') for x in row[1:]) for row in table_rows if row[0]==t]
(out/'database.md').write_text('\n'.join(md)+'\n',encoding='utf8')
print('dictionary',len(table_rows))
(p/'SHA256.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(p).as_posix()+'\n' for f in sorted(p.rglob('*')) if f.is_file() and f.name!='SHA256.txt'),encoding='utf8')
