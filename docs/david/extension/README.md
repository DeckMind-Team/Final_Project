# DeckMind · תוצרי דוד, 15 בדצמבר 2026

## חומר להצגה ולדוח

- [דוח Word באנגלית](delivery/Report.docx) · [עותק PDF](delivery/Report.pdf). זהו קובץ לשילוב בפרקי הצוות. המספור הסופי ייקבע בעת האיחוד.
- [מצגת עם ארבעה תרשימים ניתנים לעריכה](delivery/DeckMind.pptx) · [גיבוי להצגה](delivery/DeckMind.pdf)
- [הכנה להגנה בעברית](delivery/Defense_HE.pdf) · [גרסה לעריכה](delivery/Defense_HE.docx)
- [תרשים המסד](delivery/ERD.pdf) · [תמונה](delivery/ERD.png) · [מילון נתונים](../dictionary.csv)
- [בדיקת דרישות המרצה](guidelines.md) · [מחקר והצלבות](research.md) · [תוצאות חמשת המודלים](evidence/results_table.md)

## מה נמדד

המדגם המקורי מכיל 206 חפיסות שעברו בדיקות מבנה. הניסוי החדש מבוסס על 1,500 חפיסות שנבחרו מתוך 90,807 חפיסות נוספות. בשתי הבדיקות חסרים תאריכי אירועים מאומתים. ההבדל בין תוצאות הניסויים אינו אומדן להשפעה של הגדלת המדגם בלבד. אין לערבב את שתי הטבלאות או לייחס את הביצועים לגרסת האתר הפעילה.

## Reproduction

Run from a separate clean checkout with the project ML dependencies, Python 3.12, Node with fetch, a private original handoff under data/exports/david_20261215, and read access to the project Neon instance for alternate IDs. The original handoff is described in [David’s first README](../README.md). The collector reuses completed shards. The SQLite builder and sample exporter expect new destinations. A shared database write is never required.

```powershell
$env:PYTHONPATH = (Get-Location).Path
$env:PYTHONUTF8 = "1"
node docs/david/extension/aliases.mjs
python docs/david/extension/collect.py
node docs/david/extension/history.mjs
python docs/david/extension/expand.py
python -m ml.evaluation.evaluate --decks data/exports/david_extension/community_1500.csv --split grouped --seeds 5 --models popularity cooccurrence archetype item2vec item2vec_hybrid --out data/exports/david_extension/run
python docs/david/extension/analyse.py
python docs/david/extension/test_collect.py
python docs/david/extension/test_stage.py
```

Export flag is_legal=true means the generic structural checks passed. The format column indicates the target rule family for compatibility. Neither field establishes TCG event eligibility. The content hash excludes source metadata. The first occurrence in shard order supplies the category for duplicate content. Conflicting labels and near-duplicate groups remain potential sources of selection bias. Training used the project's PPMI implementation with defaults and no historical filter. Ignore any earlier advice to run a dense pairwise split directly over the full expansion. Use the bounded sample or a scalable grouping method.

### Staging an authorised event export

Use de-identified UTF-8 CSV with the fields in [event_header.csv](event_header.csv). Keep one row per card and section, use an opaque deck key, event date in ISO form, format tcg and region_checked and section_confirmed set to yes only after manual verification. Provide a reference to actual permission covering the intended use. The script checks presence, not validity, of the permission reference. Confirm event identity, ranking, region, dates, special rules, and all sections before running. Empty sections need explicit human confirmation. Do not include personal names in metadata.

```powershell
python docs/david/extension/stage_events.py data/raw/authorized_decks.csv data/exports/david_extension/event_review_01
```

This command creates review.sqlite and counts.json in a new private subfolder. It maps alternate IDs, screens releases, date-specific restrictions, structural failures and exact duplicates, then stages accepted rows and rejection reasons. Inspect the results before any shared import. Run chronology checks separately. No automated scraping of restricted tournament pages or writes to existing PostgreSQL records are included.

### Ownership and provenance

The five models, split code and evaluation harness are the team's existing work. This extension adds a collector, offline staging process, tests, comparison, analysis and presentation material. AI assistance included source selection, code and document drafting. No existing author files were changed. Private data under data/exports/david_extension is excluded from Git. Do not redistribute the sample, weights or historical data without reviewing the relevant permissions.
