"""Refresh only positively identified local SatisBank Flask listeners."""
from pathlib import Path
import json,psutil
APP=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parents[1]
servers=[]
for c in psutil.net_connections("tcp"):
    if c.status!="LISTEN" or c.laddr.ip!="127.0.0.1" or c.laddr.port not in (5000,5001):continue
    p=psutil.Process(c.pid);args=p.cmdline()
    if not args or "python" not in Path(args[0]).name.lower():raise RuntimeError("Unrecognized local listener")
    source=next((Path(arg) if Path(arg).is_absolute() else Path(p.cwd())/arg for arg in args[1:] if arg.endswith(".py")),None)
    if not source:raise RuntimeError("Unrecognized source")
    source=source.resolve()
    allowed={APP/"app.py",APP/"database/enhancements/notification_dropdown/scripts/serve_notifications.py",APP/"database/enhancements/help_center_redesign/scripts/serve_help.py",APP/"database/enhancements/how_it_works_redesign/scripts/serve_how.py",APP/"database/enhancements/profile_redesign/scripts/serve_profile.py",APP/"database/enhancements/nearby_banks_redesign/scripts/serve_nearby.py",APP/"database/enhancements/bookmarks_redesign/scripts/serve_bookmarks.py"}
    if source not in {x.resolve() for x in allowed}:raise RuntimeError("Unrelated service preserved")
    if p.pid not in {s["pid"] for s in servers}:servers.append(dict(pid=p.pid,port=c.laddr.port,script=source.relative_to(APP).as_posix()))
for item in servers:
    p=psutil.Process(item["pid"]);p.terminate()
    try:p.wait(timeout=10)
    except psutil.TimeoutExpired:raise RuntimeError("Identified server did not exit")
(OUT/"validation/local_refresh.json").write_text(json.dumps(dict(stopped=servers,scope="Only exact recognized SatisBank sources on loopback 5000/5001; no DB service restart or record mutation."),indent=2),encoding="utf-8")
print("Refreshed",len(servers),"identified local Flask processes; ready for new launchers")
