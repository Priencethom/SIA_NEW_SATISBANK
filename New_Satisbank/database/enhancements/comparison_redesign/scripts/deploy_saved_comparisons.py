"""Deploy only the user-approved table after tests and a fresh protected backup."""
import json,sys
from snapshot_comparison import snapshot,OUT,APP
if sys.argv[1:]!=["--approved-deploy"]:raise SystemExit("Explicit approved-deploy invocation required")
for suite in ("functional_results","after_browser","populated_browser","regression_cases","catalog_validation","storage_proposal_results"):
    result=json.loads((OUT/f"validation/{suite}.json").read_text())
    if result["failed"]:raise RuntimeError("Validation must pass before deployment: "+suite)
approval=json.loads((OUT/"approval_record.json").read_text())
assert approval["table_approval"]=="Approve the tested table proposal"
original=json.loads(snapshot.BASE.read_text())
with snapshot.connection() as db:
    current=snapshot.fingerprint(db)
    if set(current)!=set(original["objects"]):raise RuntimeError("Live object set changed before deployment; inspect before continuing")
    if any(current[k]!=v for k,v in original["objects"].items()):raise RuntimeError("Live baseline changed; inspect legitimate additions before proceeding")
    with db.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name=%s",("sb_saved_comparisons",))
        if cur.fetchone()[0]:raise RuntimeError("Proposed table already exists; do not recreate it")
snapshot.BASE=OUT/"pre_deployment_integrity.json"
snapshot.BACKUP=APP/".local-backups/comparison_redesign/pre_deployment.dpapi"
snapshot.capture()
assert snapshot.unpack()["application"]
fresh=json.loads(snapshot.BASE.read_text())
migration=OUT/"migrations/001_saved_comparisons.proposed.sql"
with snapshot.connection() as db,db.cursor() as cur:
    cur.execute(migration.read_text(encoding="utf-8"));db.commit()
with snapshot.connection() as db:
    after=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
checks=dict(fresh_protected_backup_verified=snapshot.sha(snapshot.BACKUP)==fresh["backup_sha256"],
    only_one_approved_table_added=set(after)-set(fresh["objects"])=={"sb_saved_comparisons"},
    all_original_records_and_objects_preserved=all(after[k]==v for k,v in fresh["objects"].items()),
    all_original_normalized_schemas_preserved=all(schema[k]==v for k,v in fresh["schema"].items()),
    new_table_empty_no_live_test_records=after["sb_saved_comparisons"]["records"]==0)
report=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    authorization=approval,migration_sha256=snapshot.sha(migration),new_table=after["sb_saved_comparisons"],
    new_table_normalized_schema_sha256=schema["sb_saved_comparisons"],
    before_counts={k:fresh["objects"][k]["records"] for k in ("users","user_preferences","sb_saved_banks","sb_bank_identities")},
    protected_backup_relative=str(snapshot.BACKUP.relative_to(APP)),protected_backup_sha256=fresh["backup_sha256"],
    note="Authorized new table documented separately from earlier schema baselines. No original table/schema/data changed.")
(OUT/"validation/deployment_results.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("Approved table deployment",report["passed"],"checks passed;",report["failed"],"failed")
if report["failed"]:raise SystemExit(1)
