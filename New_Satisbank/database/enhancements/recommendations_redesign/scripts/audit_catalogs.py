"""Read-only reuse of the approved inventory reconciliation and canonical taxonomy."""
import csv,json,zipfile
from pathlib import Path
from snapshot_recommendations import snapshot,OUT,APP
from bank_profile_data import directory
from module_data import rows
with snapshot.connection() as db:
    entries=directory(db)
    categories=rows(db,"SELECT service_id,service_code,service_name FROM sb_service_categories ORDER BY service_id")
    aliases=rows(db,"SELECT alias_normalized,service_id FROM sb_service_aliases ORDER BY alias_normalized")
with (APP/"datasets/cleaned/services_and_products/service_taxonomy.csv").open(encoding="utf-8-sig",newline="") as stream:source_categories=list(csv.DictReader(stream))
with (APP/"datasets/cleaned/services_and_products/service_aliases.csv").open(encoding="utf-8-sig",newline="") as stream:source_aliases=list(csv.DictReader(stream))
# Inspect original workbook structure without treating it as an operational source.
with zipfile.ZipFile(APP/"datasets/original/E_Services & products.xlsx") as workbook:
    workbook_structure="xl/workbook.xml" in workbook.namelist() and bool([n for n in workbook.namelist() if n.startswith("xl/worksheets/sheet")])
prior=APP/"database/enhancements/bank_profile_redesign/original_inventory_reconciliation.csv"
with prior.open(encoding="utf-8",newline="") as stream:reconciliation=list(csv.DictReader(stream))
checks=dict(original_43_reconciliation_reused=len(reconciliation)==43,
    canonical_ids_equal={r["bank_id"] for r in entries if r["resolved"]}=={r["canonical_bank_id"] for r in reconciliation},
    unique_directory=len(entries)==len({r["bank_id"] for r in entries})==43,
    taxonomy_exact={(r["service_id"],r["service_code"],r["service_name"]) for r in categories}=={(r["service_id"],r["service_code"],r["service_name"]) for r in source_categories},
    aliases_exact={(r["alias_normalized"],r["service_id"]) for r in aliases}=={(r["alias_normalized"],r["service_id"]) for r in source_aliases},
    all_alias_targets_supported=all(r["service_id"] in {c["service_id"] for c in categories} for r in aliases),
    original_workbook_structurally_readable=workbook_structure)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    directory_entries=len(entries),selectable=sum(r["resolved"] for r in entries),unresolved=sum(not r["resolved"] for r in entries),
    canonical_categories=len(categories),service_aliases=len(aliases),dropdown_options=len(categories)+1,
    reused_reconciliation_path=prior.relative_to(APP).as_posix(),reused_reconciliation_sha256=snapshot.sha(prior),
    categories=categories,operational_source="MariaDB only; source files inspected only in this one-time audit.")
(OUT/"validation/catalog_validation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Catalog checks",result["passed"],"passed;",result["failed"],"failed; 43 banks, 17 categories, 42 aliases.")
if result["failed"]:raise SystemExit(1)

