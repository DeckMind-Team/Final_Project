"""Dormant internal exporter. No CLI, no default authorization, no credential handling."""
import csv
import os
import tempfile
from pathlib import Path
from quality import ROOT, validate

SPECS = {
    "train_candidate": ("ycs_2025_train_candidates", 2025, 364, 14943, 25975),
    "test_only": ("ycs_2026_test_only", 2026, 100, 4281, 7225),
}
# Empty pending written purpose-specific approvals and review of the target account.
# Each future reviewed entry must bind a distinct DB login, role and private directory.
APPROVED_TARGETS = frozenset()
FIELDS = "deck_id source event_name event_date banlist_date section card_id quantity content_hash near_duplicate_group role results_verified".split()


def require(isolated, sources, target):
    if not isolated or sources != {"Konami YCS decklists":"approved",
                                   "YGOPRODeck tournament archive":"approved"}:
        raise PermissionError("Source approval and isolated read access required")
    if target not in APPROVED_TARGETS:
        raise PermissionError("No authorized destination")


def export(connection, role, directory):
    """Use a fresh dedicated psycopg connection for one pool only."""
    if role not in SPECS:
        raise ValueError("Select exactly one cohort")
    directory = Path(directory).resolve(strict=True)
    if directory.is_relative_to(ROOT) or not directory.is_dir():
        raise PermissionError("Use an approved private folder outside the repository")
    if not APPROVED_TARGETS:
        raise PermissionError("Export disabled")
    table,year,count,nrows,copies = SPECS[role]
    other = next(s[0] for k,s in SPECS.items() if k!=role)
    connection.read_only = True
    with connection.transaction():
        q = connection.execute
        q("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        login, isolated = q("""SELECT current_user,
            has_table_privilege(current_user,%s,'SELECT')
            AND NOT has_any_column_privilege(current_user,%s,'SELECT')""",
            ("public."+table,"public."+other)).fetchone()
        sources = dict(q("""SELECT name,terms_status::text FROM public.data_sources
            WHERE name IN ('Konami YCS decklists','YGOPRODeck tournament archive')""").fetchall())
        require(isolated,sources,(login,role,str(directory)))
        columns = ",".join(FIELDS)
        rows = [dict(zip(FIELDS,map(str,row),strict=True)) for row in
                q(f"SELECT {columns} FROM public.{table} ORDER BY deck_id,section,card_id")
                if None not in row]
        if len(rows)!=nrows or q(f"SELECT count(*) FROM public.{table}").fetchone()[0]!=nrows:
            raise ValueError("Row count or completeness mismatch")
        errors,mains = validate(rows,"david_plan_b/holdout/banlists_reviewed.csv",role)
        if (errors or len(mains)!=count or any(len(m)<10 for m in mains)
                or sum(int(r["quantity"]) for r in rows)!=copies
                or len({r["content_hash"] for r in rows})!=count
                or len({(r["deck_id"],r["content_hash"]) for r in rows})!=count
                or any(not r["event_date"].startswith(str(year)+"-") for r in rows)):
            raise ValueError("Frozen pool validation failed")
    # Exclusive creation in the pre-authorized directory, no overwrites.
    with tempfile.NamedTemporaryFile("w",dir=directory,prefix=role+"-",suffix=".csv",
                                     encoding="utf-8",newline="",delete=False) as f:
        try:
            writer = csv.DictWriter(f,fieldnames=FIELDS+["is_legal"])
            writer.writeheader()
            writer.writerows(dict(row,is_legal="true") for row in rows)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            Path(f.name).unlink()
            raise
    return Path(f.name)


if __name__ == "__main__":
    raise SystemExit("Disabled. See README.md for restrictions.")
