"""Run only after explicit schema approval. Never resets or reimports the database."""
import argparse,json,os,shutil,sys
from pathlib import Path
from datetime import datetime,timezone
from snapshot_rp import APP,PHASE,BASE,BACKUP,connection,fingerprint,sha,unpack

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply-approved",action="store_true",help="Confirm that the user explicitly approved the single nullable address column.")
    args=parser.parse_args()
    if not args.apply_approved:raise SystemExit("Review only. Explicit user approval is required before --apply-approved.")
    global BASE,BACKUP
    BASE=PHASE/"pre_deployment_integrity_baseline.json"
    BACKUP=APP/".local-backups/registration_profile/pre_deployment.dpapi"
    import snapshot_rp
    snapshot_rp.BASE=BASE;snapshot_rp.BACKUP=BACKUP
    base=json.loads(BASE.read_text())
    if sha(BACKUP)!=base["backup_sha256"]:raise RuntimeError("Protected backup checksum mismatch")
    unpack()  # Validate protected backup readability; never writes plaintext or executes its SQL.
    import csv,ast
    with (PHASE/"modified_files.csv").open(encoding="utf-8-sig") as f:inventory=list(csv.DictReader(f))
    for row in inventory:
        target=APP/row["relative_path"];candidate=PHASE/"proposed_files"/row["relative_path"]
        if not target.resolve().is_relative_to(APP.resolve()) or not candidate.resolve().is_relative_to((PHASE/"proposed_files").resolve()):raise RuntimeError("Unexpected target path")
        if sha(candidate)!=row["candidate_sha256"]:raise RuntimeError("Candidate changed since validation")
        if row["before_sha256"]:
            if not target.exists() or sha(target)!=row["before_sha256"]:raise RuntimeError("Live target changed; preserve edits and re-review")
        elif target.exists():raise RuntimeError("New target already exists; do not overwrite")
        if candidate.suffix==".py":ast.parse(candidate.read_text(encoding="utf-8"))
    with connection() as db:
        with db.cursor() as c:
            c.execute("SELECT DATABASE()")
            if c.fetchone()[0]!="satisbank_new":raise RuntimeError("Unexpected database")
            c.execute("SHOW COLUMNS FROM users LIKE 'address'")
            if c.fetchone():raise RuntimeError("Address already exists; inspect before applying")
        if fingerprint(db)!=base["objects"]:raise RuntimeError("Live records changed since backup; capture a fresh protected baseline before migration")
        db.rollback()
        with db.cursor() as c:
            c.execute("SELECT * FROM users ORDER BY id");cols=[x[0] for x in c.description];before=c.fetchall()
            c.execute("ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL")
            from snapshot_rp import quote
            c.execute("SELECT "+",".join(quote(k) for k in cols)+" FROM users ORDER BY id")
            if c.fetchall()!=before:raise RuntimeError("Existing account fields differ after migration; stop for investigation")
            c.execute("SELECT COUNT(*) FROM users WHERE address IS NOT NULL")
            if c.fetchone()[0]!=0:raise RuntimeError("Unexpected address backfill")
    # Schema is ready before publishing code that references address.
    for row in inventory:
        target=APP/row["relative_path"];target.parent.mkdir(parents=True,exist_ok=True)
        temp=target.with_name(target.name+".rp-pending")
        shutil.copy2(PHASE/"proposed_files"/row["relative_path"],temp)
        os.replace(temp,target)
    (PHASE/"deployment_state.json").write_text(json.dumps(dict(applied_at_utc=datetime.now(timezone.utc).isoformat(),
        approved_nullable_column_applied=True,application_files_applied=len(inventory),original_accounts_preserved=True,
        full_database_reset=False,phase9b_started=False),indent=2),encoding="utf-8")
    print("Approved nullable address column and reviewed application files applied. Restart the local server and run post-deployment read-only verification.")
if __name__=="__main__":main()
