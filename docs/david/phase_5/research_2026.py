"""2026 tournament research. From repository root: python -B docs/david/phase_5/research_2026.py
Requires the private audit inputs, Python 3.10+, Node and network access.
No row-level data written. Only event statistics are printed.
"""
if not __debug__:
    raise RuntimeError('Checks require enabled assertions')
import csv, json, hashlib
from pathlib import Path
from collections import Counter, defaultdict
data = Path('data/exports')
pb = data / 'david_plan_b'
hold = pb / 'holdout'



def read(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
import subprocess, io, sys, re, html, datetime
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'docs/david/extension')
from collect import normalize
csv.field_size_limit(8000000)
cat = {int(r['card_id']): r for r in read(data / 'david_20261215/cards_export.csv')}
alias = {int(k): int(v) for k, v in json.loads((data / 'david_extension/aliases.json').read_text()).items()}
manifest = {int(r['file'][:8]): r['sha256'] for r in read(Path('docs/david/extension/evidence/manifest.csv'))}



def fetch(i):
    b = subprocess.check_output(['node', 'docs/david/extension/fetch.mjs', str(i)], timeout=110)
    assert hashlib.sha256(b).hexdigest() == manifest[i]
    rows = []
    for r in csv.DictReader(io.StringIO(b.decode('utf-8-sig'))):
        if r['format'] != 'Tournament Meta Decks':
            continue
        d = html.unescape(r['deck_description'])
        if 'Tournament Meta Decks (TCG)' not in d:
            continue
        m = re.search('<p>Tournament:\\s*([^<]{1,140}?)\\s+[–—-]\\s+([A-Za-z]+ \\d{1,2})(?:st|nd|rd|th)?[,]? (2026)</p>', d)
        t = re.search('<p>Placement:\\s*((?:Top \\d+)|(?:\\d+(?:st|nd|rd|th) Place))</p>', d)
        if not m or not t:
            continue
        date = datetime.datetime.strptime(m[2] + ' ' + m[3], '%B %d %Y').date().isoformat()
        if not (m[1].endswith(' WCQ Regional') and (not re.search('Genesys|Team |Edison|Speed Duel', m[1], re.I))):
            if re.fullmatch('(?:300th )?YCS [\\w .-]+|(?:European|Oceanic|North America|Central America|South America) WCQ 2026|[\\w .-]+ National Championship 2026|North and Latin America Remote Duel YCS', m[1]) is None or 'Regional' in m[1] or 'Genesys' in m[1]:
                continue
        parts = normalize(r, cat, alias)
        rows.append((m[1], date, parts, t[1]))
    return rows

with ThreadPoolExecutor(2) as pool:
    rows = sum(pool.map(fetch, range(68, 75)), [])

caps = defaultdict(dict)
for r in read(hold / 'banlists_reviewed.csv'):
    caps[r['effective_date']][int(r['card_id'])] = {'forbidden': 0, 'limited': 1, 'semi_limited': 2}[r['status']]



def check(d, p):
    if isinstance(p, str):
        return False
    rules = caps[max((x for x in caps if x <= d))]
    return all((cat[i]['tcg_release_date'] and cat[i]['tcg_release_date'] <= d and (n <= rules.get(i, 3)) for i, n in Counter(sum(p, [])).items()))



def key(p):
    return hashlib.sha256(json.dumps(p, separators=(',', ':')).encode()).hexdigest()
import unicodedata



def canon(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFKD', s).lower().replace('∞', 'infinity'))



def sig(parts):
    return tuple((tuple(sorted(g)) for g in parts))



def publication():
    url = 'https://yugiohblog.konami.com/2026/ycs/north-latin-america-rdycs-2026-advanced-main-event-top-32-deck-lists/'
    raw = subprocess.check_output(['node', '-e', 'fetch(process.argv[1]).then(async r=>{if(!r.ok)throw Error(r.status);process.stdout.write(await r.text())})', url], timeout=45).decode()
    lines = html.unescape(re.sub('<[^>]+>', '', re.sub('(?i)<(?:br[^>]*|/p|/div|/h[12345])>', '\\n', raw))).replace('\xa0', ' ')
    decks = []
    s = None
    for line in lines.splitlines():
        t = line.strip()
        h = re.match('^(Main|Side|Extra) Deck\\s*[:(–-]?\\s*(\\d+)', t, re.I)
        if h:
            s = ['main', 'extra', 'side'].index(h[1].lower())
            if s == 0:
                decks.append([[], [], []])
            continue
        m = re.fullmatch('([123])\\s+(.+)', t)
        if m and s is not None:
            decks[-1][s].extend([canon(m[2])] * int(m[1]))
    return {sig(x) for x in decks}

official = publication()
assert len(official) == 32

protected = {t['content_sha256'] for t in read(hold / 'test_100_index.csv') + read(hold / 'reserve_index.csv')} | {t['sha256'] for t in read(data / 'david_ycs_2025/index.csv')}
assert len(protected) == 473

roots = [set(r[-1][0]) for i in range(1, 75) for r in json.loads((pb / f'{i}.json').read_text(encoding='utf8'))[1] if r[3] in protected]
assert len(roots) >= 473
community = defaultdict(set)
for r in read(data / 'david_20261215/decks_export.csv'):
    if r['section'] == 'main' and r['is_legal'].lower() == 'true':
        community[r['deck_id']].add(int(r['card_id']))
assert len(community) == 206
roots += list(community.values())



def old(e):
    return e in ['YCS Columbus', 'YCS Montreal', 'YCS Houston', 'YCS Orlando']
print('initial,existing event,structure', len(rows), sum((old(e) for e, d, p, t in rows)), sum((not old(e) and (not isinstance(p, str)) for e, d, p, t in rows)))

good = [(e, d, p, t) for e, d, p, t in rows if not old(e) and check(d, p)]
counts = Counter((key(p) for e, d, p, t in good))
unique = [r for r in good if counts[key(r[2])] == 1 and key(r[2]) not in protected]
print('rules,unique', len(good), len(unique))

# Join candidates to protected decks and each other at Main-ID Jaccard >= 0.70.
# 17 * intersection >= 7 * (size_a + size_b) avoids rounding at the boundary.
a = roots + [set(p[0]) for e, d, p, t in unique]
n = len(roots)
parent = list(range(len(a)))



def root(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i
for i in range(n, len(a)):
    for j in range(i):
        if 17 * len(a[i] & a[j]) >= 7 * (len(a[i]) + len(a[j])):
            u, v = (root(i), root(j))
            parent[max(u, v)] = min(u, v)
kept = [r for i, r in enumerate(unique, n) if root(i) >= n]
print('kept,groups', len(kept), len({root(i) for i in range(n, len(a)) if root(i) >= n}))
for typ in ['YCS', 'Regional', 'WCQ 2026', 'National']:
    print(typ, [(len([e for e, d, p, t in s if typ in e and (not old(e))]), len(set((e for e, d, p, t in s if typ in e and (not old(e)))))) for s in [rows, good, unique, kept]])
for e, d in sorted(set(((e, d) for e, d, p, t in kept))):
    ns = [sum((x == e and date == d for x, date, p, t in s)) for s in [rows, good, unique, kept]]
    if 'Israel' in e or 'YCS' in e or 'WCQ 2026' in e:
        print(e, d, *ns)
print('official', len(official))
for s in [good, unique, kept]:
    print('RD matched', sum((sig([[canon(cat[c]['name']) for c in g] for g in p]) in official for e, d, p, t in s if 'Remote' in e)))
print('placements', Counter((t for e, d, p, t in kept)))
print('events', len(set(((e, d) for e, d, p, t in kept))))
print('direct', sum((not any((17 * len(x & y) >= 7 * (len(x) + len(y)) for y in roots)) for x in a[n:])))
print('non-regionals', sum(('Regional' not in e for e, d, p, t in kept)))
print('counts by quarter', Counter(((int(d[5:7]) - 1) // 3 + 1 for e, d, p, t in kept)))

# Maximum bipartite matching between similarity groups and event slots.
edges = defaultdict(set)
for i, (e, d, p, t) in enumerate(unique, n):
    if root(i) >= n:
        edges[root(i)].add((e, d))
pairs = {}



def augment(group, seen):
    for event in sorted(((e, slot) for e in edges[group] for slot in range(capacity))):
        if event in seen:
            continue
        seen.add(event)
        if event not in pairs or augment(pairs[event], seen):
            pairs[event] = group
            return True
    return False
for capacity in (1, 2, 3):
    pairs.clear()
    for g in sorted(edges):
        augment(g, set())
    print('max groups at event cap', capacity, len(pairs))
print('nonregional groups', len({root(i) for i, (e, d, p, t) in enumerate(unique, n) if root(i) >= n and 'Regional' not in e}))
print('dates', min((d for e, d, p, t in kept)), max((d for e, d, p, t in kept)))
print('holdout total', len(roots))
print('official distinct', len({root(i) for i, (e, d, p, t) in enumerate(unique, n) if root(i) >= n and 'Remote Duel YCS' in e and (sig([[canon(cat[c]['name']) for c in g] for g in p]) in official)}))
