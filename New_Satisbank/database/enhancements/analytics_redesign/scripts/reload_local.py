"""Reload only verified intended-checkout listeners on the existing two local ports."""
import subprocess,sys,time
from pathlib import Path
import psutil
APP=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parents[1]
listeners={}
for connection in psutil.net_connections(kind="tcp"):
    if connection.status=="LISTEN" and connection.laddr.ip=="127.0.0.1" and connection.laddr.port in (5000,5001):
        listeners.setdefault(connection.laddr.port,set()).add(connection.pid)
if set(listeners)!={5000,5001}:raise RuntimeError("Both existing local ports must be identified")
processes={}
for ids in listeners.values():
    for pid in ids:
        process=psutil.Process(pid);args=process.cmdline()
        scripts=[Path(s).resolve() for s in args if s.endswith(".py")]
        if len(scripts)!=1 or not scripts[0].is_relative_to(APP) or scripts[0].name not in ("app.py","serve_comparison.py","serve_analytics.py"):
            raise RuntimeError("An unrelated listener exists; do not stop it")
        processes[pid]=process
# Validate every listener before stopping any process. Windows can retain multiple
# SO_REUSEADDR listeners for the same port; all must be accounted for.
for process in processes.values():
    process.terminate();process.wait(timeout=10)
for port in sorted(listeners):
    with (OUT/f"validation/server_{port}.log").open("ab") as output:
        new=subprocess.Popen([sys.executable,str(OUT/"scripts/serve_analytics.py"),"--port",str(port)],
            cwd=APP,stdout=output,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    print("Reloaded verified local checkout on",port,"PID",new.pid)
time.sleep(1)
