"""Build a sanitized, path-preserving Phase 9A external-review ZIP."""
import csv,hashlib,io,json,re,sys,zipfile
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4

OUT=Path(__file__).resolve().parents[1]
P9=OUT.parent
APP=P9.parents[2]
RP=APP/"database/enhancements/registration_profile"
sys.path.insert(0,str(RP/"scripts"))
import snapshot_rp as snap
ZIP=APP/"SatisBank_Phase9A_Review_Package.zip"

def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def sha_bytes(data):return hashlib.sha256(data).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def csv_bytes(rows):
    stream=io.StringIO(newline="")
    w=csv.DictWriter(stream,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return stream.getvalue().encode("utf-8-sig")

def make_package():
    if ZIP.exists():raise RuntimeError("Review ZIP already exists; preserve it rather than overwriting.")
    validation=read(OUT/"validation_results.json")
    if validation["current_checks_failed"]:raise RuntimeError("Unresolved current reconciliation checks.")
    historical=read(OUT/"historical_file_fingerprints.json")
    for name,digest in historical.items():
        if sha_bytes((APP/name).read_bytes())!=digest:raise RuntimeError("Historical Phase 9A evidence changed before packaging.")
    private_values=[]
    with snap.connection() as db,db.cursor(dictionary=True) as c:
        c.execute("SELECT email,address,password FROM users")
        for row in c.fetchall():
            private_values.extend(str(v) for v in row.values() if v and len(str(v))>=5)
    sensitive_patterns=[
        ("credential_hash",re.compile(r"(?:scrypt:\d+:\d+:\d+\$[^\s\"']+|pbkdf2:sha\d+:\d+\$[^\s\"']+)",re.I)),
        ("private_key",re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",re.I)),
        ("database_credential_uri",re.compile(r"(?:mysql|mariadb)://[^/\s]+:[^@\s]+@",re.I)),
        ("hardcoded_credential",re.compile(r"\b(?:DB_PASSWORD|SESSION_SECRET|SECRET_KEY|passwd)\b\s*[:=]\s*[\"']([^\"'\n]{3,})[\"']",re.I)),
    ]
    selected=[];excluded=[];redactions=[];findings=[];payload={};source_rows=[]
    for p in sorted(P9.rglob("*")):
        if not p.is_file():continue
        rel=p.relative_to(APP).as_posix()
        if "__pycache__" in p.parts or p.suffix in [".pyc",".pyo"]:continue
        if OUT in p.parents and p.name in ["package_validation.json","package_inventory.csv","package_sanitization.json"]:continue
        selected.append((p,"Complete Phase 9A historical documentation/evidence/scripts and additive final review"))
    supporting=[
      "REGISTRATION_PROFILE_ENHANCEMENT_REPORT.md","AUTHORIZED_SCHEMA_CHANGE.md","authorized_schema_change.json",
      "deployment_authorization.json","deployment_state.json","integrity_baseline.json","pre_deployment_integrity_baseline.json",
      "modified_files.csv","validation_results.json","PROTECTED_BACKUP_REFERENCE.md","ROLLBACK.md",
      "validation/post_deployment_integrity.json","validation/post_deployment_validation_results.json",
      "validation/post_deployment_test_results.json","validation/post_deployment_browser_results.json"]
    selected.extend((RP/n,"Supporting separately approved enhancement authorization, baseline or actual validation result") for n in supporting)
    references=[
      "database/phase8/PHASE9_DATA_VERIFICATION_PLAN.md",
      "database/phase3/DATABASE_SCHEMA_REPORT.md",
      "database/phase3/docs/data_dictionary.csv",
      "database/phase3/scripts/build_schema.py"]
    selected.extend((APP/n,"Historical release-rule/schema reference; newer address delta is separately documented") for n in references)
    def forbidden(name):
        parts=Path(name).parts;base=Path(name).name.lower()
        return (name.startswith("/") or ".." in parts or ".local-backups" in parts or any(x in parts for x in [".git",".venv","venv","__pycache__","node_modules"])
                or base.startswith(".env") or Path(name).suffix.lower() in [".dpapi",".pyc",".pyo",".zip",".log",".sqlite",".sqlite3",".db",".docx"])
    for p,reason in selected:
        if not p.is_file():raise RuntimeError("Required selected input missing: "+str(p.relative_to(APP)))
        if p.is_symlink() or not p.resolve().is_relative_to(APP.resolve()):raise RuntimeError("Unsafe source path")
        name=p.relative_to(APP).as_posix()
        if forbidden(name):excluded.append(dict(path=name,reason="Forbidden/private/nonreview artifact"));continue
        original=p.read_bytes();data=original;actions=[]
        if p.suffix.lower() in [".md",".json",".csv",".py",".html",".txt"]:
            text=original.decode("utf-8-sig")
            if p.suffix.lower()==".html":
                text,n=re.subn(r"<script\b[^>]*>[\s\S]*?</script\s*>","<!-- Public website script removed from sanitized review copy. -->",text,flags=re.I)
                if n:actions.append(f"Removed {n} public website script blocks, including public AJAX nonce.")
                text,n=re.subn(r"(\b(?:data-)?nonce\s*=\s*[\"'])[^\"']+",r"\1REDACTED_NONCE",text,flags=re.I)
                if n:actions.append("Removed public nonce attribute values.")
            text,n=re.subn(r"[A-Za-z]:[/\\]Users[/\\][^/\\\s\"'<>]+","<LOCAL_USER>",text)
            if n:actions.append("Redacted local Windows user-path identifiers.")
            # Account values are inspected/redacted in memory only; never copied into scan logs.
            for value in private_values:
                if value.casefold() in text.casefold():
                    text=re.sub(re.escape(value),"[REDACTED_PRIVATE_ACCOUNT_VALUE]",text,flags=re.I)
                    actions.append("Redacted an exact private-account value; value not logged.")
            if actions:data=text.encode("utf-8")
            for kind,pattern in sensitive_patterns:
                if pattern.search(text):
                    # The package script necessarily contains scanner expressions; only literal matches flag.
                    findings.append(dict(path=name,kind=kind))
        if any(v.encode("utf-8") in data for v in private_values):findings.append(dict(path=name,kind="exact_private_account_value"))
        if actions:
            redactions.append(dict(path=name,actions=actions,original_sha256=sha_bytes(original),packaged_sha256=sha_bytes(data)))
        if name in payload:raise RuntimeError("Duplicate member selection")
        payload[name]=data
        source_rows.append(dict(path=name,purpose=reason,original_sha256=sha_bytes(original),packaged_sha256=sha_bytes(data),
            sanitization_applied="YES" if actions else "NO",bytes=len(data)))
    if findings:
        write(OUT/"package_sanitization.json",dict(status="BLOCKED_PENDING_REVIEW",findings=findings,private_values_included=False))
        raise RuntimeError("Sensitive-content scan requires review; see metadata-only findings.")
    required=[
      "BANK_IDENTITY_VERIFICATION_REPORT.md","bank_identity_verification.csv","bank_operating_status.csv",
      "bank_classification_verification.csv","bank_profile_verification.csv","pangasinan_scope_verification.csv",
      "unresolved_bank_identity_review.csv","official_source_registry.csv","evidence_conflicts.csv","missing_information.csv",
      "proposed_operational_release.csv","validation_results.json","integrity_baseline.json","ROLLBACK.md"]
    for n in required:
        if "database/phase9/phase9a/"+n not in payload:raise RuntimeError("Required Phase 9A artifact omitted.")
    if not set(historical)<=set(payload):raise RuntimeError("Historical Phase 9A directory coverage incomplete.")
    # Findings contain metadata and hashes, never removed values.
    sanitation=dict(status="PASSED",actual_account_values_exported=False,credentials_or_session_secrets_included=False,
        redacted_files=redactions,sensitive_findings_after_sanitization=[],public_pdf_scope="Existing public BSP Factbook only; not a database dump.",
        exclusion_policy=["Protected backups and .local-backups contents","Environment/credential files and private account records",
          "Database dumps, virtual environments, caches, browser sessions and confidential logs",
          "Original DOCX documents with author metadata; comparison uses digests and text-equivalence booleans instead"],
        original_workspace_files_modified=False)
    payload["PACKAGE_SANITIZATION_REPORT.json"]=(json.dumps(sanitation,indent=2,ensure_ascii=False)+"\n").encode()
    package_readme="""# SatisBank Phase 9A external-review package

Read database/phase9/phase9a/final_review/PHASE9A_FINAL_REVIEW_REPORT.md first.
Then inspect the historical 17-section report and field-level bank evidence.

Current reconciliation: 25 checks passed / 0 failed. Historical Phase 9A validation remains 43 passed / 4 failed; those exact-baseline failures are explained, not erased. Current accepted users/preferences/saved banks are 7 / 2 / 1.

Separately authorized: users.address VARCHAR(255) NULL and eleven application files. All original account fields and banking data are preserved. Software deployment approval is not bank-evidence approval or Phase 9B authorization.

Historical documentation says three logos, saved variance JSON enumerates seven, and the accepted/current baseline contains twelve. These stages are separately documented. No content-equivalent filename rename is assumed.

One original Word file differs in OOXML package bytes; its exact original reference was located and all 294 paragraphs, nonempty Word text and external links match. Neither document nor lineage hash was rewritten.

All paths preserve their original project-relative structure. Supporting enhancement records and release-rule references are included; unrelated application/test copies are omitted.

Privacy: protected backups, real account values/password hashes, environment/configuration secrets, database dumps, browser sessions, virtual environments, caches and confidential logs are excluded. Public website scripts/nonces and local Windows user identifiers are removed from review copies where needed. See PACKAGE_SANITIZATION_REPORT.json.

PACKAGE_FILE_INVENTORY.csv contains actual packaged sizes and SHA-256 checksums. It excludes its own hash. Historical file inventories describe original workspace bytes and may differ for explicitly sanitized copies; use this package-level inventory to verify the ZIP.

Historical baseline/report/source files remain unchanged in the workspace. The additive final_review directory is the current reconciliation. Historical scripts/validate.py still targets the original exact baseline; do not interpret its old assumptions as a new current test. Local live verification requires the original protected snapshots and configured local application, deliberately excluded from this external package.

No human bank-evidence approval or live operational release is implied. Phase 9B has not started. Stop at external review and await explicit approval.
"""
    payload["PACKAGE_README.md"]=package_readme.encode("utf-8")
    manifest=[dict(relative_path=name,bytes=len(data),sha256=sha_bytes(data)) for name,data in sorted(payload.items())]
    manifest_bytes=csv_bytes(manifest)
    payload["PACKAGE_FILE_INVENTORY.csv"]=manifest_bytes
    temp=APP/("SatisBank_Phase9A_Review_Package."+uuid4().hex+".partial")
    try:
        with zipfile.ZipFile(temp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for name,data in sorted(payload.items()):z.writestr(name,data)
        with zipfile.ZipFile(temp) as z:
            crc=z.testzip();names=z.namelist()
            if crc is not None:raise RuntimeError("ZIP CRC error.")
            if len(names)!=len(set(names)) or any(forbidden(n) for n in names):raise RuntimeError("ZIP path/exclusion violation.")
            for row in manifest:
                data=z.read(row["relative_path"])
                if sha_bytes(data)!=row["sha256"] or len(data)!=row["bytes"]:raise RuntimeError("Member checksum mismatch.")
                if any(v.encode("utf-8") in data for v in private_values):raise RuntimeError("Private value found in final ZIP.")
            for n in names:
                if n.endswith((".md",".json",".csv",".html",".py",".txt")):
                    text=z.read(n).decode("utf-8-sig")
                    if any(pattern.search(text) for _,pattern in sensitive_patterns):raise RuntimeError("Final ZIP secret scan failed.")
        if ZIP.exists():raise RuntimeError("Target appeared during packaging; preserve it.")
        temp.rename(ZIP)
    finally:
        if temp.exists():temp.unlink()
    # Confirm all historical source files stayed intact after sanitizing archive copies.
    if any(sha_bytes((APP/n).read_bytes())!=h for n,h in historical.items()):raise RuntimeError("Historical source changed during packaging.")
    result=dict(status="VALID_READABLE_SANITIZED",archive_name=ZIP.name,archive_project_relative_path=ZIP.name,
        total_files=len(payload),archive_bytes=ZIP.stat().st_size,archive_sha256=sha_bytes(ZIP.read_bytes()),
        crc_valid=True,all_member_checksums_valid=True,required_phase9a_files_present=len(required),
        historical_phase9a_files_included=len(historical),historical_source_files_unchanged=True,
        sanitized_file_count=len(redactions),sensitive_scan_passed=True,real_user_records_included=False,
        protected_backups_included=False,environment_files_included=False,database_dumps_included=False,
        original_relative_structure_preserved=True,phase9b_started=False,verified_at_utc=datetime.now(timezone.utc).isoformat())
    write(OUT/"package_validation.json",result)
    write(OUT/"package_sanitization.json",sanitation)
    (OUT/"package_inventory.csv").write_bytes(manifest_bytes)
    write(OUT/"package_source_selection.json",dict(selected_sources=source_rows,archive_file_count=len(payload),
        nonrecursive_metadata_note="package validation/inventory generated after final ZIP are external; internal root manifest provides packaged-byte inventory."))
    print(json.dumps(result,indent=2))

if __name__=="__main__":make_package()
