"""Recheck the three matched event sources without exposing participant data."""
from official import read, audit, BASE, RESULT
from collections import Counter

sources = {
    "300th YCS Richmond": "ycs/2026-02-300th-na/300th-ycs-in-virginia-top-32-deck-lists-advanced-format/",
    "North America WCQ 2026": "championships/north-america-wcq-top-32-deck-lists/",
    "North and Latin America Remote Duel YCS": "ycs/north-latin-america-rdycs-2026-advanced-main-event-top-32-deck-lists/"
}


if __name__=="__main__":
    RESULT.update({"300th YCS Richmond":"2026/ycs/300th-ycs-in-richmond-final-standings-advanced-format/",
                   "North America WCQ 2026":"2026/championships/nawcq-final-standings/"})
    items=read("david_2026_research/audit.csv")
    pending=[r for r in items if r["composition"]=="no_list_checked"]
    print("Pending records, events, regional",len(pending),len({(r["event"],r["day"]) for r in pending}),
          sum("Regional" in r["event"] for r in pending))
    print("Prior outcomes",Counter(r["result"] for r in items))
    metadata={r["composition_id"]:r for r in items if r["event"] in sources}
    names={r["card_id"]:r["name"] for r in read("david_2026_research/cards.csv")}
    rows=[]
    for r in read("david_2026_research/deck_cards.csv"):
        deck=r["composition_id"]
        if deck in metadata:
            rows.append(dict(r,deck_id=deck,event_name=metadata[deck]["event"],
                             placement=metadata[deck]["reported"],card_name=names[r["card_id"]]))
    for event,path in sources.items():
        audit(event,BASE+"2026/"+path,rows)
