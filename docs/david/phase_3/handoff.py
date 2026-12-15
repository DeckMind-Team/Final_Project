"""Verify the two internal handoffs. No network or message operations."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import csv,hashlib,json,io,re
from PIL import Image
out=Path(__file__).resolve().parent
root=out.parents[2]
store=root/'data/exports'
ziv=store/'david_phase_3/Ziv_phase3.zip'
reut=store/'david_phases_1_2/Reut_private.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(z):
    assert z.testzip() is None
    manifest={n:s for s,n in (line.split() for line in z.read('SHA256.txt').decode().splitlines())}
    assert len(z.namelist())==len(manifest)+1
    for n,s in manifest.items():assert sha(z.read(n))==s
with ZipFile(reut) as z:
    verify(z)
    assert z.read('test_100.csv')==(store/'david_plan_b/holdout/test_100.csv').read_bytes()
    assert z.read('banlists_reviewed.csv')==(store/'david_plan_b/holdout/banlists_reviewed.csv').read_bytes()
    for f,count in [('test_100.csv',100),('community_206.csv',206)]:
        rows=list(csv.DictReader(io.StringIO(z.read(f).decode())))
        assert len({x['deck_id'] for x in rows})==count
print('Reut verified',sha(reut.read_bytes()))
notebook=json.loads((out/'EDA_v2.ipynb').read_text(encoding='utf8'))
code=[c for c in notebook['cells'] if c['cell_type']=='code']
assert len(code)==7 and all(c['execution_count']==i for i,c in enumerate(code,1))
assert sum(o['output_type']=='display_data' for c in code for o in c['outputs'])==6
files={}
for n in ['FINDINGS.md','RULES.md','restrictions.csv','summary.csv','sizes.csv','missing.csv','spearman.csv','months.csv','comparison.png','events.png','distribution.png','pairs_YCS.png','pairs_Community.png','sensitivity.png','private_erd.png','private_dictionary.csv']:
    files[n]=(out/n).read_bytes()
files['FINDINGS.md']=files['FINDINGS.md'].replace(b'../phases_1_2/',b'')
for n in ['DATA_CARD.md','events.csv','sources.csv']:
    files[n]=(out.parent/'phases_1_2'/n).read_bytes()
files['core_dictionary.csv']=(out.parent/'dictionary.csv').read_bytes()
files['core_erd.png']=(out.parent/'extension/delivery/ERD.png').read_bytes()
files['README.md']=b"""# David | Data appendix | Internal use only

Start with [findings](FINDINGS.md). The shared core ERD and dictionary describe seven tables. The private ERD and dictionary cover nine separate tables and two views. PK denotes primary key, FK a reference, U1 and U2 jointly unique fields within one table. FK1 joins event name, date and rule key as a unit. Only selected columns appear in the private ERD. See [rule review](RULES.md) for the three shared restrictions.

Use comparison.png for the community versus YCS comparison. events.png covers event sampling. distribution.png covers Main size and the prevalence tail. sensitivity.png checks the effect of sample size. The pairs figures visualize co-occurrence. No deck rows are included.
"""
for n,b in files.items():
    if n.endswith('.png'):Image.open(io.BytesIO(b)).verify()
    if n.endswith('.md'):
        for target in re.findall(r'\]\(([^)]+)\)',b.decode()):
            assert target.startswith('https://') or target in files,target
    if n.endswith('.csv'):
        assert 'deck_id' not in b.decode('utf-8-sig').splitlines()[0]
    assert not re.search(rb'PB[0-9a-f]{16}',b)
for n,count in [('private_dictionary.csv',64),('core_dictionary.csv',82)]:
    assert len(list(csv.DictReader(io.StringIO(files[n].decode()))))==count
files['SHA256.txt']=''.join(f'{sha(b)}  {n}\n' for n,b in sorted(files.items())).encode()
if not ziv.exists():
    with ZipFile(ziv,'x',ZIP_DEFLATED) as z:
        for n,b in files.items():z.writestr(n,b)
with ZipFile(ziv) as z:
    verify(z)
    assert set(z.namelist())==set(files)
    for n,b in files.items():assert z.read(n)==b
print('Ziv verified',len(files),'files',sha(ziv.read_bytes()))
