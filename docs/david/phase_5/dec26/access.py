"""Read-only aggregate access audit. No credentials or deck rows in output."""
import os
import psycopg

with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=10) as db:
    db.read_only = True
    q = db.execute
    q("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
    print("login roles, both, train only, test only, neither, current both")
    print(q("""
        WITH rights AS (
          SELECT rolname=current_user AS me,
            has_schema_privilege(oid,'public','USAGE') AND
            has_table_privilege(oid,'public.ycs_2025_train_candidates','SELECT') a,
            has_schema_privilege(oid,'public','USAGE') AND
            has_table_privilege(oid,'public.ycs_2026_test_only','SELECT') b
          FROM pg_roles WHERE rolcanlogin)
        SELECT count(*),count(*) FILTER(WHERE a AND b),count(*) FILTER(WHERE a AND NOT b),
          count(*) FILTER(WHERE b AND NOT a),count(*) FILTER(WHERE NOT a AND NOT b),
          bool_or(me AND a AND b) FROM rights
    """).fetchone())
    for table in ("ycs_2025_train_candidates", "ycs_2026_test_only"):
        print(table, "RLS, forced, PUBLIC SELECT", q("""
            SELECT relrowsecurity,relforcerowsecurity,exists(
              SELECT 1 FROM aclexplode(coalesce(relacl,acldefault('r',relowner)))
              WHERE grantee=0 AND privilege_type='SELECT')
            FROM pg_class WHERE oid=%s::regclass
        """, ("public."+table,)).fetchone())
        print("decks, hashes, rows, copies, missing metadata, mixed decks", q(f"""
          WITH d AS (
            SELECT deck_id,min(content_hash) digest,count(*) n,sum(quantity) copies,
              count(*) FILTER(WHERE event_date IS NULL OR banlist_date IS NULL
                OR banlist_date>event_date OR content_hash IS NULL OR quantity IS NULL
                OR section NOT IN ('main','extra','side')) bad,
              count(DISTINCT (event_name,event_date,content_hash,banlist_date,role)) versions
            FROM public.{table} GROUP BY deck_id)
          SELECT count(*),count(DISTINCT digest),sum(n),sum(copies),sum(bad),
            count(*) FILTER(WHERE versions<>1) FROM d
        """).fetchone())
    print("sources",q("""SELECT name,terms_status FROM public.data_sources WHERE name IN
        ('Konami YCS decklists','YGOPRODeck tournament archive')""").fetchall())
    print("cross hashes",q("""SELECT count(distinct a.content_hash)
        FROM public.ycs_2025_train_candidates a
        JOIN public.ycs_2026_test_only b USING(content_hash)""").fetchone())
