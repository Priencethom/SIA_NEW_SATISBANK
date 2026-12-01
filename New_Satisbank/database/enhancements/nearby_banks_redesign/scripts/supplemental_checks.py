"""Focused controls, privacy and live-local GET verification."""
import sys,json,time,unittest,io
from urllib.request import build_opener,HTTPCookieProcessor,Request
from http.cookiejar import CookieJar
from snapshot_nearby import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from browser_driver import browser
from nearby_fixtures import populated,tiles
checks={}
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;client=app.test_client();client.get("/login")
    with client.session_transaction() as s:s["guest"]=True
    with populated(),tiles(app),browser(app,client) as (cmd,js,nav):
        cmd("Page.enable");cmd("Page.addScriptToEvaluateOnNewDocument",source="window.__calls=0;Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition(ok){__calls++;ok({coords:{latitude:16.04,longitude:120.33,accuracy:20}})}}})")
        cmd("Emulation.setDeviceMetricsOverride",width=390,height=844,deviceScaleFactor=1,mobile=True)
        nav("/nearby-banks");time.sleep(.3)
        def check(n,e):checks[n]=bool(js(e))
        def click(s):js("document.querySelector("+json.dumps(s)+").click()");time.sleep(.1)
        def setval(s,v,event="change"):js("(()=>{let e=document.querySelector("+json.dumps(s)+");e.value="+json.dumps(v)+";e.dispatchEvent(new Event("+json.dumps(event)+",{bubbles:true}))})()");time.sleep(.15)
        check("mobile map allows page scrolling","document.querySelector('#nb-map').style.touchAction==='pan-y'")
        click("[data-nb-drag]")
        check("mobile explicit dragging enabled","document.querySelector('[data-nb-drag]').getAttribute('aria-pressed')==='true'&&document.querySelector('#nb-map').style.touchAction==='none'")
        click("[data-nb-drag]")
        check("mobile dragging restored to page scrolling","document.querySelector('#nb-map').style.touchAction==='pan-y'")
        click("[data-nb-expand]")
        check("mobile expanded map fits viewport","document.querySelector('.nb-map-card').getBoundingClientRect().width<=innerWidth&&document.querySelector('#nb-map').clientHeight>160")
        js("(()=>{let a=[...document.querySelector('.nb-map-card').querySelectorAll('button:not(:disabled),a[href],[tabindex=\"0\"]')].filter(e=>e.getClientRects().length);a[a.length-1].focus()})()")
        cmd("Input.dispatchKeyEvent",type="keyDown",key="Tab",code="Tab",windowsVirtualKeyCode=9)
        check("expanded map forward focus trap","document.querySelector('.nb-map-card').contains(document.activeElement)")
        cmd("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
        click("#nb-detect")
        check("no coordinate storage","localStorage.length===0&&sessionStorage.length===0")
        check("no precise GPS in application URL","!location.search.includes('16.04')&&!location.search.includes('120.33')")
        check("straight line disclosure","document.querySelector('[data-nb-filters]').textContent.includes('straight-line estimate')")
        check("unavailable ratings N A","[...document.querySelectorAll('.nb-rating')].every(e=>e.textContent.includes('N/A'))")
        setval("#nb-sort","az");a=js("[...document.querySelectorAll('[data-nb-branch]')].map(e=>e.dataset.nbBranch)")
        setval("#nb-sort","za");b=js("[...document.querySelectorAll('[data-nb-branch]')].map(e=>e.dataset.nbBranch)")
        checks["alphabetical both directions"]=a==list(reversed(b))
        click('input[type=radio][value=manual]')
        setval("#nb-locality-search","dag","input")
        check("manual locality partial search","document.querySelector('#nb-location-locality').options.length===2")
        setval("#nb-location-locality","LGU-02")
        check("manual choices synchronized","document.querySelector('#nb-filter-locality').value==='LGU-02'&&document.querySelectorAll('[data-nb-branch]').length===3")
        setval("#nb-filter-locality","LGU-04")
        check("manual filter selection synchronized","document.querySelector('#nb-location-locality').value==='LGU-04'")
        # Search currently hid LGU-04; synchronization must restore canonical selection.
        click('input[type=radio][value=current]');click("#nb-detect");nav("/nearby-banks");time.sleep(.2)
        check("reload clears GPS not auto requested","__calls===0&&document.querySelector('[data-nb-location-info]').hidden&&document.querySelector('#nb-radius').disabled")
# Existing encoding tests, recorded rather than console-only.
import test_template_encoding
result=unittest.TextTestRunner(stream=io.StringIO(),verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(test_template_encoding))
checks["existing four encoding tests"]=result.wasSuccessful()
(OUT/"validation/encoding_results.json").write_text(json.dumps(dict(tests=result.testsRun,passed=result.testsRun-len(result.errors)-len(result.failures),failed=len(result.errors)+len(result.failures)),indent=2),encoding="utf-8")
for port in (5000,5001):
    for host in ("localhost","127.0.0.1"):
        op=build_opener(HTTPCookieProcessor(CookieJar()));origin=f"http://{host}:{port}"
        # Existing explicit guest endpoint sets only a guest session.
        from bs4 import BeautifulSoup
        from urllib.parse import urlencode
        with op.open(origin+"/login") as r:token=BeautifulSoup(r.read(),"html.parser").select_one("input[name=csrf_token]")["value"]
        with op.open(origin+"/guest",data=urlencode(dict(csrf_token=token)).encode()) as r:r.read()
        for path in ("/nearby-banks","/nearby-banks?mode=manual&locality=LGU-02"):
            with op.open(origin+path) as r:body=r.read();checks[f"live GET {host}:{port}{path}"]=r.status==200 and b"data-nearby-banks" in body and b"nb-data" in body
out=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,scope="Fictional browser fixtures; live guest-session setup (session cookie only), then read-only GETs; existing four encoding tests.")
(OUT/"validation/supplemental_results.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print("Supplemental",out["passed"],"passed;",out["failed"],"failed")
if out["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
