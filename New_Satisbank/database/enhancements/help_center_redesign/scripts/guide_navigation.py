"""Native guide links through the existing guest access controls, no DB inserts."""
import sys,time,json
from snapshot_help import APP,OUT
sys.path.insert(0,str(APP))
from app import app
from browser_driver import browser
from icon_fixture import cached_icons
from help_center_data import GUIDES
checks={};client=app.test_client();client.get("/login")
with client.session_transaction() as s:s["guest"]=True
with app.test_request_context():urls={k:__import__("flask").url_for(endpoint) for k,i,t,d,endpoint,a,steps in GUIDES}
for engine in ("edge","chrome"):
    with cached_icons(app),browser(app,client,engine) as (cmd,js,nav):
        for ident,icon,title,description,endpoint,action,steps in GUIDES:
            nav("/help-support")
            js("document.querySelector('[data-help-guide="+ident+"]').open=true;document.querySelector('[data-help-guide="+ident+"] .hc-guide-action').click()")
            expected="/login" if endpoint in ("profile","saveBanks") else urls[ident]
            for _ in range(100):
                if js("document.readyState==='complete'&&location.pathname==="+json.dumps(expected)):break
                time.sleep(.1)
            checks[engine+" guide "+ident]=js("location.pathname")==expected
        nav("/help-support")
        js("document.querySelectorAll('.hc-issue')[13].open=true;document.querySelectorAll('.hc-issue')[13].querySelector('a').click()")
        for _ in range(100):
            if js("location.pathname==='/dashboard'&&document.readyState==='complete'"):break
            time.sleep(.1)
        checks[engine+" troubleshooting Dashboard"]=js("location.pathname")=="/dashboard"
r=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,scope="Actual native guide navigation in Edge/Chrome. Existing guest Profile/Bookmarks destinations correctly lead to login; authenticated destinations separately checked in isolated functional suite.")
(OUT/"validation/guide_navigation_results.json").write_text(json.dumps(r,indent=2),encoding="utf-8")
print("Guide navigation",r["passed"],"passed;",r["failed"],"failed")
if r["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
