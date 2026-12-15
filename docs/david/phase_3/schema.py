"""Independent appendix for the private schema. Field order follows Neon."""
import csv
from pathlib import Path
import sys
out=Path(__file__).resolve().parent
root=out.parents[2]
sys.path.insert(0,str(root/'data/exports/david_phase_3/libs'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
tables={}
def table(name,spec):
    tables[name]=[line.split(' ',3) for line in spec.strip().splitlines()]
table('data_sources',"""
source_id text PK Short key for HF, history or catalogue
url text - Provider or pinned export
scope text - Internal purpose
external_clearance boolean false External reuse has not been granted
""")
table('ingestion_runs',"""
run_id integer PK Load identifier
source_id text FK Source key in data_sources
imported_at timestamptz now Database ingestion timestamp
payload_sha256 char(64) - SHA-256 of the combined minimized payload
unit text - Unit of the four counters
fetched integer - Loaded plus rejected plus reserved
loaded integer - Units imported
rejected integer - Units excluded
reserve integer - Eligible units held back
""")
table('cards',"""
card_id integer PK Canonical passcode
is_extra_deck boolean - Extra Deck classification
tcg_release_date date nullable Catalogue release date where known
run_id integer FK Catalogue ingestion_runs key
""")
table('banlists',"""
banlist_id date PK Start of rule interval
format text tcg Game format
effective_date date generated Equal to banlist_id
run_id integer FK History ingestion_runs key
""")
table('banlist_entries',"""
banlist_id date PK/FK Rule version in banlists
card_id integer PK/FK Restricted card in cards
status text enum Forbidden, limited or semi_limited
max_copies integer generated Combined cap of zero, one or two respectively
""")
table('tournaments',"""
name text PK Event name unique in this sample
start_date date U1 Event start, not upload date
banlist_id date U1/FK Applicable banlists key at or before start
calendar text - Official event URL
publication text - Published list URL
run_id integer FK Event ingestion_runs key
""")
table('decks',"""
deck_id text PK Opaque deck code
event_name text FK1 Event name in tournaments
event_date date FK1 Matching tournament start
banlist_id date FK1 Matching event rule version
placement text - Reported placement band
content_hash char(64) unique SHA-256 of three sorted card arrays
near_duplicate_group integer - Connected component of Main ID Jaccard >= 0.70
shard integer U2 Source file ordinal
source_record integer U2 Record within file
run_id integer FK Deck ingestion_runs key
role text test_only Reserved for evaluation
results_verified boolean false Exact placing not independently confirmed
""")
table('deck_cards',"""
deck_id text PK/FK Parent decks key
card_id integer PK/FK Canonical cards key
section text PK Main, extra or side
quantity integer 1-3 Copies within section
""")
table('data_quality_issues',"""
run_id integer PK/FK Ingestion reference to ingestion_runs
event_name text FK Event reference to tournaments.name
shard integer PK Source file ordinal
source_record integer PK Excluded record within file
reasons jsonb nonempty Array of rejection categories
""")
summary="""deck_id text derived Grouped deck key
main_count bigint derived Main copies
extra_count bigint derived Extra copies
side_count bigint derived Side copies
"""
table('v_deck_summary',summary)
table('v_deck_legality',summary+"""copy_violations bigint derived Card identities over combined limit
section_violations bigint derived Card identities in wrong Main or Extra section
is_legal boolean derived Size, copy and section constraints satisfied
is_valid_partial boolean derived Same checks without Main minimum
""")
assert sum(map(len,tables.values()))==64
ddl=(out.parent/'phases_1_2/stage.sql').read_text()
with (out/'private_dictionary.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f)
    w.writerow(['object','field','type','rule','meaning'])
    for name,rows in tables.items():
        for field,kind,key,meaning in rows:
            if not name.startswith('v_'):
                assert field+' '+kind.replace('integer','int') in ddl.split('CREATE TABLE '+name+' (')[1].split(');')[0]
            w.writerow([name,field,kind,'PK/U1' if (name,field)==('tournaments','name') else key,meaning])
# Each edge points from parent to child. The run links are annotated inside nodes.
fig,ax=plt.subplots(figsize=(14,9))
ax.set(xlim=(0,15),ylim=(0,10));ax.axis('off')
navy='#143352'; teal='#00796d'
ax.text(.15,9.6,'Plan B   /   Private data model',fontsize=21,color=navy,weight='bold')
ax.text(.15,9.12,'david_plan_b_20261215     •     Arrows point to child rows. Every run_id references ingestion_runs.',color=navy,fontsize=11)
def node(col,row,name,lines):
    x=.15+col*5.1;y=6.5-row*2.55
    color=teal if row==0 else navy
    ax.add_patch(FancyBboxPatch((x,y),4.35,2,boxstyle='round,pad=0.03,rounding_size=0.10',fc='#f4f8fb',ec=color))
    ax.text(x+.16,y+1.58,name,weight='bold',fontsize=13,color=color)
    for i,s in enumerate(lines):ax.text(x+.16,y+1.1-.39*i,s,fontsize=10,color=navy)
def edge(x,y,a,b):
    ax.annotate('',xy=(a,b),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',lw=1.6,color=teal))
node(0,0,'data_sources',['PK  source_id','scope, external_clearance'])
node(1,0,'ingestion_runs',['PK  run_id     FK  source_id','payload_sha256, imported_at','fetched, loaded, rejected, reserve'])
node(2,0,'data_quality_issues',['PK  run_id, shard, source_record','FK  event_name, run_id','reasons'])
node(0,1,'banlist_entries',['PK / FK  banlist_id, card_id','status, max_copies'])
node(1,1,'banlists',['PK  banlist_id','effective_date, format, run_id'])
node(2,1,'tournaments',['PK  name     FK  banlist_id','start_date, run_id','calendar, publication'])
node(0,2,'cards',['PK  card_id','is_extra_deck, run_id','tcg_release_date'])
node(1,2,'deck_cards',['PK  deck_id, card_id, section','FK  deck_id, card_id','quantity'])
node(2,2,'decks',['PK  deck_id     FK  run_id','FK  event_name, event_date,','       banlist_id  (one composite key)'])
for a,b,y in [(4.54,5.22,7.5),(9.64,10.32,7.5),(5.22,4.54,4.95),(9.64,10.32,4.95),(4.54,5.22,2.4),(10.32,9.64,2.4)]:edge(a,y,b,y)
edge(2.3,3.44,2.3,3.91);edge(12.5,5.99,12.5,6.46);edge(12.5,3.91,12.5,3.44)
ax.text(.15,.78,'Derived views     v_deck_summary   →   v_deck_legality',color=teal,weight='bold',fontsize=12)
ax.text(.15,.34,'Selected fields shown. See private_dictionary.csv for all 64 fields and the project ERD for shared tables.',color=navy)
fig.savefig(out/'private_erd.png',dpi=155,bbox_inches='tight')
plt.close(fig)
