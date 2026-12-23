"""Audit 2026 candidates from the repository root. Use --save-private once to create local CSVs."""
import contextlib
import csv
import io
import sys
import re
import html
import subprocess
from collections import Counter
from collections import defaultdict

with contextlib.redirect_stdout(io.StringIO()):
    from research_2026 import canon, cat, check, data, hold, kept, key, read, sig, unique

BASE = 'https://yugiohblog.konami.com/2026/'
RD = 'North and Latin America Remote Duel YCS'
sources = {
    RD: ('ycs/north-latin-america-rdycs-2026-advanced-main-event-top-32-deck-lists/', 'ycs/2026-north-latin-america-rdycs-event-table-of-contents/'),
    '300th YCS Richmond': ('ycs/2026-02-300th-na/300th-ycs-in-virginia-top-32-deck-lists-advanced-format/', 'ycs/300th-ycs-in-richmond-final-standings-advanced-format/'),
    'North America WCQ 2026': ('championships/north-america-wcq-top-32-deck-lists/', 'championships/nawcq-final-standings/'),
}
def page(path):
    js = """fetch(process.argv[1],{signal:AbortSignal.timeout(40000)}).then(async r=>{
      if(!r.ok || new URL(r.url).hostname!='yugiohblog.konami.com') throw Error(r.status);
      process.stdout.write(await r.text())})"""
    raw = subprocess.check_output(['node','-e',js,BASE+path],timeout=50).decode()
    return raw.split('itemprop="articleBody"')[1].split('>',1)[1].split('Previous post')[0]
def clean(s):
    return ' '.join(html.unescape(re.sub('<[^>]*>', '', s)).split())
def lines(body):
    return [clean(l) for l in re.split(r'<br\s*/?>|</p>|</div>|</h[1-5]>',body,flags=re.I) if clean(l)]

def parse(body):
    result = []
    current = None
    prev = ''
    for line in lines(body):
        head = re.match(r'^(Main|Extra|Side) Deck(?: Total)?\s*[:(–-]?\s*(\d+)',line,re.I)
        if head:
            current = ['main','extra','side'].index(head[1].lower())
            if current == 0:
                result.append((prev,[[],[],[]],{}))
            assert current not in result[-1][2]
            result[-1][2][current] = int(head[2])
        m = re.fullmatch(r'([123])\s+(.+)',line)
        if m and current is not None:
            result[-1][1][current].extend([canon(m[2])]*int(m[1]))
        prev = line
    assert len(result)==32
    return result

def standings(body):
    result = {}
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>',body,re.I|re.S):
        cells = [clean(x) for x in re.findall(r'<td\b[^>]*>(.*?)</td>',row,re.I|re.S)]
        if cells and cells[0].isdigit() and int(cells[0]) <= 32:
            result[int(cells[0])] = canon(cells[1])
    assert len(result) == len(set(result.values())) == 32
    return result

def owner(head):
    return canon(re.sub(r'[–—-]\s*\d+\s*$','',head))

def named(parts):
    return sig([[canon(cat[c]['name']) for c in g] for g in parts])

# Resolve only published whole-deck matches. The numeric order on a list is not a rank.
def remote_final(docs):
    toc = page(sources[RD][1])
    path = re.search(r'href="https://yugiohblog\.konami\.com/2026/(ycs/remote-duel-ycs-advanced-finals-[a-z-]+/)"', toc)[1]
    story = clean(page(path))
    winner = re.search(r'([A-Za-z]+ [A-Za-z]+) is your North & Latin America Remote Duel 2026 Advanced Champion!', story)[1]
    finalists = path.rstrip('/').split('advanced-finals-')[1].split('-vs-')
    assert len(finalists) == 2 and canon(winner) in set(map(canon, finalists))
    ranks = {}
    for person in finalists:
        first, last = person.split('-')
        matches = [owner(h) for h, _, _ in docs if owner(h).startswith(first) and owner(h).endswith(last)]
        assert len(matches) == 1
        ranks[1 if canon(winner) == canon(person) else 2] = matches[0]
    assert len(set(ranks.values())) == 2
    return ranks


def audit_sources():
    result = {}
    for event, (lists, results) in sources.items():
        docs = parse(page(lists))
        final = standings(page(results)) if event != RD else remote_final(docs)
        if event != RD:
            assert {owner(h) for h, _, _ in docs} == set(final.values())
        matches = defaultdict(list)
        for header, parts, sizes in docs:
            if not all(sizes.get(j) == len(parts[j]) for j in range(3)):
                continue
            who = owner(header)
            rank = next((k for k,v in final.items() if who == v), None)
            matches[sig(parts)].append(rank)
        result[event] = matches
    return result


def verdict(row):
    event, day, parts, claim = row
    if event not in official:
        return 'no_list_checked', '', ''
    if day != dates[event]:
        return 'date_review', '', ''
    if any(len(ids[canon(cat[c]['name'])]) != 1 for c in cards(row)):
        return 'ambiguous_name', '', ''
    match = official[event].get(named(parts), [])
    if not match:
        return 'no_exact_match', '', ''
    if len(match) != 1 or not match[0]:
        return 'matched', 'top32_only', ''
    rank = match[0]
    number = int(re.search(r'\d+', claim)[0])
    fits = number//2 < rank <= number if claim.startswith('Top ') else rank == number
    return 'matched', 'supported' if fits else 'conflict', rank


def cards(row):
    return set().union(*row[2])


def coverage(pool):
    return {card for r in pool for card in cards(r)}


def prioritize(pool):
    # Greedy marginal coverage, with an evidence tie-break. No model scores.
    pending = list(pool)
    seen = baseline.copy()
    while pending:
        row = max(pending, key=lambda r: (len(by_row[id(r)] - seen),
                  ratings[id(r)][1] == 'supported', ratings[id(r)][0] == 'matched'))
        gain = by_row[id(row)] - seen
        if not gain:
            break
        yield row, len(gain)
        seen.update(gain)
        pending.remove(row)


def write(name, header, records):
    with (folder / name).open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(header.split())
        writer.writerows(records)


dates = {RD:'2026-12-05','300th YCS Richmond':'2026-02-14','North America WCQ 2026':'2026-07-11'}
official = audit_sources()
ids = defaultdict(set)
for c, info in cat.items():
    if info['is_placeholder'] == 'false':
        ids[canon(info['name'])].add(c)
base_rows = read(data/'david_ycs_2025/decks_export.csv') + read(hold/'test_100.csv')
assert len({r['deck_id'] for r in base_rows}) == 464
baseline = {int(r['card_id']) for r in base_rows}
community_cards = {int(r['card_id']) for r in read(data/'david_20261215/decks_export.csv')
                   if r['is_legal'].lower() == 'true'}
assert len(kept) == 717 and len(unique) == 2867
by_row = {id(r):cards(r) for r in unique}
ratings = {id(r):verdict(r) for r in unique}
strict = {key(r[2]) for r in kept}
assert len(strict) == 717
print('baseline',len(baseline),'community',len(community_cards),'catalog',len(cat))
for pool in [kept, unique]:
    print('screen',len(pool),'official status',Counter(ratings[id(r)][:2] for r in pool))
    for event in sources:
        print(event,Counter(ratings[id(r)][:2] for r in pool if r[0]==event))
    for label, subset in [('all',pool),('composition',[r for r in pool if ratings[id(r)][0]=='matched']),
                          ('joint',[r for r in pool if ratings[id(r)][1]=='supported'])]:
        found = coverage(subset)
        print(label,len(subset),'ids',len(found),'gain',len(found-baseline),'net',len(found-baseline-community_cards),
              'copies',sum(sum(map(len,r[2])) for r in subset),'total',len(found|baseline))
    print('sections',[(len(s),len(s-baseline)) for s in
                      [{c for r in pool for c in r[2][i]} for i in range(3)]])
order = list(prioritize(kept))
assert sum(g for r,g in order) == len(coverage(kept)-baseline)
print('greedy',len(order),[(k,sum(g for r,g in order[:k])) for k in [50,100,200,300]])
print('additional research-only',len(coverage(unique)-coverage(kept)-baseline))
if '--save-private' in sys.argv:
    folder = data/'david_2026_research'
    for name in ('audit.csv','cards.csv','priority.csv','deck_cards.csv'):
        subprocess.run(['git','check-ignore','-q',str(folder/name)], check=True)
    folder.mkdir(exist_ok=False)
    write('audit.csv','composition_id event day reported composition result official_rank',
          ((key(p),e,d,t,*ratings[id(r)]) for r in kept for e,d,p,t in [r]))
    write('priority.csv','step composition_id additional_ids',
          ((i,key(r[2]),g) for i,(r,g) in enumerate(order,1)))
    write('deck_cards.csv','composition_id section card_id quantity',
          ((key(p),section,c,q) for e,d,p,t in kept
           for section,part in zip(('main','extra','side'),p) for c,q in Counter(part).items()))
    freq = Counter(c for r in kept for c in cards(r))
    supported = coverage([r for r in kept if ratings[id(r)][1]=='supported'])
    confirmed = coverage([r for r in kept if ratings[id(r)][0]=='matched'])
    write('cards.csv','card_id name strict_decks new_to_464 new_to_community in_matched in_joint',
          ((c,cat[c]['name'],freq[c],c not in baseline,c not in community_cards,c in confirmed,c in supported)
           for c in sorted(freq)))
    rebuilt = defaultdict(lambda: [[],[],[]])
    for r in read(folder/'deck_cards.csv'):
        rebuilt[r['composition_id']][['main','extra','side'].index(r['section'])].extend(
            [int(r['card_id'])]*int(r['quantity']))
    assert set(rebuilt)==strict and all(key(p)==h for h,p in rebuilt.items())
    assert all(check(r['day'],rebuilt[r['composition_id']]) for r in read(folder/'audit.csv'))
    print('verified local',len(rebuilt))

if '--extra-cards' in sys.argv:
    folder = data/'david_2026_research'
    assert folder.is_dir() and not folder.is_symlink()
    assert {r['composition_id'] for r in read(folder/'audit.csv')} == strict
    assert {int(r['card_id']) for r in read(folder/'cards.csv')} == coverage(kept)
    extra = coverage(unique) - coverage(kept) - baseline
    counts = Counter(c for r in unique for c in cards(r) & extra)
    matched = coverage([r for r in unique if ratings[id(r)][0]=='matched'])
    supported = coverage([r for r in unique if ratings[id(r)][1]=='supported'])
    subprocess.run(['git','check-ignore','-q',str(folder/'extra_cards.csv')],check=True)
    write('extra_cards.csv','card_id name wider_decks new_to_community in_matched in_joint',
          ((c,cat[c]['name'],counts[c],c not in community_cards,c in matched,c in supported)
           for c in sorted(extra)))
    assert {int(r['card_id']) for r in read(folder/'extra_cards.csv')} == extra
    print('verified extra',len(extra),len(extra & matched),len(extra & supported))
