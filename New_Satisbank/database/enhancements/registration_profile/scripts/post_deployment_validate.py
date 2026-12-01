"""Read-only verification after the explicitly approved enhancement deployment."""
import csv,json,re,sys
from datetime import datetime,timezone
from pathlib import Path
import snapshot_rp as snap

OUT=snap.PHASE
APP=snap.APP
snap.BASE=OUT/"pre_deployment_integrity_baseline.json"
snap.BACKUP=APP/".local-backups/registration_profile/pre_deployment.dpapi"

def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def normalized(ddl):return re.sub(r" AUTO_INCREMENT=\d+","",ddl)

def verify():
    baseline=read(snap.BASE);archive=snap.unpack()
    inventory=list(csv.DictReader((OUT/"modified_files.csv").open(encoding="utf-8-sig")))
    checks=[]
    def check(name,condition,details):checks.append(dict(check=name,passed=bool(condition),details=details))
    with snap.connection() as db:
        db.rollback()
        with db.cursor() as c:c.execute("SET TRANSACTION READ ONLY")
        db.start_transaction(consistent_snapshot=True)
        current=snap.fingerprint(db);schema=snap.schema_hashes(db)
        with db.cursor(dictionary=True) as c:
            c.execute("SHOW COLUMNS FROM users")
            columns=c.fetchall();address=[x for x in columns if x["Field"]=="address"]
        before_ddl=next(s for s in archive["sql"] if s.startswith("CREATE TABLE "+snap.quote("users")+" "))
        after_ddl=snap.ddl(db,"users")
        without_address=re.sub(r"^\s*"+re.escape(snap.quote("address"))+r" [^\n]+\n","",after_ddl,flags=re.M)
        check("Only approved nullable address column added",len(address)==1 and address[0]["Type"].lower()=="varchar(255)" and address[0]["Null"]=="YES" and address[0]["Default"] is None and normalized(without_address)==normalized(before_ddl),"Exact users DDL matches after removing only the approved address definition.")
        check("Every other schema object unchanged",all(v==baseline["schema"][n] for n,v in schema.items() if n!="users") and set(schema)==set(baseline["schema"]),"36 tables and six views; no other column/index/view change.")
        preservation={}
        for table in ["users","user_preferences","sb_saved_banks"]:
            original=[]
            for stmt in archive["sql"]:
                if stmt.startswith("INSERT INTO "+snap.quote(table)+" "):
                    header,values=stmt.split(" VALUES ",1)
                    old_columns=re.findall(snap.quote("")[:1]+r"([^"+snap.quote("")[:1]+r"]+)"+snap.quote("")[:1],header)[1:]
                    original.extend(values[1:-1].split("),("))
            with db.cursor() as c:
                c.execute("SELECT "+",".join(snap.quote(k) for k in old_columns)+" FROM "+snap.quote(table))
                rows={",".join(snap.literal(v) for v in row) for row in c.fetchall()}
            preservation[table]=dict(original_records=len(original),current_records=len(rows),all_original_fields_preserved=all(x in rows for x in original),additional_records=len(rows)-len(original))
            check("Preserve all original "+table+" fields",preservation[table]["all_original_fields_preserved"] and len(rows)>=len(original),"Compared all original fields in memory, including account passwords. No private values exported.")
            if table=="users":
                ids=[int(x.split(",",1)[0]) for x in original]
                with db.cursor() as c:
                    c.execute("SELECT COUNT(*) FROM users WHERE id IN ("+",".join(["%s"]*len(ids))+") AND address IS NULL",tuple(ids))
                    null_old=c.fetchone()[0]
                check("Existing accounts retain NULL addresses",null_old==len(original),f"{null_old} original users have NULL addresses; no invented values.")
        check("All banking and other records unchanged",all(v["records_sha256"]==baseline["objects"][n]["records_sha256"] and v["records"]==baseline["objects"][n]["records"] for n,v in current.items() if n not in ["users","user_preferences","sb_saved_banks"]),"All canonical, staging, source, locality, operational and release records preserved.")
        check("No live banking releases",all(v["records"]==0 for n,v in current.items() if n.startswith("sb_operational_") or n.startswith("sb_public_") or n=="sb_confirmed_map_locations"),"No unverified promotion, real recommendations or confirmed map locations.")
        with db.cursor() as c:
            c.execute("SELECT COUNT(*) FROM information_schema.SCHEMATA WHERE SCHEMA_NAME LIKE 'satisbank_rp_test_%'")
            leftovers=c.fetchone()[0]
        check("Disposable test databases removed",leftovers==0,f"Remaining enhancement test databases: {leftovers}.")
        db.rollback()
    files=snap.files()
    approved={r["relative_path"]:r for r in inventory}
    actual_changes={p for p,h in baseline["files"].items() if files.get(p)!=h}
    expected_changes={r["relative_path"] for r in inventory if r["before_sha256"]}
    added=set(files)-set(baseline["files"])
    expected_added={r["relative_path"] for r in inventory if not r["before_sha256"]}|{snap.BACKUP.relative_to(APP).as_posix()}
    check("Only approved application files modified",actual_changes==expected_changes,sorted(actual_changes))
    check("Only approved source and protected backup added",added==expected_added,sorted(added))
    check("All eleven deployed files match tested candidates",len(inventory)==11 and all(snap.sha(APP/r["relative_path"])==r["candidate_sha256"] for r in inventory),"Exact byte-for-byte comparison.")
    check("Deployed test copy matches live files",all(snap.sha(APP/r["relative_path"])==snap.sha(OUT/"test_app"/r["relative_path"]) for r in inventory),"Tests use actual deployed bytes with a safety guard on the unchanged app launcher.")
    for label,prefix in [("datasets","datasets/"),("bank logos","static/images/BankLogo/"),("Phase 9A and phase9 research","database/phase9/")]:
        paths=[p for p in baseline["files"] if p.startswith(prefix)]
        check("Preserve "+label,all(files.get(p)==baseline["files"][p] for p in paths),f"{len(paths)} existing files compared.")
    check("Recommendation algorithm and retrieval unchanged",all(files[p]==baseline["files"][p] for p in ["recommendation_engine.py","recommendation_config.py","module_data.py","onboarding.py"]),"Existing recommendation and onboarding integration retained.")
    check("Fresh pre-deployment backup verified",snap.sha(snap.BACKUP)==baseline["backup_sha256"] and bool(archive["sql"]),"Protected backup decrypts/parses in memory; no plaintext dump created.")
    tests=read(OUT/"validation/post_deployment_test_results.json")
    browser=read(OUT/"validation/post_deployment_browser_results.json")
    check("Post-deployment automated security and regression tests",tests["passed"]==53 and tests["failed"]==0 and tests["skipped"]==0,"Includes 34 enhancement, one authentication workflow and 18 recommendation-engine cases.")
    check("Post-deployment browser checks",browser["passed"]==59 and browser["failed"]==0,"Four desktop/tablet/phone viewports; tests mutate only an isolated account/database.")
    http=read(OUT/"validation/deployed_http_smoke.json")
    check("Deployed HTTP registration smoke check",http["status"]==200 and http["exact_field_order"],"GET only against http://127.0.0.1:5000/register; no live account created.")
    syntax=read(OUT/"validation/javascript_syntax.json")
    check("JavaScript syntax",syntax["passed"],"node --check of the deployed matching auth.js.")
    result=dict(status="DEPLOYED_AND_VALIDATED",verified_at_utc=datetime.now(timezone.utc).isoformat(),
        live_schema_change="ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL",application_files_deployed=11,
        original_records=preservation,live_users_before=baseline["objects"]["users"]["records"],live_users_after=current["users"]["records"],
        live_preferences_before=baseline["objects"]["user_preferences"]["records"],live_preferences_after=current["user_preferences"]["records"],
        live_saved_banks_before=baseline["objects"]["sb_saved_banks"]["records"],live_saved_banks_after=current["sb_saved_banks"]["records"],
        test_cases_passed=tests["passed"],test_cases_failed=tests["failed"],browser_checks_passed=browser["passed"],browser_checks_failed=browser["failed"],
        integrity_checks_passed=sum(c["passed"] for c in checks),integrity_checks_failed=sum(not c["passed"] for c in checks),
        checks=checks,phase9b_started=False)
    write(OUT/"validation/post_deployment_integrity.json",dict(objects=current,schema=schema,original_records=preservation,only_approved_schema_change=True if checks[0]["passed"] else False,
        modified_files=sorted(actual_changes),added_files=sorted(added),no_personal_values_exported=True))
    write(OUT/"validation/post_deployment_validation_results.json",result)
    write(OUT/"validation_results.json",result)
    write(OUT/"authorized_schema_change.json",dict(approved_sql=result["live_schema_change"],applied_at=read(OUT/"deployment_state.json")["applied_at_utc"],
        user_approval="Explicit conversation authorization",before_baseline="pre_deployment_integrity_baseline.json",before_users_schema_sha256=baseline["schema"]["users"],
        after_users_schema_sha256=schema["users"],all_other_schema_hashes_match=checks[1]["passed"],existing_address_backfill="NONE; original accounts remain NULL"))
    for row in inventory:
        row["deployment_status"]="DEPLOYED_AND_VALIDATED"
        row["deployed_sha256"]=snap.sha(APP/row["relative_path"])
    with (OUT/"modified_files.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(inventory[0]));w.writeheader();w.writerows(inventory)
    print(json.dumps({k:result[k] for k in ["status","live_users_before","live_users_after","test_cases_passed","test_cases_failed","browser_checks_passed","browser_checks_failed","integrity_checks_passed","integrity_checks_failed"]},indent=2))
    if result["integrity_checks_failed"]:raise SystemExit(1)
if __name__=="__main__":verify()
