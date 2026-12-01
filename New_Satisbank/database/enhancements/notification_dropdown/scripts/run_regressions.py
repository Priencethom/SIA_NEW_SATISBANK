"""Repeat preserved account/auth/matching regressions with proposed notifications enabled in isolation."""
import sys,os,subprocess
from snapshot_notifications import snapshot,APP,OUT
from fixtures_notifications import migrate
with snapshot.isolated() as name:
    migrate(name)
    env=dict(os.environ,SATISBANK_DB_NAME=name,SATISBANK_NOTIFICATIONS_ENABLED="1")
    r=subprocess.run([sys.executable,str(OUT/"scripts/regression_suite.py")],cwd=APP,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (OUT/"validation/regression_output.txt").write_text(r.stdout,encoding="utf-8")
    print(r.stdout[-700:])
    raise SystemExit(r.returncode)
