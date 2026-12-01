"""Native link, keyboard and guard checks in temporary Edge/Chrome sessions."""
import sys,json,time,secrets
from werkzeug.security import generate_password_hash
from snapshot_how import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from browser_driver import browser
from icon_fixture import cached_icons
checks={};versions={}
def wait(js,path):
    for _ in range(120):
        if js("document.readyState==='complete'&&location.pathname==="+json.dumps(path)):return True
        time.sleep(.1)
    return False
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;app.testing=True
    with snapshot.connection(name) as db,db.cursor() as cur:
        cur.execute("INSERT INTO users(username,full_name,email,password,onboarding_completed,session_version) VALUES(%s,'How Navigation Test',%s,%s,1,1)",("how-nav-"+secrets.token_hex(5),"how-nav-"+secrets.token_hex(5)+"@example.invalid",generate_password_hash(secrets.token_urlsafe(24))))
        uid=cur.lastrowid;db.commit();before=snapshot.fingerprint(db)
    client=app.test_client()
    with client.session_transaction() as s:s.update(user_id=uid,user="How Navigation Test",session_version=1)
    for engine in ("edge","chrome"):
        with cached_icons(app),browser(app,client,engine) as (cmd,js,nav):
            cmd("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
            versions[engine]=cmd("Browser.getVersion")["product"];nav("/how-it-works")
            links=js("[...document.querySelectorAll('[data-how-navigation]')].map(e=>({key:e.dataset.howNavigation,href:e.getAttribute('href')}))")
            js("document.querySelector('[data-how-navigation]').focus()")
            cmd("Input.dispatchKeyEvent",type="keyDown",key="Tab",code="Tab",windowsVirtualKeyCode=9)
            cmd("Input.dispatchKeyEvent",type="keyUp",key="Tab",code="Tab",windowsVirtualKeyCode=9)
            checks[engine+" visible keyboard focus"]=js("getComputedStyle(document.activeElement).outlineStyle==='solid'&&parseFloat(getComputedStyle(document.activeElement).outlineWidth)>=2")
            checks[engine+" keyboard Tab follows card order"]=js("document.activeElement.dataset.howNavigation==='comparison'")
            cmd("Input.dispatchKeyEvent",type="keyDown",key="Enter",code="Enter",windowsVirtualKeyCode=13)
            cmd("Input.dispatchKeyEvent",type="keyUp",key="Enter",code="Enter",windowsVirtualKeyCode=13)
            checks[engine+" keyboard Enter navigates"]=wait(js,"/comparison")
            for link in links:
                nav("/how-it-works")
                js("document.querySelector('[data-how-navigation="+link["key"]+"]').click()")
                checks[engine+" native card "+link["key"]]=wait(js,link["href"]) and js("document.compatMode==='CSS1Compat'&&document.querySelector('.top-header')!==null")
            for path in ("/privacy-policy","/terms-and-conditions"):
                nav("/how-it-works");js("document.querySelector('a[href="+json.dumps(path)+"]').click()")
                checks[engine+" native legal "+path]=wait(js,path)
            nav("/how-it-works")
            js("[...document.querySelectorAll('a')].find(e=>e.textContent.trim().startsWith('View My Profile')).click()")
            checks[engine+" native optional Profile link"]=wait(js,"/profile")
            checks[engine+" no inline action handlers"]=js("!document.querySelector('.how-it-works-content [onclick]')")
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as s:s["guest"]=True
    with cached_icons(app),browser(app,guest,"edge") as (cmd,js,nav):
        for key in ("profile","saveBanks"):
            nav("/how-it-works");js("document.querySelector('[data-how-navigation="+key+"]').click()")
            checks["guest "+key+" preserves login gate"]=wait(js,"/login")
    with snapshot.connection(name) as db:checks["navigation preserves restored database"]=snapshot.fingerprint(db)==before
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,versions=versions,
    scope="Temporary account in disposable restored database; native card/keyboard/optional/legal link interaction. Existing guest login guards checked. No live account mutation, public external navigation or browser profile reused.")
(OUT/"validation/navigation_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Navigation",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
