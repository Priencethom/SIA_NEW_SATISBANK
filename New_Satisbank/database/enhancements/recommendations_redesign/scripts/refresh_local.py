"""Reload only verified existing intended-project listeners on localhost 5000/5001."""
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
        process=psutil.Process(pid)
        scripts=[Path(arg).resolve() for arg in process.cmdline() if arg.endswith(".py")]
        if len(scripts)!=1 or not scripts[0].is_relative_to(APP) or scripts[0].name not in ("app.py","refresh_local.py","serve_analytics.py","serve_comparison.py","serve_recommendations.py"):
            raise RuntimeError("Unrelated listener found; will not stop it")
        processes[pid]=process
for process in processes.values():
    process.terminate();process.wait(timeout=10)
for port in sorted(listeners):
    with (OUT/f"validation/server_{port}.log").open("ab") as output:
        proc=subprocess.Popen([sys.executable,str(OUT/"scripts/serve_recommendations.py"),"--port",str(port)],cwd=APP,
            stdout=output,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    print("Refreshed verified local Recommendations checkout on",port,"PID",proc.pid)
time.sleep(1)
