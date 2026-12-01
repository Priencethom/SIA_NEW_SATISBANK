"""Restore a disposable database, test the algorithm and app, then inspect live data read-only."""
import json
import os
import subprocess
import sys
from snapshot import APP,BASE,BACKUP,PHASE,connection,files,fingerprint,isolated,sha,write_json

if __name__=="__main__":
    base=json.loads(BASE.read_text())
    with isolated() as name:
        env={**os.environ,"SATISBANK_PHASE8_TEST_DB":name,"PYTHONDONTWRITEBYTECODE":"1"}
        subprocess.run([sys.executable,"-B",str(PHASE/"scripts/run_tests.py")],cwd=APP,env=env,check=True)
    from recommendation_engine import recommend
    with connection() as live,live.cursor() as cur:
        cur.execute("SET TRANSACTION READ ONLY")
        cur.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT")
        cur.execute("SELECT user_id FROM user_preferences")
        users=[r[0] for r in cur.fetchall()]
        readiness=[{"state":r["state"],"eligible":r["eligible_banks"],"results":len(r["results"])}
                   for r in (recommend(live,user) for user in users)]
        actual=fingerprint(live)
        live.rollback()
    current=files()
    changed=sorted(p for p,h in base["files"].items() if current.get(p)!=h)
    checks={"Database records and schema preserved":actual==base["objects"],
            "Previous phase artifacts and datasets preserved":all(current.get(p)==h for p,h in base["files"].items()
                if p.startswith(("database/","datasets/",".local-backups/"))),
            "Phase 8 backup checksum":sha(BACKUP)==base["backup_sha256"],
            "No live candidates or recommendations":all(r["eligible"]==0 and r["results"]==0 for r in readiness)}
    write_json(PHASE/"validation/live_integrity.json",dict(checks=checks,readiness=readiness,modified=changed,
                users_before=base["objects"]["users"]["records"],users_after=actual["users"]["records"],
                preferences_before=base["objects"]["user_preferences"]["records"],preferences_after=actual["user_preferences"]["records"]))
    if not all(checks.values()):
        raise RuntimeError("Live integrity checks failed")


    from database_assessment import assess
    assess()
