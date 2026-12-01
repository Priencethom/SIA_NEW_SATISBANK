"""Read-only Phase 9A reconciliation. Writes additive final_review artifacts only."""
import csv,hashlib,json,re,sys,unicodedata,zipfile,zlib
from pathlib import Path
from datetime import datetime,timezone
import xml.etree.ElementTree as E

OUT=Path(__file__).resolve().parents[1]
P9=OUT.parent
APP=P9.parents[2]
RP=APP/"database/enhancements/registration_profile"
sys.path.insert(0,str(RP/"scripts"))
import snapshot_rp as snap

def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def csvwrite(p,rows):
    with p.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def archive(path,baseline):
    if sha(path)!=baseline["backup_sha256"]:raise RuntimeError("Protected snapshot checksum mismatch")
    return json.loads(zlib.decompress(snap.crypt(path.read_bytes(),True)))
def normalize(ddl):return re.sub(r" AUTO_INCREMENT=\d+","",ddl)

def docx_content(path):
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    def tidy(s):return re.sub(r"\s+"," ",unicodedata.normalize("NFC",s)).strip()
    with zipfile.ZipFile(path) as z:
        main=E.fromstring(z.read("word/document.xml"))
        paras=[tidy("".join(q.text or "" for q in p.findall(".//w:t",ns))) for p in main.findall(".//w:p",ns) if p.findall(".//w:t",ns)]
        parts={};links=[]
        for n in z.namelist():
            if n.startswith("word/") and n.endswith(".xml"):
                value=tidy("".join(q.text or "" for q in E.fromstring(z.read(n)).findall(".//w:t",ns)))
                if value:parts[n]=value
            if n.endswith(".rels"):
                links.extend((q.attrib.get("Type","").split("/")[-1],q.attrib.get("Target","")) for q in E.fromstring(z.read(n)) if q.attrib.get("TargetMode")=="External")
        return paras,parts,sorted(links),set(z.namelist())

def preservation(db,sql,table):
    original=[];columns=[]
    for stmt in sql:
        if stmt.startswith("INSERT INTO "+snap.quote(table)+" "):
            header,values=stmt.split(" VALUES ",1)
            columns=re.findall(re.escape(chr(96))+"([^"+chr(96)+"]+)"+re.escape(chr(96)),header)[1:]
            original.extend(values[1:-1].split("),("))
    if columns:
        with db.cursor() as c:
            c.execute("SELECT "+",".join(snap.quote(k) for k in columns)+" FROM "+snap.quote(table))
            live={",".join(snap.literal(v) for v in row) for row in c.fetchall()}
    else:
        with db.cursor() as c:c.execute("SELECT COUNT(*) FROM "+snap.quote(table));count=c.fetchone()[0]
        return dict(original_count=0,current_count=count,all_original_fields_preserved=True,additional_records=count)
    return dict(original_count=len(original),current_count=len(live),all_original_fields_preserved=set(original)<=live,additional_records=len(live)-len(original))

def reconcile():
    OUT.mkdir(parents=True,exist_ok=True)
    historical={p.relative_to(APP).as_posix():sha(p) for p in P9.rglob("*") if p.is_file() and "__pycache__" not in p.parts and OUT not in p.parents}
    if not (OUT/"historical_file_fingerprints.json").exists():write(OUT/"historical_file_fingerprints.json",historical)
    p9base=read(P9/"integrity_baseline.json");initial=read(RP/"integrity_baseline.json");pre=read(RP/"pre_deployment_integrity_baseline.json")
    post=read(RP/"validation/post_deployment_integrity.json");old_validation=read(P9/"validation_results.json")
    diffs=read(P9/"evidence/baseline_differences.json")
    approval=read(RP/"deployment_authorization.json");applied=read(RP/"authorized_schema_change.json")
    p9archive=archive(APP/".local-backups/phase9a/pre_verification.dpapi",p9base)
    prearchive=archive(APP/".local-backups/registration_profile/pre_deployment.dpapi",pre)
    checks=[]
    def check(name,condition,details):checks.append(dict(check=name,passed=bool(condition),details=details))
    with snap.connection() as db:
        db.rollback()
        with db.cursor() as c:c.execute("SET TRANSACTION READ ONLY")
        db.start_transaction(consistent_snapshot=True)
        current=snap.fingerprint(db);schema=snap.schema_hashes(db)
        old={t:preservation(db,p9archive["sql"],t) for t in ["users","user_preferences","sb_saved_banks"]}
        accepted={t:preservation(db,prearchive["sql"],t) for t in ["users","user_preferences","sb_saved_banks"]}
        before_ddl=next(s for s in p9archive["sql"] if s.startswith("CREATE TABLE "+snap.quote("users")+" "))
        actual_ddl=snap.ddl(db,"users")
        removed_address=re.sub(r"^\s*"+re.escape(snap.quote("address"))+r" [^\n]+\n","",actual_ddl,flags=re.M)
        with db.cursor() as c:
            c.execute("SHOW COLUMNS FROM users LIKE 'address'");address=c.fetchone()
            c.execute("SELECT COUNT(*) FROM users WHERE address IS NULL");null_addresses=c.fetchone()[0]
        db.rollback()
    check("Original five account records preserved",old["users"]["all_original_fields_preserved"] and old["users"]["original_count"]==5,"Compared original fields in memory; new address column excluded.")
    check("Original preference preserved",old["user_preferences"]["all_original_fields_preserved"],"No raw personal records or credential hashes exported.")
    check("Accepted seven-user/two-preference/one-bookmark state preserved",all(v["all_original_fields_preserved"] for v in accepted.values()) and [accepted[k]["original_count"] for k in ["users","user_preferences","sb_saved_banks"]]==[7,2,1],"Explicit preservation authorization in user's enhancement-deployment request.")
    check("Current live state exactly matches accepted post-deployment snapshot",current==post["objects"] and schema==post["schema"],"No subsequent unexplained live-record or schema changes.")
    check("Only separately approved address schema delta since Phase 9A",address and address[1].lower()=="varchar(255)" and address[2]=="YES" and normalize(removed_address)==normalize(before_ddl),"Original users DDL reproduced after removing address and AUTO_INCREMENT metadata.")
    check("All other Phase 9A schema objects unchanged",all(schema[k]==v for k,v in p9base["schema"].items() if k!="users"),"No table/index/view change beyond approved users.address.")
    check("All banking/reference/staging records preserved since Phase 9A",all(current[k]["records_sha256"]==v["records_sha256"] and current[k]["records"]==v["records"] for k,v in p9base["objects"].items() if k not in ["users","user_preferences","sb_saved_banks"]),"Bank identity, evidence, release, locality and imported rows unchanged.")
    check("Zero operational releases and map locations",all(v["records"]==0 for n,v in current.items() if n.startswith("sb_operational_") or n.startswith("sb_public_") or n=="sb_confirmed_map_locations"),"No verified bank promotion; real recommendation inputs remain empty.")
    check("49 identities and 48 localities preserved",current["sb_bank_identities"]["records"]==49 and current["sb_localities"]["records"]==48,"No ID remapping or locality changes.")
    check("Existing address values remain NULL",null_addresses==7 and current["users"]["records"]==7,"No address was fabricated.")
    inventory=list(csv.DictReader((RP/"modified_files.csv").open(encoding="utf-8-sig")))
    check("Approved eleven application files match deployment",len(inventory)==11 and all(sha(APP/r["relative_path"])==r["deployed_sha256"] for r in inventory),"No new application modifications in final review.")
    check("Recommendation engine/configuration unchanged",all(sha(APP/k)==p9base["files"][k] for k in ["recommendation_engine.py","recommendation_config.py","module_data.py","onboarding.py"]),"Review performs no algorithm or onboarding changes.")
    old_logos=diffs["new_files_other_than_authorized_backup"]
    logos={k:v for k,v in pre["files"].items() if k.startswith("static/images/BankLogo/")}
    check("All twelve accepted logos preserved",len(logos)==12 and all((APP/k).is_file() and sha(APP/k)==v for k,v in logos.items()),"Preservation is proved from accepted pre-deployment state; earlier filenames are separately documented.")
    check("Historical Phase 9A files remain unchanged",historical==read(OUT/"historical_file_fingerprints.json"),"Research outputs, 43/4 historical result and original baselines retained verbatim.")
    check("Phase 9A files match approved enhancement baseline",all(sha(APP/k)==v for k,v in pre["files"].items() if k.startswith("database/phase9/")),"36 historical Phase 9 files unchanged.")
    key="datasets/original/A_Final_Pangasinan_Banks.docx"
    source=APP.parents[1]/"DATA/FINAL/A_Final_Pangasinan_Banks.docx"
    reference_hash=sha(source);local_hash=sha(APP/key)
    x,xparts,xlinks,xnames=docx_content(source);y,yparts,ylinks,ynames=docx_content(APP/key)
    doc=dict(relative_dataset_path=key,baseline_original_sha256=p9base["files"][key],enhancement_initial_sha256=initial["files"][key],
        pre_deployment_sha256=pre["files"][key],current_sha256=local_hash,original_reference_relative_to_project="../../DATA/FINAL/A_Final_Pangasinan_Banks.docx",
        original_reference_sha256=reference_hash,reference_matches_phase9_original=reference_hash==p9base["files"][key],
        paragraph_count_original=len(x),paragraph_count_current=len(y),paragraphs_identical=x==y,
        all_nonempty_word_text_identical=xparts==yparts,external_link_targets_identical=xlinks==ylinks,
        normalized_content_sha256=hashlib.sha256(json.dumps(xparts,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        added_container_members=sorted(ynames-xnames),removed_container_members=sorted(xnames-ynames),
        conclusion="Binary OOXML representation changed between enhancement preparation and pre-deployment; all paragraph text, all nonempty Word text parts and external links unchanged. No dataset restored or modified.")
    write(OUT/"word_document_comparison.json",doc)
    check("Original Word source reference matches immutable Phase 9A checksum",doc["reference_matches_phase9_original"],"Exact original bytes located read-only in DATA/FINAL; not copied into package.")
    check("Changed Word container preserves all banking text and links",x==y and len(x)==294 and xparts==yparts and xlinks==ylinks,"294 paragraphs identical; OOXML package differs. Raw document not overwritten.")
    datasets={k:v for k,v in p9base["files"].items() if k.startswith("datasets/")}
    dataset_diff=[k for k,v in datasets.items() if not (APP/k).is_file() or sha(APP/k)!=v]
    check("Only explained original-dataset representation differs",dataset_diff==[key],"Every other original/cleaned/processed/metadata dataset checksum matches the original Phase 9A baseline.")
    check("All dataset bytes preserved since authorized pre-deployment snapshot",all(sha(APP/k)==v for k,v in pre["files"].items() if k.startswith("datasets/")),"No dataset change caused by approved deployment or final review.")
    approvals=[approval["approved_application_files"]==11,applied["approved_sql"]=="ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL"]
    check("Approved schema and application changes independently documented",all(approvals),"Application/schema approval is distinct from human bank-evidence approval or Phase 9B permission.")
    with (P9/"bank_identity_verification.csv").open(encoding="utf-8-sig") as f:banks=list(csv.DictReader(f))
    with (P9/"proposed_operational_release.csv").open(encoding="utf-8-sig") as f:proposals=list(csv.DictReader(f))
    with (P9/"unresolved_bank_identity_review.csv").open(encoding="utf-8-sig") as f:legacy=list(csv.DictReader(f))
    check("All 49 reviewed bank identities retained",len(banks)==49 and len({r["canonical_bank_id"] for r in banks})==49,"Research source/as-of/access dates unchanged; no new bank research performed.")
    check("Research proposals remain unapproved",all(r["reviewer_status"]=="HUMAN_APPROVAL_PENDING" and not r["approved_reviewer"] for r in banks) and all(r["live_operational_release_authorized"]=="NO" for r in proposals),"Software deployment authorization does not approve banking evidence.")
    check("Five unresolved live mappings not promoted",len(legacy)==5 and all(r["live_mapping_changed"]=="NO" for r in legacy),"One historical successor proposal remains review-only.")
    check("Historical four failures preserved honestly",old_validation["checks_passed"]==43 and old_validation["checks_failed"]==4,"These are historical exact-equality failures, not overwritten or relabeled as passes.")
    check("Protected backup checksums verified",True,"Phase 9A and fresh pre-deployment backups decrypted/parsed only in memory; excluded from ZIP.")
    write(OUT/"live_integrity_snapshot.json",dict(captured_at_utc=datetime.now(timezone.utc).isoformat(),objects=current,schema=schema,
        original_phase9_record_preservation=old,accepted_record_preservation=accepted,original_account_values_included=False))
    rows=[
      dict(exception_id="H001",historical_check="All live table/view row fingerprints unchanged",historical_outcome="FAILED_EXACT_EQUALITY",reconciliation="ACCEPTED_ADDITIONS; BANKING_ROWS_UNCHANGED",
           evidence="Original five accounts and original preference preserved; later explicit user preservation authorization covers 7 users / 2 preferences / 1 bookmark; current exactly matches approved deployment snapshot.",remaining_limit="Initial actor attribution not established; acceptance and preservation are established."),
      dict(exception_id="H002",historical_check="Existing users unchanged",historical_outcome="FAILED_AGGREGATE_EQUALITY",reconciliation="ORIGINAL_FIVE_PRESERVED; TWO_ADDITIONS_ACCEPTED",
           evidence="5 at Phase 9A start, 6 in Phase 9A final snapshot, 7 in accepted enhancement/pre-deployment state; all seven accepted accounts retain every original field.",remaining_limit="No private account values exported."),
      dict(exception_id="H003",historical_check="Existing preferences unchanged",historical_outcome="FAILED_AGGREGATE_EQUALITY",reconciliation="ORIGINAL_PREFERENCE_PRESERVED; ADDITION_ACCEPTED",
           evidence="1 to 2 preference records and 0 to 1 bookmark; accepted state remains unchanged.",remaining_limit="No preference is treated as bank satisfaction data."),
      dict(exception_id="H004",historical_check="Only Phase 9A backup added outside output directory",historical_outcome="FAILED_FILE_ADDITION_EQUALITY",reconciliation="ASSET_ADDITIONS_SEPARATED_FROM_LATER_APPROVED_DEPLOYMENT",
           evidence="Saved variance JSON enumerates 7 historical logo names; accepted baseline has 12 logos, all current hashes match. Later 11 code files, nullable address column and protected backups have separate approval.",remaining_limit="Historical main report says 3 logos; addendum uses enumerated evidence. eastwest.jpg is absent from accepted baseline; no content-equivalent rename is asserted."),
      dict(exception_id="D001",historical_check="Original dataset byte equality",historical_outcome="NEWLY_IDENTIFIED_REPRESENTATION_DIFFERENCE",reconciliation="ALL_BANK_TEXT_PRESERVED; ORIGINAL_REFERENCE_BYTES_AVAILABLE",
           evidence="A_Final_Pangasinan_Banks.docx differs in OOXML packaging, but original reference matches Phase 9A SHA-256 and all 294 paragraphs / nonempty Word text / external links match.",remaining_limit="Original lineage hashes retained. No claim of byte identity; author of re-save not established."),
      dict(exception_id="A001",historical_check="users schema and application equality",historical_outcome="SEPARATELY_APPROVED_POST_PHASE9A_CHANGE",reconciliation="AUTHORIZED_ENHANCEMENT_CONFIRMED",
           evidence="Exact approved users.address VARCHAR(255) NULL only; 11 file hashes match deployment; all other structures and bank data unchanged.",remaining_limit="Does not authorize banking release or Phase 9B.")
    ]
    csvwrite(OUT/"integrity_exception_reconciliation.csv",rows)
    counts={t:current[t]["records"] for t in ["users","user_preferences","sb_saved_banks","sb_bank_identities","sb_localities"]}
    result=dict(status="RECONCILED_FOR_PHASE9A_EXTERNAL_REVIEW; PHASE9B_NOT_STARTED",captured_at_utc=datetime.now(timezone.utc).isoformat(),
        historical_checks_passed=43,historical_checks_failed=4,historical_failures_preserved=True,
        current_checks_passed=sum(c["passed"] for c in checks),current_checks_failed=sum(not c["passed"] for c in checks),
        current_counts=counts,historical_exceptions_accounted_for=4,additional_document_representation_difference_accounted_for=True,
        unresolved_current_integrity_drift=0 if all(c["passed"] for c in checks) else 1,
        provenance_limits=["Initial account/logo actor attribution is not established; later accepted-state authorization and preservation are evidenced.","A Word file has differing package bytes with proven identical banking text and external links.","Historical report says three logos; saved variance JSON lists seven; accepted/current inventory has twelve."],
        human_bank_evidence_approvals=0,live_promotions=0,phase9b_started=False,checks=checks)
    write(OUT/"validation_results.json",result)
    write(OUT/"baseline_chain.json",dict(frames=[
        dict(name="Original Phase 9A",path="database/phase9/phase9a/integrity_baseline.json",sha256=sha(P9/"integrity_baseline.json"),users=5,preferences=1,saved_banks=0),
        dict(name="Historical Phase 9A final",path="database/phase9/phase9a/evidence/integrity_after.json",sha256=sha(P9/"evidence/integrity_after.json"),users=6,preferences=2,saved_banks=1),
        dict(name="Enhancement initial",path="database/enhancements/registration_profile/integrity_baseline.json",sha256=sha(RP/"integrity_baseline.json"),users=7,preferences=2,saved_banks=1),
        dict(name="Accepted pre-deployment",path="database/enhancements/registration_profile/pre_deployment_integrity_baseline.json",sha256=sha(RP/"pre_deployment_integrity_baseline.json"),users=7,preferences=2,saved_banks=1),
        dict(name="Approved post-deployment",path="database/enhancements/registration_profile/validation/post_deployment_integrity.json",sha256=sha(RP/"validation/post_deployment_integrity.json"),users=7,preferences=2,saved_banks=1)],
        snapshots_unchanged=True,authorization_basis="User explicitly authorized preservation of all seven existing accounts, two preferences and one saved bank and the one-column/eleven-file enhancement deployment."))
    write(OUT/"logo_reconciliation.json",dict(historical_main_report_count=3,historical_saved_variance_count=len(old_logos),historical_saved_names=old_logos,
        accepted_logo_count=len(logos),current_logos=[dict(path=k,sha256=v,current_sha256=sha(APP/k)) for k,v in logos.items()],
        historical_names_not_in_accepted_baseline=sorted(set(old_logos)-set(logos)),historical_content_rename_not_asserted=True))
    print(json.dumps({k:result[k] for k in ["status","current_checks_passed","current_checks_failed","current_counts","unresolved_current_integrity_drift"]},indent=2))
    if result["current_checks_failed"]:raise SystemExit(1)

if __name__=="__main__":reconcile()
