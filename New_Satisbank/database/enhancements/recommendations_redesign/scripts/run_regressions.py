"""Run original unchanged account/auth/recommendation tests against a disposable restore."""
import os,subprocess,sys
from snapshot_recommendations import snapshot,OUT,APP
with snapshot.isolated() as name:
    env=dict(os.environ,SATISBANK_DB_NAME=name)
    result=subprocess.run([sys.executable,str(OUT/"scripts/regression_suite.py")],cwd=APP,env=env,
        stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (OUT/"validation/regression_output.txt").write_text(result.stdout,encoding="utf-8")
    print(result.stdout[-1200:])
    raise SystemExit(result.returncode)
