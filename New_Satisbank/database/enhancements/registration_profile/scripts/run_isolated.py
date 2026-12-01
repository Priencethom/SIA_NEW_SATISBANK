"""Restore the protected snapshot into a unique test DB; migrate/test only there."""
import json,os,subprocess,sys
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
import snapshot_rp
snapshot_rp.BASE=OUT/"pre_deployment_integrity_baseline.json"
snapshot_rp.BACKUP=OUT.parents[2]/".local-backups/registration_profile/pre_deployment.dpapi"
from snapshot_rp import isolated
with isolated() as name:
    from snapshot_rp import connection,quote,BASE
    with connection(name) as db,db.cursor() as c:
        c.execute("SELECT * FROM users")
        original_columns=[x[0] for x in c.description]
        original_rows=c.fetchall()
        c.execute("ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL")
        c.execute("SELECT COUNT(*),SUM(address IS NULL) FROM users")
        total,nulls=c.fetchone()
        if total!=7 or nulls!=7:raise RuntimeError("Restored baseline or nullable address preservation differs")
        c.execute("SELECT "+",".join(quote(k) for k in original_columns)+" FROM users")
        if c.fetchall()!=original_rows:raise RuntimeError("Existing account values changed during isolated migration")
    (OUT/"validation/isolated_migration.json").write_text(json.dumps(dict(database_scope="unique disposable satisbank_rp_test_*",test_database_migration_only=True,source="verified protected pre-deployment snapshot",existing_users=total,existing_users_with_null_address=int(nulls),preserved=True,all_original_account_fields_preserved=True),indent=2),encoding="utf-8")
    env=dict(os.environ,SATISBANK_DB_NAME=name)
    if "--browser-only" not in sys.argv:
        result=subprocess.run([sys.executable,str(OUT/"scripts/post_deployment_tests.py")],env=env)
        if result.returncode:raise SystemExit(result.returncode)
    result=subprocess.run([sys.executable,str(OUT/"scripts/post_deployment_browser.py")],env=env)
    raise SystemExit(result.returncode)
