"""Compare official Advanced lists and standings in memory. Emit counts only."""
from collections import Counter, defaultdict
import html
import re
import subprocess
import unicodedata
from quality import read

BASE = "https://yugiohblog.konami.com/"
RESULT = {
    "YCS Columbus": "2026/ycs/ycs-columbus-final-standings-advanced-format/",
    "YCS Orlando": "2026/ycs/ycs-orlando-final-standings-advanced/",
}
INDEX = ["https://yugiohblog.konami.com/2025/ycs/2025-11-ycs-pittsburgh-pa/ycs-pittsburgh-event-table-of-contents/","https://yugiohblog.konami.com/2026/ycs/2026-08-quebec/ycs-montreal-event-table-of-contents/","https://yugiohblog.konami.com/2026/ycs/ycs-houston-event-table-of-contents-2/","https://yugiohblog.konami.com/2026/ycs/2026-north-latin-america-rdycs-event-table-of-contents/"]


def page(url):
    if not url.startswith(BASE):
        raise ValueError("Unexpected host")
    js = """fetch(process.argv[1],{redirect:'error',signal:AbortSignal.timeout(20000)})
          .then(async r=>{if(!r.ok)throw Error(r.status);process.stdout.write(await r.text())})"""
    raw = subprocess.check_output(["node","-e",js,url],timeout=25).decode()
    return raw.split('itemprop="articleBody"')[1].split(">",1)[1].split("Previous post")[0]


def clean(t):
    return " ".join(html.unescape(re.sub("<[^>]*>", "", t)).split())


def key(t):
    return re.sub("[^a-z0-9]","",unicodedata.normalize("NFKD",t).lower().replace("∞","infinity"))


def owners(body):
    people = {}
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>",body,re.I|re.S):
        cells = [clean(x) for x in re.findall(r"<td\b[^>]*>(.*?)</td>",row,re.I|re.S)]
        if len(cells)>1 and cells[0].isdigit() and 1<=int(cells[0])<=32:
            person = key(" ".join(reversed(re.sub(r" (TN|ON|GA|FL|NY)$","",cells[1]).split(","))))
            if not person or person in people:
                raise ValueError("Ambiguous name")
            people[person] = int(cells[0])
    if set(people.values())!=set(range(1,33)) or len(people)!=32:
        raise ValueError("Incomplete standings")
    return people


def decks(body):
    docs = []
    prev = ""
    part = None
    for line in re.split(r"<br\s*/?>|</p>|</div>|</h[1-5]>",body,flags=re.I):
        t = clean(line)
        if not t:
            continue
        header = re.match(r"^(Main|Extra|Side) Deck(?: Total)?\s*[:(–-]?\s*(\d+)",t,re.I)
        if header:
            part = header[1].lower()
            if part=="main":
                who = key(re.sub(r"[–—-]\s*\d+\s*$","",prev))
                docs.append((who,Counter(),{}))
            docs[-1][2][part] = int(header[2])
        m = re.fullmatch(r"([123])\s+(.+)",t)
        if m and part:
            docs[-1][1][part,key(m[2])] += int(m[1])
        prev = t
    if len(docs)!=32:
        raise ValueError("Incomplete publication")
    return docs



def bracket(event, docs):
    toc=page(INDEX[1 if event=="YCS Montreal" else 2])
    links = {BASE+"2026/"+u.split("/2026/")[1] for u in re.findall(r'href="([^"]+)"',toc)
             if "/2026/" in u and "genesys" not in u}
    def pick(pattern):
        url, = [u for u in links if re.search(pattern,u)]
        return page(url)
    people = {d[0] for d in docs}
    bands = {}
    previous = people
    for size,pattern in [(8,"top-8-pairings"),(4,"top-[34]-pairings"),(2,"final-pairing")]:
        names=set()
        for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>",pick(pattern),re.I|re.S):
            cells=[clean(x) for x in re.findall(r"<td\b[^>]*>(.*?)</td>",row,re.I|re.S)]
            if not cells or not cells[0].isdigit():
                continue
            for i,value in enumerate(cells):
                if value.lower().strip(".")=="vs":
                    names.update([key(cells[1]),key(cells[i+1])])
        print(size,len(names),len(names & people))
        if len(names)!=size or not names<=previous:
            break
        if size<8:
            bands.update({x:size*2 for x in previous-names})
        previous=names
    if len(previous)==2:
        story=clean(pick("and-the-advanced.*winner-is/"))
        announcement=re.search(r"Advanced Main Event Champion! (.+?) from ",story)
        winners=[]
        if announcement:
            first,*_,last=announcement[1].split()
            winners=[x for x in people if x.startswith(key(first)) and key(last) in x[len(key(first)) :]]
        if event=="YCS Montreal":
            # Both shortened names occur in the official finals recap.
            recap=key(clean(pick("advanced-format-finals-feature-match")))
            if not all(x in recap for x in ("franciscoosorio","julienkehon")):
                return bands
            if not (any(x.startswith("julien") and x.endswith("kehon") for x in previous)
                    and any(x.startswith("francisco") and x.endswith("osoriobobadilla") for x in previous)):
                return bands
        if len(winners)==1 and winners[0] in previous:
            bands.update({x:1 if x in winners else 2 for x in previous})
    return bands

def audit(event, url, rows):
    docs = decks(page(url))
    ranks = owners(page(BASE+RESULT[event])) if event in RESULT else {}
    bands = bracket(event,docs) if event in ("YCS Houston","YCS Montreal") else {}
    candidates = defaultdict(Counter)
    claims = {}
    for r in rows:
        if r["event_name"] == event:
            candidates[r["deck_id"]][r["section"],key(r["card_name"])] += int(r["quantity"])
            claims[r["deck_id"]] = r["placement"]
    outcome = Counter()
    for deck, cards in candidates.items():
        match = [name for name,comp,sizes in docs if comp==cards and
                 all(sizes.get(part)==sum(n for (s,_),n in comp.items() if s==part)
                     for part in ("main","side","extra"))]
        if len(match)!=1:
            outcome["unresolved composition"]+=1
            continue
        outcome["composition"]+=1
        place = claims[deck]
        n = int(re.search(r"\d+",place)[0])
        if match[0] in bands:
            band=bands[match[0]]
            outcome[("band " if band>2 else "exact ")+("supported" if band==n else "conflict")]+=1
            continue
        if match[0] not in ranks or sum(name==match[0] for name,_,_ in docs)!=1:
            outcome["unresolved"]+=1
            continue
        rank = ranks[match[0]]
        ok = n//2 < rank <= n if place.startswith("Top") else rank==n
        outcome["compatible" if ok else "conflict"]+=1
        if not ok:
            outcome["inside broader Top N" if place.startswith("Top") and rank<=n else "outside"]+=1
    print(event,len(candidates),len(ranks.keys() & {x[0] for x in docs}),dict(outcome))


if __name__=="__main__":
    for url in INDEX:
        links = re.findall(r'href="([^"]+)"',page(url))
        print(url,[x.split("/")[-2] for x in links if re.search(r"final-standings|top-16-pairings",x) and "genesys" not in x])
    old=read("david_ycs_2025/decks_export.csv")
    audit("YCS Pittsburgh", BASE+"2025/ycs/ycs-pittsburgh-top-32-deck-lists/", old)
    rows=read("david_plan_b/holdout/test_100.csv")
    for event,url in sorted({(r["event_name"],r["official_list"]) for r in read("david_plan_b/holdout/test_100_index.csv")}):
        audit(event,url,rows)
