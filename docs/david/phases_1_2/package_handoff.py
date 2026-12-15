"""Build private, role-specific archives and test the packaged ML inputs."""
from prepare import dest, src, root, read, sha
import csv
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from ml.preprocessing.decks import load_decks, load_banlists
from itertools import combinations

def jaccard_groups(decks):
    # Independent check of the ML grouping at the inclusive 0.70 threshold.
    labels = list(range(len(decks)))
    for i,j in combinations(range(len(decks)),2):
        a,b = decks[i].cards,decks[j].cards
        if labels[i]!=labels[j] and 10*len(a & b)>=7*len(a | b):
            labels = [labels[i] if k==labels[j] else k for k in labels]
    return labels

here = Path(__file__).parent
common = {n:(here/n).read_bytes() for n in ['events.csv','sources.csv','DATA_CARD.md']}
assert common['events.csv'] == (src/'events.csv').read_bytes()
pool = [r for r in read(root/'david_20261215/decks_export.csv') if r['is_legal']=='true']
assert all(r['origin']=='community' and r['is_placeholder']=='false' for r in pool)
assert sum(int(r['quantity']) for r in pool if r['section']=='main')==8745
buf = StringIO(newline='')
writer = csv.DictWriter(buf,fieldnames=list(pool[0]))
writer.writeheader()
writer.writerows(pool)
private = {n:(src/n).read_bytes() for n in ['test_100.csv','test_100_index.csv','test_groups.csv','banlists_reviewed.csv']}
private['community_206.csv'] = buf.getvalue().encode()
private['README.md'] = b"""# Internal evaluation only

Use load_decks on community_206.csv for grouped model selection. Freeze settings and refit on the full community pool. Load test_100.csv separately for final evaluation only. Never combine these files for a new split or reuse a model trained on the extended corpus. Do not train on test groups, index metadata or placements.

Load banlists_reviewed.csv with load_banlists. For each event select the latest effective date on or before play and check against events.csv. Do not apply current rules to the undated pool. Keep results_verified false. Use the project catalogue for release checks. Historical lists include delayed changes and a secondary-source Protos correction for October 2025. See docs/david/extension/research.md in the project.

Use test_groups.csv for grouped reporting. SHA256.txt covers each file except itself. Keep all rows internal.
"""
def pack(name, files):
    path = dest/name
    manifest = ''.join(f'{sha(b)}  {n}\n' for n,b in sorted(files.items())).encode()
    if not path.exists():
        with ZipFile(path,'x',ZIP_DEFLATED) as z:
            for n,b in files.items():
                z.writestr(n,b)
            z.writestr('SHA256.txt',manifest)
    with ZipFile(path) as z, TemporaryDirectory(dir=dest) as tmp:
        assert z.testzip() is None and sorted(z.namelist())==sorted([*files,'SHA256.txt'])
        assert z.read('SHA256.txt')==manifest
        for n,b in files.items():
            assert z.read(n)==b
        if 'community_206.csv' in files:
            def unpack(n):
                return z.extract(n,tmp)
            train = load_decks(unpack('community_206.csv'))
            test = load_decks(unpack('test_100.csv'))
            assert (len(train),len(test))==(206,100)
            assert len(load_banlists(unpack('banlists_reviewed.csv')))==10
            groups = jaccard_groups(train+test)
            assert not set(groups[:206]) & set(groups[206:])
            assert len(set(groups[206:]))==38
    print(name,sha(path.read_bytes()))
pack('Reut_private.zip',{**common,**private})
pack('Ziv_summary.zip',common)
