"""Local origin and source compatibility checks; no live authenticated mutations."""
import sys,json,ast,subprocess,time
from urllib.request import urlopen,Request
from snapshot_bookmarks import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from fixtures import create,client_for
from browser_driver import browser
from bank_profile_data import directory
checks={};versions={}
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;user,_=create(name)
    with snapshot.connection(name) as db:
        checks["original 43 bank inventory preserved"]=len(directory(db))==43
    for engine in ("edge","chrome"):
        with browser(app,client_for(app,user),engine=engine,host="localhost") as (cmd,js,nav):
            nav("/save-banks");time.sleep(.2)
            checks[engine+" localhost Bookmarks"]=js("location.hostname==='localhost'&&document.querySelector('[data-bookmarks]')!==null")
            checks[engine+" page typography inherited"]=js("getComputedStyle(document.querySelector('[data-bookmarks]')).fontFamily.includes('Arial')")
            versions[engine]=cmd("Browser.getVersion")["product"]
for host in ("127.0.0.1","localhost"):
    for port in (5000,5001):
        origin=f"http://{host}:{port}"
        with urlopen(origin+"/save-banks",timeout=10) as r:
            checks[host+str(port)+" private page redirects to login"]=r.status==200 and "/login" in r.url
        with urlopen(origin+"/static/js/bookmarks.js",timeout=10) as r:
            checks[host+str(port)+" new JS served"]=r.status==200 and b'fetch(form.getAttribute("action")' in r.read()
        with urlopen(origin+"/static/css/6-general/bookmarks.css",timeout=10) as r:
            checks[host+str(port)+" scoped CSS served"]=r.status==200 and b".bookmarks-content" in r.read()
for path in ("modules.py","auth.py","module_data.py","comparison_store.py","comparison_data.py","dashboard_data.py","bookmarks_data.py"):
    try:ast.parse((APP/path).read_text(encoding="utf-8"));checks["Python syntax "+path]=True
    except SyntaxError:checks["Python syntax "+path]=False
for path in ("bookmarks.js","bank_profile.js","comparison.js","recommendations.js","dashboard.js"):
    checks["JS syntax "+path]=subprocess.run(["node","--check",str(APP/"static/js"/path)],capture_output=True).returncode==0
result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,versions=versions,
 scope="Isolated localhost browser accounts; live anonymous login/static GETs only. No live test account or persistence mutations.")
(OUT/"validation/supplemental_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Supplemental",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
