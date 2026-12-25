"""Read-only database audit. Only schema metadata and aggregates leave memory."""
import os
import csv
from pathlib import Path
import psycopg

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Enable checks")
with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=10) as conn:
    conn.read_only = True
    q = conn.execute
    q("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
    specs = [('public.ycs_2025_train_candidates', 364, 14943, 25975),
             ('public.ycs_2026_test_only', 100, 4281, 7225)]
    queries = (HERE/'readiness.sql').read_text().split(';')[1:3]
    for (table, decks, rows, copies), sql in zip(specs,queries,strict=True):
        result = q(sql).fetchone()
        print(table, tuple(map(str,result)))
        assert result == (decks,rows,copies,0,0,True)
        print(q(f"""SELECT count(DISTINCT event_name),min(event_date),max(event_date),
              count(DISTINCT content_hash),count(DISTINCT deck_id) FILTER(WHERE results_verified),
              count(*) FILTER(WHERE event_date IS NULL OR quantity IS NULL OR content_hash IS NULL)
              FROM {table}""").fetchone())
    assert not q("""select 1 from public.ycs_2025_train_candidates a
                    join public.ycs_2026_test_only b on a.content_hash=b.content_hash limit 1""").fetchone()
    print(q("""select name,terms_status from public.data_sources
               where name in ('Konami YCS decklists','YGOPRODeck tournament archive')""").fetchall())
    print(q("""select count(distinct composition_id),count(*),sum(quantity),count(distinct card_id)
               from david_2026_research_private.deck_cards""").fetchone())
    meta = q("""SELECT table_schema,table_name,column_name,data_type,is_nullable
        FROM information_schema.columns WHERE
        table_schema in ('david_ycs_2025_private','david_2026_research_private','david_plan_b_20261215')
        OR (table_schema='public' and table_name in ('ycs_2025_train_candidates','ycs_2026_test_only'))
        ORDER BY table_schema,table_name,ordinal_position""").fetchall()
    keys = q("""select n.nspname,r.relname,pg_get_constraintdef(x.oid)
        from pg_constraint x join pg_class r on r.oid=x.conrelid join pg_namespace n on n.oid=r.relnamespace
        where x.contype in ('p','f','c','u') and
        (n.nspname in ('david_ycs_2025_private','david_2026_research_private','david_plan_b_20261215')
        or (n.nspname='public' and r.relname in ('ycs_2025_train_candidates','ycs_2026_test_only')))
        order by 1,2,3""").fetchall()
    for fname, header, values in [('columns.csv','schema table field type nullable',meta),
                                  ('constraints.csv','schema table constraint',keys)]:
        path = HERE/fname
        if path.exists():
            with path.open(encoding='utf8') as f:
                assert list(csv.reader(f))[1:]==[list(row) for row in values]
        else:
            with path.open('x',encoding='utf8',newline='') as f:
                csv.writer(f,lineterminator='\n').writerows([header.split(),*values])
    print(len(meta),len(keys), sorted({x[2] for x in meta}))
