"""Read-only public catalog/coordinate availability audit; no user records exported."""
import sys,csv,json,zipfile
from pathlib import Path
from snapshot_nearby import snapshot,OUT,APP
sys.path.insert(0,str(APP))
from bank_profile_data import directory
from module_data import rows
from nearby_data import context
from app import app
from werkzeug.datastructures import MultiDict
def csvout(name,records):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
with snapshot.connection() as db,app.test_request_context("/nearby-banks"):
    banks=directory(db)
    locals=rows(db,"SELECT lgu_id,locality_name,locality_type,province FROM sb_localities ORDER BY lgu_id")
    missing=rows(db,"SELECT candidate_id,bank_id,lgu_id,coordinate_status,latitude,longitude FROM sb_stage_branch_candidates ORDER BY candidate_id")
    operational=rows(db,"SELECT branch_id,coordinate_status,latitude,longitude FROM sb_operational_branches ORDER BY branch_id")
    payload=context(db,MultiDict())
    cols=rows(db,"SELECT COLUMN_NAME,DATA_TYPE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='sb_operational_branches' AND COLUMN_NAME='branch_id'")
recon=APP/"database/enhancements/bank_profile_redesign/original_inventory_reconciliation.csv"
with recon.open(encoding="utf-8") as f:previous=list(csv.DictReader(f))
source=APP/"datasets/cleaned/bank_master_and_scope/pangasinan_geographic_coverage.csv"
with source.open(encoding="utf-8-sig") as f:source_locals=list(csv.DictReader(f))
checks=dict(bank_inventory_43=len(banks)==43,all_resolved=all(b["resolved"] for b in banks),
    unique_bank_ids=len({b["bank_id"] for b in banks})==43,
    previous_reconciliation_ids={b["bank_id"] for b in banks}=={b["canonical_bank_id"] for b in previous},
    locality_48=len(locals)==len({l["lgu_id"] for l in locals})==48,
    four_cities=sum(l["locality_type"]=="CITY" for l in locals)==4,
    forty_four_municipalities=sum(l["locality_type"]=="MUNICIPALITY" for l in locals)==44,
    all_pangasinan=all(l["province"]=="Pangasinan" for l in locals),
    original_locality_ids={l["lgu_id"] for l in locals}=={l["lgu_id"] for l in source_locals},
    all_207_candidates_missing=len(missing)==207 and all(r["latitude"] is None and r["longitude"] is None and r["coordinate_status"]=="MISSING" for r in missing),
    no_operational_branches=len(operational)==0,no_eligible_branches=payload["total"]==0,
    branch_numeric_key_contract=cols[0]["DATA_TYPE"] in ("int","bigint"))
csvout("municipality_coverage.csv",locals)
csvout("bank_directory_coverage.csv",[dict(bank_id=b["bank_id"],name=b["official_name"],resolved=b["resolved"],eligible_branches=sum(r["bank_id"]==b["bank_id"] for r in payload["branches"])) for b in banks])
csvout("missing_branch_coordinate_inventory.csv",[dict(candidate_id=r["candidate_id"],bank_id=r["bank_id"],lgu_id=r["lgu_id"],coordinate_status=r["coordinate_status"],reason="Unverified count-only candidate; both coordinates absent; not eligible for public map") for r in missing])
references=[
 "datasets/cleaned/branches_and_locations/branch_candidates.csv",
 "datasets/cleaned/branches_and_locations/locality_evidence.csv",
 "datasets/cleaned/branches_and_locations/reference/map_requirements.csv",
 "datasets/cleaned/bank_master_and_scope/pangasinan_geographic_coverage.csv",
 "datasets/original/C_Branches & maps.xlsx",
 "database/phase4/DATASET_IMPORT_REPORT.md",
 "database/phase6/SYSTEM_MODULE_INTEGRATION_REPORT.md",
 "database/phase8/DATABASE_INTEGRITY_REPORT.md",
 "database/phase9/phase9a/pangasinan_scope_verification.csv",
 "database/enhancements/bank_profile_redesign/original_inventory_reconciliation.csv"]
refs=[dict(path=p,exists=(APP/p).exists(),sha256=snapshot.sha(APP/p) if (APP/p).exists() else None) for p in references]
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
 counts=dict(original_inventory=43,canonical_identities=49,approved_localities=len(locals),candidate_records=len(missing),eligible_branches=payload["total"],operational_branches=len(operational),confirmed_map_locations=0,missing_coordinates=len(missing),eligible_bank_satisfaction_observations=0),
 source_references=refs,boundary_limit="No approved municipal centers or Pangasinan polygon. Locality FK scope and approved branch evidence required. Province overview reference is not a point-in-polygon test.")
(OUT/"validation/source_audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Source audit",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
