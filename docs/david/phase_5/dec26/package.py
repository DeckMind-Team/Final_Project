"""Build a new internal review bundle. No dataset folders or raw audit records."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
import csv
import re
import sys
from docx import Document
from pypdf import PdfReader

HERE=Path(__file__).resolve().parent
DAVID=HERE.parents[1]
ROOT=DAVID.parents[1]
FIGURES="comparison events distribution sensitivity pairs_Community pairs_YCS".split()
FILES=[
    "phase_4/David."+ext for ext in ("docx","md","pdf")
]+["phase_3/"+name+".png" for name in FIGURES+["private_erd"]]+[
    "phase_3/private_dictionary.csv","phase_3/RULES.md","phase_3/summary.csv",
    "phase_3/restrictions.csv","phases_1_2/events.csv","ycs_2025/EVIDENCE.md",
    "ycs_2025/official_summary.csv","ycs_2025/coverage.csv","phase_5/CARD_AUDIT_2026.md",
    "phase_5/RESEARCH_2026.md","phase_5/dec25/README.md","phase_5/dec25/ANALYSIS.md",
    "phase_5/dec25/SCHEMA.md","phase_5/dec25/columns.csv","phase_5/dec25/constraints.csv",
    "phase_5/dec25/REVIEW.md","phase_5/dec25/HANDOFF.md","phase_5/dec26/README.md",
    "phase_5/dec26/briefing.html","phase_5/dec26/EVIDENCE.md","phase_5/dec26/CHECKLIST.md",
    "phase_5/dec26/quality.py","phase_5/dec26/research.py","phase_5/dec26/official.py",
    "phase_5/dec26/access.py","phase_5/dec26/test_gates.py","phase_5/dec26/separate_export.py",
    "phase_5/dec25/analysis.py","phase_5/dec25/schema_check.py","phase_5/dec25/readiness.sql",
    "phase_5/dec26/package.py","phase_3/STATUS.md","phase_3/FINDINGS.md","database.md",
    "phase_3/EDA_v2.ipynb","references.md","data_card.md",
]
if not __debug__:
    raise RuntimeError("Checks required")
base=DAVID/"phase_4/David"
doc=Document(base.with_suffix(".docx"))
md=base.with_suffix(".md").read_text(encoding="utf8")
pdf=PdfReader(base.with_suffix(".pdf"))
text="".join("".join(p.extract_text().split()) for p in pdf.pages)
assert len(pdf.pages)==11 and len(doc.inline_shapes)==6
for i in (15,20,22,24,25,28,46):
    t=doc.paragraphs[i].text
    assert t in md and "".join(t.split()) in text,i
for table in doc.tables[-2:]:
    for row in table.rows:
        for cell in row.cells:
            assert cell.text in md and "".join(cell.text.split()) in text
for fig in FIGURES:
    assert fig+".png" in md
assert sum(len(p.get("/Annots",[])) for p in pdf.pages)==24
with (HERE/"../dec25/columns.csv").open(encoding="utf8") as f:
    pairs={(r["schema"],r["table"]) for r in csv.DictReader(f)}
assert len(pairs)==32 and sum(t.startswith("v_") for _,t in pairs)==4
for name in FILES:
    path=DAVID/name
    assert path.is_file() and path.resolve().is_relative_to(DAVID),name
    assert not re.search(rb"postgres(?:ql)?://[^\s]+@|ghp_[A-Za-z0-9]{25,}",path.read_bytes())
print("Report consistency checks passed")
if len(sys.argv)==2:
    target=Path(sys.argv[1]).resolve()
    if target.is_relative_to(ROOT) or target.suffix!=".zip":
        raise ValueError("Choose a new ZIP outside the repository")
    contents={}
    for name in FILES:
        path=DAVID/name
        data=path.read_bytes()
        if path.suffix==".md":
            def resolve(match):
                link=match[1]
                if link.startswith(("https:", "http:", "#", "mailto:")):
                    return match[0]
                rel,sep,anchor=link.partition("#")
                resource=(path.parent/rel).resolve()
                if resource.is_relative_to(DAVID) and resource.relative_to(DAVID).as_posix() in FILES:
                    return match[0]
                if resource.is_relative_to(ROOT) and resource.exists():
                    kind="tree" if resource.is_dir() else "blob"
                    return "]("+"https://github.com/DeckMind-Team/Final_Project/"+kind+"/4eb3731/"+resource.relative_to(ROOT).as_posix()+sep+anchor+")"
                return match[0]
            data=re.sub(r"\]\(([^)]+)\)",resolve,data.decode("utf8")).encode("utf8")
        contents["docs/david/"+name]=data
    contents["START.html"]='<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>DeckMind</title><h1>חבילת דוד לביקורת פנימית</h1><p>יש לחלץ את כל התיקייה לפני הפתיחה. קישורים לקבצים חיצוניים עשויים לדרוש גישה לריפו. הסקריפטים מיועדים להרצה מתוך הפרויקט בלבד.</p><p><a href="docs/david/phase_5/dec26/briefing.html">סיכום, הצגה ושאלות</a></p><p><a href="docs/david/phase_4/David.pdf">דוח ביניים</a></p><p><a href="docs/david/phase_5/dec26/EVIDENCE.md">אסמכתאות</a></p></html>'.encode("utf8")
    with ZipFile(target,"x",compression=ZIP_DEFLATED) as z:
        for name,data in contents.items():
            z.writestr(name,data)
        z.writestr("SHA256.txt","".join(f"{sha256(data).hexdigest()}  {name}\n" for name,data in contents.items()))
    with ZipFile(target) as z:
        assert z.testzip() is None and all(z.read(k)==v for k,v in contents.items())
        print(len(z.namelist()),"entries verified")
