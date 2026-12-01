"""Original actual guest header/dropdown before app changes."""
import sys,json,base64,time
from snapshot_notifications import APP,OUT
sys.path.insert(0,str(APP))
from app import app
from browser_driver import browser
from icon_fixture import cached_icons
client=app.test_client();client.get("/login")
with client.session_transaction() as s:s["guest"]=True
states={}
with cached_icons(app),browser(app,client) as (cmd,js,nav):
    for w,h in ((1920,1080),(1366,768),(1280,720),(768,1024),(390,844),(360,800)):
        cmd("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=w<600);nav("/dashboard");time.sleep(.2)
        states[str(w)]=js("(()=>{let rect=s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {x:r.x,y:r.y,width:r.width,height:r.height,background:c.backgroundColor,font:c.fontFamily}};return {header:rect('.top-header'),bell:rect('#notificationButton'),profile:rect('.profile-chip'),main:rect('.main-content'),sidebarHTML:document.querySelector('.sidebar').outerHTML,titleHTML:document.querySelector('.header-page-info').outerHTML,profileHTML:document.querySelector('.profile-chip').outerHTML}})()")
        for state in ("closed","open"):
            if state=="open":js("document.querySelector('#notificationButton').click()");time.sleep(.25)
            r=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=False)
            (OUT/f"screenshots/before/edge_{w}_{state}.png").write_bytes(base64.b64decode(r["data"]))
(OUT/"validation/before_browser.json").write_text(json.dumps(dict(states=states),indent=2),encoding="utf-8")
print("12 actual before screenshots captured.")
