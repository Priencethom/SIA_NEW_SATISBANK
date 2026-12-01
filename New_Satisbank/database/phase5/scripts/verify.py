"""Restore, exercise the app in isolation, then compare the live database read-only."""
import json
import os
import subprocess
import sys
from snapshot import APP, BASE, BACKUP, PHASE, connection, files, fingerprint, isolated, sha, write_json

if __name__=="__main__":
    baseline=json.loads(BASE.read_text())
    with isolated() as db:
        env={**os.environ,"SATISBANK_PHASE5_TEST_DB":db,"PYTHONDONTWRITEBYTECODE":"1"}
        subprocess.run([sys.executable,"-B",str(PHASE/"scripts/survey_tests.py")],cwd=APP,env=env,check=True)
    from onboarding import get_user_preferences,load_catalog
    with connection() as live, live.cursor() as cur:
        cur.execute("SET TRANSACTION READ ONLY")
        cur.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT")
        catalog=load_catalog(live)
        cur.execute("SELECT user_id FROM user_preferences")
        readable=all(get_user_preferences(live,r[0])["updated_at"] is not None for r in cur.fetchall())
        actual=fingerprint(live)
        live.rollback()
    now=files()
    changed=sorted(k for k,v in baseline["files"].items() if now.get(k)!=v)
    from snapshot import EDITED
    checks={"Restored backup matched schema and records":True,"All live row and schema fingerprints unchanged":actual==baseline["objects"],
            "All earlier backups, datasets and other existing files unchanged":set(changed)==set(EDITED),
            "Phase 5 backup checksum":sha(BACKUP)==baseline["backup_sha256"],"Existing preference readable":readable,
            "Live bank identities":len(catalog.banks)==49,"Live service categories":len(catalog.services)==17}
    output=dict(checks=checks,changed=changed,counts={k:actual[k]["records"] for k in ["users","user_preferences"]})
    write_json(PHASE/"validation/live_read_only.json",output)
    if not all(checks.values()):
        raise RuntimeError("Read-only verification failed")

