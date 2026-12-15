from screen import *
from ml.preprocessing.decks import load_decks,load_banlists
from ml.preprocessing.splits import jaccard_groups
from zipfile import ZipFile,ZIP_DEFLATED
from shutil import copyfile
batch=folder/'holdout'
test=load_decks(str(batch/'test_100.csv'))
train2=load_decks(str(batch/'training_screened.csv'))
assert (len(test),len(train2))==(100,1443)
assert len({x.event_date for x in test})==4
assert set(Counter(x.event_name for x in test).values())=={25}
g=jaccard_groups(test+train2)
assert not set(g[:100])&set(g[100:])
rules=load_banlists(str(batch/'banlists_reviewed.csv'))
with (batch/'test_100.csv').open(encoding='utf8') as f:
    rebuilt=defaultdict(lambda:[[],[],[]])
    for r in csv.DictReader(f):
        assert r['role']=='test_only' and r['results_verified']=='false'
        rebuilt[r['deck_id']][SECTIONS.index(r['section'])].extend([int(r['card_id'])]*int(r['quantity']))
with (batch/'test_100_index.csv').open(encoding='utf8') as f:
    for r in csv.DictReader(f):
        parts=list(map(sorted,rebuilt[r['deck_id']]))
        assert fingerprint(parts)==r['content_sha256']
        assert 40<=len(parts[0])<=60 and len(parts[1])==len(parts[2])==15
        assert not violations([r['event_name'],r['event_date'],None,None,None,None,parts])
assert len(rebuilt)==100
copyfile(evidence/'README.md',batch/'README.md')
copyfile(batch/'events.csv',evidence/'events.csv')
with (batch/'SHA256.txt').open('x') as f:
    for p in sorted(batch.iterdir()):
        if p.name!='SHA256.txt':print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name,file=f)
archive=folder/'Plan_B_private.zip'
with ZipFile(archive,'x',ZIP_DEFLATED) as z:
    for p in batch.iterdir():z.write(p,p.name)
with ZipFile(archive) as z:assert z.testzip() is None
print('Verified 100 decks, 4 dates, 1443 screened training decks, disjoint groups, ZIP integrity')
