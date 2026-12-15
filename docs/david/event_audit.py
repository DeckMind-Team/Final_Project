"""Offline review of an authorized, de-identified export. Does not import or modify decks."""
from collections import Counter
from datetime import date
from pathlib import Path
import csv
import hashlib
import json
import sys
from ml.preprocessing.decks import Deck, load_banlists
from ml.preprocessing.splits import jaccard_groups
import pandas as pd

def chronological(decks,groups):
    """Hold calendar boundaries fixed. Exclude later copies from scoring."""
    by_day=Counter(d.event_date for d in decks)
    if None in by_day or len(by_day)<3:
        raise ValueError('At least three dates required, with no undated decks')
    ordered=sorted(by_day,reverse=True)
    count=0
    boundaries={}
    for day in ordered:
        boundaries[day]='test' if count<.15*len(decks) else 'val' if count<.30*len(decks) else 'train'
        count+=by_day[day]
    first={}
    result={key:[] for key in ['train','val','test','excluded']}
    for i in sorted(range(len(decks)),key=lambda j:decks[j].event_date):
        part=boundaries[decks[i].event_date]
        if first.setdefault(groups[i],part)!=part:
            part='excluded'
        result[part].append(i)
    train,val,test=[[decks[i].event_date for i in result[k]] for k in ('train','val','test')]
    if not train or not val or len(set(test))<2:
        raise ValueError('Insufficient distinct events after grouping')
    assert max(train)<min(val)<=max(val)<min(test)
    return result

def review(source,folder):
    p=Path('data/exports/david_20261215')
    cards=pd.read_csv(p/'cards_export.csv',keep_default_na=False).set_index('card_id')
    history=load_banlists(str(p/'banlists.csv'))
    data=pd.read_csv(source,dtype=str,keep_default_na=False)
    required={'deck_key','event_name','event_date','format','section','card_id','quantity','placement','source','section_confirmed','region_checked'}
    if not required.issubset(data):
        raise ValueError('Missing '+str(required-set(data)))
    if data.empty or data.deck_key.eq('').any():
        raise ValueError('Empty dataset or missing deck key')
    issues=[]
    seen=set()
    decks=[]
    for (origin,key),rows in data.groupby(['source','deck_key']):
        ref=hashlib.sha256((origin+'|'+key).encode()).hexdigest()[:20]
        problems=set()
        for k in ('event_name','event_date','placement','source'):
            if rows[k].nunique()!=1 or not rows[k].iloc[0].strip(): problems.add('missing_or_inconsistent_'+k)
        if not rows.format.eq('tcg').all(): problems.add('format')
        for k in ('section_confirmed','region_checked'):
            if not rows[k].eq('yes').all(): problems.add(k)
        try:
            day=date.fromisoformat(rows.event_date.iloc[0])
            if not date(2025,1,1)<=day<=date(2026,11,29): raise ValueError()
        except ValueError:
            issues.append([ref,'event_date',*sorted(problems)])
            continue
        effective,limits=max((d,v) for d,v in history if d<=day)
        total,slots,parts=Counter(),Counter(),Counter()
        for r in rows.itertuples():
            try:
                cid=int(r.card_id)
                qty=int(r.quantity)
                if qty not in (1,2,3): raise ValueError()
            except ValueError:
                problems.add('malformed_id_or_quantity')
                continue
            if cid not in cards.index:
                problems.add('unmapped_card')
                continue
            card=cards.loc[cid]
            if card.is_placeholder: problems.add('placeholder')
            if not card.tcg_release_date or card.tcg_release_date>day.isoformat(): problems.add('verify_release')
            if r.section not in ('main','extra','side') or (r.section!='side' and card.is_extra_deck!=(r.section=='extra')):
                problems.add('section')
            total[cid]+=qty
            slots[r.section]+=qty
            parts[(r.section,cid)]+=qty
        if not 40<=slots['main']<=60 or slots['extra']>15 or slots['side']>15: problems.add('size')
        if any(n>limits.get(cid,3) for cid,n in total.items()): problems.add('copy_or_ban')
        sig=tuple(sorted(parts.items()))
        if sig in seen: problems.add('exact_duplicate')
        if problems:
            issues.append([ref,*sorted(problems)])
            continue
        seen.add(sig)
        decks.append(Deck(ref,frozenset(cid for section,cid in parts if section=='main'),event_date=day))
    folder.mkdir(exist_ok=False)
    with (folder/'issues.csv').open('x',newline='') as f:
        w=csv.writer(f)
        w.writerow(['review_id','issue'])
        for ref,*errors in issues:
            w.writerows((ref,e) for e in errors)
    report={'candidates':len(issues)+len(decks),'provisional_pass':len(decks),'rejected_or_review':len(issues),'distinct_dates':len(set(d.event_date for d in decks))}
    if decks:
        groups=jaccard_groups(decks)
        report['groups']=len(set(groups))
        try:
            parts=chronological(decks,groups)
            report['partitions']={k:len(v) for k,v in parts.items()}
            with (folder/'partitions.csv').open('x',newline='') as f:
                w=csv.writer(f)
                w.writerow(['review_id','group','partition'])
                for part,indices in parts.items():
                    w.writerows((decks[i].deck_id,groups[i],part) for i in indices)
        except ValueError as error: report['split_blocker']=str(error)
    (folder/'review.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':
    review(Path(sys.argv[1]),Path(sys.argv[2]))
