"""Run isolated module and authentication tests, then verify the live database read-only."""
import json
import os
import subprocess
import sys
from snapshot import APP,BASE,BACKUP,PHASE,connection,files,fingerprint,isolated,sha,write_json

if __name__=="__main__":
    base=json.loads(BASE.read_text())
    with isolated() as name:
        env={**os.environ,"SATISBANK_PHASE6_TEST_DB":name,"PYTHONDONTWRITEBYTECODE":"1"}
        subprocess.run([sys.executable,"-B",str(PHASE/"scripts/module_tests.py")],env=env,cwd=APP,check=True)
    with connection() as live,live.cursor() as cur:
        cur.execute("SET TRANSACTION READ ONLY")
        cur.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT")
        actual=fingerprint(live)
        live.rollback()
    current=files()
    modified={p for p,h in base["files"].items() if current.get(p)!=h}
    checks={"All live records and object definitions preserved":actual==base["objects"],
            "Phase 6 encrypted archive checksum":sha(BACKUP)==base["backup_sha256"],
            "Datasets and previous phase artifacts preserved":all(current.get(p)==h for p,h in base["files"].items() if p.startswith(("datasets/","database/",".local-backups/")))}
    write_json(PHASE/"validation/live_integrity.json",dict(checks=checks,modified=sorted(modified),
                users_before=base["objects"]["users"]["records"],users_after=actual["users"]["records"],
                preferences_before=base["objects"]["user_preferences"]["records"],preferences_after=actual["user_preferences"]["records"]))
    if not all(checks.values()):
        raise RuntimeError("Live integrity check failed")
