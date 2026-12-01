"""Template/encoding/local-origin checks and sanitized artifact inspection."""
import sys,ast,json,io,unittest,subprocess,re,time
from urllib.request import urlopen
from snapshot_profile import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from fixtures import create,client_for
from browser_driver import browser
checks={};versions={}
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;user,_=create(name)
    for engine in ("edge","chrome"):
        with browser(app,client_for(app,user),engine=engine,host="localhost") as (cmd,js,nav):
            nav("/profile");time.sleep(.2)
            checks[engine+" localhost Profile"]=js("location.hostname==='localhost'&&!!document.querySelector('[data-profile]')")
            versions[engine]=cmd("Browser.getVersion")["product"]
for host in ("127.0.0.1","localhost"):
    for port in (5000,5001):
        origin=f"http://{host}:{port}"
        with urlopen(origin+"/profile",timeout=10) as r:checks[host+str(port)+" private profile login guard"]=r.status==200 and "/login" in r.url
        with urlopen(origin+"/static/js/profile.js",timeout=10) as r:checks[host+str(port)+" current Profile JS"]=b"data-profile-password" in r.read()
        with urlopen(origin+"/static/css/6-general/profile.css",timeout=10) as r:checks[host+str(port)+" scoped CSS"]=b".profile-content" in r.read()
for file in ("profile_data.py","modules.py","auth.py","account_profile.py"):
    try:ast.parse((APP/file).read_text(encoding="utf-8"));checks["Python syntax "+file]=True
    except SyntaxError:checks["Python syntax "+file]=False
checks["Profile JS syntax"]=subprocess.run(["node","--check",str(APP/"static/js/profile.js")],capture_output=True).returncode==0
js=(APP/"static/js/profile.js").read_text(encoding="utf-8")
checks["no credential storage or console logging"]=all(v not in js for v in ("localStorage","sessionStorage","console.log"))
import test_template_encoding
stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(test_template_encoding))
(OUT/"validation/encoding_output.txt").write_text(stream.getvalue(),encoding="utf-8")
(OUT/"validation/encoding_results.json").write_text(json.dumps(dict(tests=r.testsRun,passed=r.testsRun-len(r.errors)-len(r.failures),failed=len(r.errors)+len(r.failures)),indent=2),encoding="utf-8")
checks["all four existing template encoding checks"]=r.wasSuccessful()
checks["no credential hash values in test outputs"]=all(not re.search(r"(?:scrypt|pbkdf2):\d",p.read_text(encoding="utf-8")) for p in (OUT/"validation").glob("*") if p.suffix in (".json",".txt"))
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,versions=versions,
 policy="Isolated localhost browser fixtures; live anonymous/static GETs only. No live profile data retrieval or mutation test account.")
(OUT/"validation/supplemental_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Supplemental",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
