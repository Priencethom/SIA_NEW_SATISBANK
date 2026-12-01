"""Validate Phase 9A artifacts and compare the live database read-only."""
import ast,csv,json,re,sys
from datetime import datetime,date,timedelta,timezone
from pathlib import Path
from urllib.parse import urlparse
from snapshot import connection,fingerprint,schema_hashes,files,unpack,BACKUP,BASE,sha
from build_review import OUT,APP,DAY,UNTIL,IDS,read,write,csvout

def rows(name):
    with (OUT/name).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def validate():
    base=read(BASE);checks=[]
    def check(name,condition,details):
        checks.append(dict(check=name,passed=bool(condition),details=details))
    banks=rows("bank_identity_verification.csv");sources=rows("official_source_registry.csv")
    claims=rows("evidence/field_claims.csv");proposals=rows("proposed_operational_release.csv")
    legacy=rows("unresolved_bank_identity_review.csv");summary=read(OUT/"evidence/research_summary.json")
    source={s["source_id"]:s for s in sources}
    raw=read(OUT/"evidence/bsp_institutions_public.json")["selected_records"]
    bankmap={r["canonical_bank_id"]:r for r in raw}
    codefile=read(OUT/"evidence/bsp_classification_codes.json")
    codes={str(int(r["Code"])):r["Title"] for r in codefile["response"]["value"]}
    check("Exactly 49 unique canonical identities",len(banks)==49 and len({b["canonical_bank_id"] for b in banks})==49,"CSV count and uniqueness.")
    ids={b["canonical_bank_id"] for b in banks}
    check("Canonical IDs and original labels preserved",ids=={b["bank_id"] for b in read(OUT/"evidence/existing_identity_inventory.json")} and all(b["canonical_bank_id"]==f"SB-{i:03}" for i,b in enumerate(banks,1)),"Explicit bank Id mapping; no new canonical ID.")
    check("49 explicit BSP record mappings",len(raw)==49 and len(set(IDS))==49 and {r["Id"] for r in raw}==set(IDS),"No automated fuzzy mapping persisted.")
    check("Exact official source titles retained",all(b["verified_official_legal_name"]==bankmap[b["canonical_bank_id"]]["Title"] for b in banks),"Names match retained regulator evidence verbatim.")
    check("Classification code dictionary supports every bank",all(bankmap[b["canonical_bank_id"]]["InstitutionTypeID2"] in codes for b in banks),"Actual downloaded regulator codes, not name-derived categories.")
    class_tokens={"Universal Bank":"Universal","Commercial Bank":"Commercial","Thrift Bank":"Thrift","Rural Bank":"Rural","Cooperative Bank":"Cooperative","Digital Bank":"Digital"}
    check("Classification labels agree with regulator codes",all(class_tokens[b["bank_classification"]] in codes[bankmap[b["canonical_bank_id"]]["InstitutionTypeID2"]] for b in banks),"Checked separately against source dictionary text.")
    check("Classification distribution totals 49",sum(summary["classifications"].values())==49,"Distribution calculated from bank records.")
    check("Unique source identifiers and URLs",len(source)==len(sources) and len({s["source_url"] for s in sources})==len(sources),"No duplicate source inflation.")
    check("Source URLs structurally valid",all(urlparse(s["source_url"]).scheme in ["http","https"] and urlparse(s["source_url"]).hostname for s in sources),"Structural validity plus recorded actual retrieval status; no claim that every attempted URL returned usable content.")
    check("Every claim references reviewed supporting content",all(c["source_id"] in source and source[c["source_id"]]["access_status"]=="REVIEWED" for c in claims),"Failed, garbled, JS-only, 404-only and unconfirmed ownership sources cannot support verified claims.")
    check("Bank-specific evidence ownership preserved",all(c["canonical_bank_id"] in source[c["source_id"]]["canonical_bank_ownership"].split("|") for c in claims),"No source assigned to a different bank by fuzzy text or shared contacts.")
    check("Every identity and class has field evidence",all(any(c["canonical_bank_id"]==b["canonical_bank_id"] and c["field"]==f for c in claims) for b in banks for f in ["official_legal_name","bank_classification"]),"Field ledger covers all 49 institutions.")
    check("Operating decisions have dated activity evidence",all(b["operating_status_source_ids"] in ["S003","S004","S016","S035"] and b["operating_evidence_as_of"] for b in banks if b["current_operating_status"]=="Verified operating"),"Directory/locator-only findings excluded.")
    active=[b for b in banks if b["current_operating_status"]=="Verified operating"]
    check("Operating evidence meets declared 90-day research screen",all(0<=(date.fromisoformat(DAY)-date.fromisoformat(b["operating_evidence_as_of"])).days<=90 for b in active),"Screen is a documented research proposal; it does not alter approved database release rules.")
    check("Insufficient operating evidence remains unknown",all(not b["operating_status_source_ids"] and "WITHHELD" in b["verification_decision"] for b in banks if b["current_operating_status"]!="Verified operating"),"15 records withheld; none inferred active from name or current listing alone.")
    check("Access dates are actual client date",all(s["actual_access_date"]==DAY for s in sources) and all(c["actual_access_date"]==DAY for c in claims),"27 November 2026, Asia/Taipei; access and publication dates separate.")
    dates=[s["source_publication_date"] for s in sources if s["source_publication_date"]]+[c["evidence_as_of_date"] for c in claims if c["evidence_as_of_date"]]
    check("No future-dated evidence",all(date.fromisoformat(d)<=date.fromisoformat(DAY) for d in dates),"Unknown publication dates remain blank.")
    check("Proposed validity is separate from source dates",date.fromisoformat(UNTIL)-date.fromisoformat(DAY)==timedelta(days=30) and all(c["proposed_valid_until"]==UNTIL for c in claims),"30-day research recheck proposal; no source-certified validity invented.")
    check("No human approvals invented",all(s["reviewer_status"]=="HUMAN_APPROVAL_PENDING" and not s["approved_reviewer"] and not s["approval_date"] for s in sources) and all(not c["approved_reviewer"] for c in claims),"Automated findings are not live VERIFIED evidence.")
    expected_legacy={"family-savings-bank","bank-of-pangasinan","pr-bank","rural-bank-of-pangasinan","rural-bank-of-san-fabian"}
    check("All five original unresolved identifiers reviewed",len(legacy)==5 and {r["legacy_bank_id"] for r in legacy}==expected_legacy,"Original legacy strings retained.")
    check("Legacy proposals do not overwrite preferences",all(r["live_mapping_changed"]=="NO" and r["approved_mapping"]=="NO" and not r["existing_live_bank_id"] for r in legacy),"One supported successor proposal, four ambiguous labels; live mappings remain unresolved.")
    check("Closure kept with correct institution",all(b["current_operating_status"]!="Verified closed" for b in banks) and "SB-024" not in source["S011"]["canonical_bank_ownership"].split("|"),"Bangko Pangasinan closure is external; never applied to Pangasinan Bank.")
    check("Pangasinan scope separate from national status",all(b["branch_current_operation_verified"]=="NO" for b in banks),"Only three bank-owned branch lists; no active local branch operation or coordinates certified.")
    check("No coordinate fields introduced",not any(k in banks[0] for k in ["latitude","longitude","coordinates"]),"Detailed branch/coordinate verification deferred to Phase 9C.")
    check("Every proposed release remains unauthorized",all(p["live_operational_release_authorized"]=="NO" and p["live_schema_eligible_now"]=="NO" and p["live_records_written"]=="0" for p in proposals),"No promotion SQL or live insertion.")
    check("Review candidates have supported operation",all(p["research_operating_status"]=="Verified operating" and p["operating_source_ids"] for p in proposals if p["is_review_candidate"]=="YES"),"Candidate status is review only, not release or recommendation eligibility.")
    check("Six bank-level CSVs account for all bank IDs",all(len(rows(n))==49 and {r["canonical_bank_id"] for r in rows(n)}==ids for n in ["bank_identity_verification.csv","bank_operating_status.csv","bank_classification_verification.csv","bank_profile_verification.csv","pangasinan_scope_verification.csv","proposed_operational_release.csv"]),"Six bank-level review CSVs, each one row per canonical institution.")
    with connection() as db:
        db.rollback()
        with db.cursor() as c:c.execute("SET TRANSACTION READ ONLY")
        db.start_transaction(consistent_snapshot=True)
        actual=fingerprint(db);schema=schema_hashes(db)
        from preservation import preservation
        original_preservation=preservation(db)
        with db.cursor(dictionary=True) as c:
            c.execute("SELECT bank_id,official_name,legal_name,bank_classification,institution_presence,current_operating_status FROM sb_bank_identities ORDER BY bank_id")
            current_identities=c.fetchall()
            c.execute("SELECT legacy_bank_id,legacy_bank_name,bank_id,mapping_status FROM sb_legacy_bank_crosswalk WHERE bank_id IS NULL ORDER BY legacy_bank_id")
            current_unresolved=c.fetchall()
            c.execute("SELECT TABLE_TYPE,COUNT(*) AS n FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() GROUP BY TABLE_TYPE")
            object_types={r["TABLE_TYPE"]:r["n"] for r in c.fetchall()}
        db.rollback()
    check("Expected 36 tables and six views",object_types.get("BASE TABLE")==36 and object_types.get("VIEW")==6,str(object_types))
    check("All live table and view row fingerprints unchanged",actual==base["objects"],"All 36 tables and six views compared; no records exported.")
    check("Original five accounts preserved exactly",original_preservation["users"]["all_original_records_byte_equivalent"],"All baseline user fields including passwords compared in memory; no values exported.")
    check("Original saved preference preserved exactly",original_preservation["user_preferences"]["all_original_records_byte_equivalent"],"All baseline preference fields compared in memory.")
    write(OUT/"evidence/original_account_preference_preservation.json",original_preservation)
    check("All live schema fingerprints unchanged",schema==base["schema"],"No database schema mutation.")
    check("Current identities equal baseline inventory",current_identities==read(OUT/"evidence/existing_identity_inventory.json"),"Names, legal strings, classes and current statuses untouched.")
    check("Five live crosswalk entries remain NULL",len(current_unresolved)==5 and {r["legacy_bank_id"] for r in current_unresolved}==expected_legacy and all(r["bank_id"] is None for r in current_unresolved),"No successor proposal inserted.")
    check("Existing users unchanged",actual["users"]==base["objects"]["users"] and actual["users"]["records"]==5,"Aggregate row/schema fingerprint; no passwords or personal records exposed.")
    check("Existing preferences unchanged",actual["user_preferences"]==base["objects"]["user_preferences"] and actual["user_preferences"]["records"]==1,"Exact aggregate fingerprint.")
    check("48 locality records unchanged",actual["sb_localities"]==base["objects"]["sb_localities"] and actual["sb_localities"]["records"]==48,"No locality update or coordinates.")
    release=[n for n in actual if n.startswith("sb_operational_") or n.startswith("sb_public_") or n=="sb_confirmed_map_locations"]
    check("Operational and public release records remain zero",all(actual[n]["records"]==0 for n in release),"Zero eligible real bank inputs; zero real recommendations and map locations. All seven operational tables and six release views remain empty.")
    current_files=files();original_files=base["files"]
    modified=[n for n,h in original_files.items() if current_files.get(n)!=h]
    added=sorted(set(current_files)-set(original_files))
    backup_rel=BACKUP.relative_to(APP).as_posix()
    check("All preexisting project files unchanged",not modified,"Every baseline path hash checked, including application files, previous phases, archives and backups.")
    check("Only protected Phase 9A backup added outside output directory",added==[backup_rel],added)
    datafiles=[n for n in original_files if n.startswith("datasets/original/") or n.startswith("datasets/cleaned/")]
    check("Original and cleaned dataset checksums unchanged",all(current_files[n]==original_files[n] for n in datafiles),f"{len(datafiles)} original/cleaned files compared.")
    check("Backup matches captured protected checksum",BACKUP.exists() and sha(BACKUP)==base["backup_sha256"],"DPAPI protected; previous backups unchanged.")
    backup=unpack()
    check("Protected backup decrypts and parses",isinstance(backup["sql"],list) and len(backup["sql"])>36 and bool(backup["application"]),"Read in memory only; no plaintext dump written, no restore performed.")
    after=dict(access_date=DAY,transaction_mode="READ ONLY / consistent snapshot",database="satisbank_new",objects=actual,schema=schema,
        file_changes=modified,files_added_outside_phase9=added,users=actual["users"]["records"],preferences=actual["user_preferences"]["records"],
        localities=actual["sb_localities"]["records"],operational_and_public_release_counts={n:actual[n]["records"] for n in release},
        backup_sha256=sha(BACKUP),all_original_and_cleaned_checksums_unchanged=not any(n in modified for n in datafiles))
    after["original_record_preservation"]=original_preservation
    after["unexplained_concurrent_changes"]={"row_count_changes":[dict(table=n,before=base["objects"][n]["records"],after=v["records"]) for n,v in actual.items() if v["records"]!=base["objects"][n]["records"]],"new_files_other_than_authorized_backup":[n for n in added if n!=backup_rel],"user_confirmation":"REQUESTED_PENDING","phase9a_scripts_wrote_these_changes":False}
    write(OUT/"evidence/integrity_after.json",after)
    write(OUT/"evidence/baseline_differences.json",after["unexplained_concurrent_changes"])
    write(OUT/"evidence/integrity_before_after.json",dict(before=base["objects"],after=actual,
        schema_before=base["schema"],schema_after=schema,personal_records_included=False,password_values_or_hashes_included=False))
    references=["datasets/DATASET_AUDIT_REPORT.md","datasets/DATASET_CLEANING_REPORT.md","database/phase3/DATABASE_SCHEMA_REPORT.md",
        "database/phase4/DATASET_IMPORT_REPORT.md","database/phase5/ONBOARDING_INTEGRATION_REPORT.md","database/phase6/SYSTEM_MODULE_INTEGRATION_REPORT.md",
        "database/phase7/RECOMMENDATION_SYSTEM_REPORT.md","database/phase8/SYSTEM_TESTING_AND_VALIDATION_REPORT.md",
        "database/phase8/PHASE9_DATA_VERIFICATION_PLAN.md","database/phase3/docs/data_dictionary.csv","datasets/metadata/data_dictionary.csv",
        "datasets/cleaned/onboarding_mappings/bank_id_crosswalk.csv","database/phase3/scripts/build_schema.py"]
    for folder in ["datasets/original","datasets/processed/bank_master_and_scope","datasets/cleaned/bank_master_and_scope"]:
        references.extend(p.relative_to(APP).as_posix() for p in (APP/folder).rglob("*") if p.is_file())
    write(OUT/"evidence/reference_inputs.json",[dict(path=n,sha256=sha(APP/n),bytes=(APP/n).stat().st_size) for n in sorted(set(references))])
    # Artifact-only syntax checks; no application regression suite or migration is executed.
    scripts=list((OUT/"scripts").glob("*.py"))
    for p in scripts:ast.parse(p.read_text(encoding="utf-8-sig"))
    check("Phase 9A Python artifact syntax valid",True,f"{len(scripts)} scripts parsed; no application files changed.")
    from phase9a_reporting import report
    report(summary,banks,legacy,rows("evidence_conflicts.csv"),after,checks)
    required=["BANK_IDENTITY_VERIFICATION_REPORT.md","bank_identity_verification.csv","bank_operating_status.csv",
        "bank_classification_verification.csv","bank_profile_verification.csv","pangasinan_scope_verification.csv",
        "unresolved_bank_identity_review.csv","official_source_registry.csv","evidence_conflicts.csv","missing_information.csv",
        "proposed_operational_release.csv","integrity_baseline.json","ROLLBACK.md"]
    check("Required Phase 9A report and datasets present",all((OUT/n).is_file() and (OUT/n).stat().st_size for n in required),"validation_results.json written after final checks.")
    report_text=(OUT/"BANK_IDENTITY_VERIFICATION_REPORT.md").read_text(encoding="utf-8")
    check("All 17 required report sections present",len(re.findall(r"^## \d+\.",report_text,re.M))==17,"Numbered sections 1 through 17.")
    outputs=[p for p in OUT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    prohibited=[p.relative_to(OUT).as_posix() for p in outputs if p.suffix.lower() in [".dpapi",".sql",".env"] or p.name.startswith(".env")]
    check("Review output has no backups, dumps or environment secrets",not prohibited,prohibited)
    result=dict(validation_time_utc=datetime.now(timezone.utc).isoformat(),client_access_date=DAY,phase="9A",
        checks_passed=sum(c["passed"] for c in checks),checks_failed=sum(not c["passed"] for c in checks),
        checks=checks,research_summary=summary,original_record_preservation=original_preservation,live_integrity_unchanged=actual==base["objects"] and schema==base["schema"],
        live_database_writes=0,application_or_dataset_modifications=modified,phase9b_started=False)
    write(OUT/"validation_results.json",result)
    # Refresh report counts once final checks have been recorded.
    report(summary,banks,legacy,rows("evidence_conflicts.csv"),after,checks)
    inventory=[]
    for p in sorted(OUT.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.name!="file_inventory.csv":
            inventory.append(dict(relative_path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p),
                purpose="Phase 9A output/evidence only",application_file_modified="NO"))
    csvout("file_inventory.csv",inventory)
    print(json.dumps({k:result[k] for k in ["checks_passed","checks_failed","live_integrity_unchanged","live_database_writes","phase9b_started"]},indent=2))
    if result["checks_failed"]:raise SystemExit(1)
if __name__=="__main__":validate()
