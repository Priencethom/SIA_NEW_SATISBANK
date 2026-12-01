"""Refresh only verified intended-checkout local listeners; no application edits."""
import argparse,os,subprocess,sys,time
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--port",type=int)
    args=parser.parse_args()
    if args.port:
        sys.path.insert(0,str(APP))
        from app import app
        assert Path(app.root_path).resolve()==APP.resolve()
        app.run(host="127.0.0.1",port=args.port,debug=False,use_reloader=False)
        return
    import psutil
    listeners={}
    for conn in psutil.net_connections(kind="tcp"):
        if conn.status=="LISTEN" and conn.laddr.ip=="127.0.0.1" and conn.laddr.port in (5000,5001):
            listeners.setdefault(conn.laddr.port,set()).add(conn.pid)
    processes={}
    for ids in listeners.values():
        for pid in ids:
            process=psutil.Process(pid)
            scripts=[Path(s).resolve() for s in process.cmdline() if s.endswith(".py")]
            if len(scripts)!=1 or not scripts[0].is_relative_to(APP) or scripts[0].name not in ("app.py","serve_analytics.py","serve_comparison.py","refresh_local.py"):
                raise RuntimeError("Unrelated process on local port; will not stop it")
            processes[pid]=process
    for process in processes.values():
        process.terminate();process.wait(timeout=10)
    for port in sorted(listeners):
        with (OUT/f"server_{port}.log").open("ab") as output:
            process=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),"--port",str(port)],cwd=APP,
                stdout=output,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        print("Refreshed verified app template cache on port",port,"PID",process.pid)
    time.sleep(1)
if __name__=="__main__":main()
