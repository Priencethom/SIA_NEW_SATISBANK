"""Before/after browser captures: fictional isolated accounts, password fields always empty."""
import sys,json,time,base64
from snapshot_profile import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from fixtures import create,client_for
from browser_driver import browser,VIEWPORTS
def capture(phase):
    checks={};shell={};folder=OUT/"screenshots"/phase;folder.mkdir(parents=True,exist_ok=True)
    with snapshot.isolated() as name:
        DB_CONFIG["database"]=name
        accounts={kind:create(name,kind)[0] for kind in ("existing","prospective")}
        for engine in (("edge",) if phase=="before" else ("edge","chrome")):
            for kind,user in accounts.items():
                with browser(app,client_for(app,user),engine=engine) as (cmd,js,nav):
                    cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
                    for width,height in VIEWPORTS:
                        cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                        for state,path in (("complete","/profile"),("edit","/profile?edit=1"),("password","/profile?password=1")):
                            nav(path);time.sleep(.2);key=f"{engine}-{kind}-{width}-{state}"
                            checks[key+" standards no overflow"]=js("document.compatMode==='CSS1Compat'&&document.documentElement.scrollWidth<=innerWidth+1")
                            shell[key]=js("['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,font:c.fontFamily,background:c.backgroundColor}})")
                            checks[key+" password values absent"]=js("[...document.querySelectorAll('input[type=password]')].every(e=>!e.value)")
                            if phase=="after":
                                checks[key+" white cards"]=js("[...document.querySelectorAll('[data-profile-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                                checks[key+" unique IDs"]=js("(()=>{const a=[...document.querySelectorAll('[id]')].map(e=>e.id);return a.length===new Set(a).size})()")
                                checks[key+" all 21 requirements"]=js("new Set([...document.querySelectorAll('[data-profile-requirement]')].flatMap(e=>e.dataset.profileRequirement.split(' '))).size===21")
                                checks[key+" real initials"]=js("document.querySelector('[data-profile-initials]').textContent.trim()==='PT'")
                                if state!="complete":
                                    checks[key+" native white modal"]=js("document.querySelector('dialog[open]')!==null&&getComputedStyle(document.querySelector('dialog[open]')).backgroundColor==='rgb(255, 255, 255)'")
                                js("(()=>{let e=document.createElement('aside');e.textContent='ISOLATED FICTIONAL PROFILE / PREFERENCE TEST ACCOUNT';e.style='position:fixed;bottom:0;left:0;right:0;z-index:99999;background:#fff1c2;padding:6px;text-align:center;font:11px sans-serif';document.body.append(e)})()")
                            size=cmd("Page.getLayoutMetrics")["cssContentSize"]
                            shot=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                            (folder/(key+".png")).write_bytes(base64.b64decode(shot["data"]))
                            if phase=="after" and kind=="existing" and engine=="edge" and width==1366 and state=="complete":
                                for part in ("personal","preferences","settings"):
                                    rect=js("(()=>{let r=document.querySelector('[data-profile-section="+part+"]').getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,width:r.width,height:r.height,scale:1}})()")
                                    detail=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=rect)
                                    (folder/(part+"_1366.png")).write_bytes(base64.b64decode(detail["data"]))
    (OUT/"validation").mkdir(exist_ok=True)
    result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,shell=shell)
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,result["passed"],"passed;",result["failed"],"failed")
    if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
if __name__=="__main__":capture(sys.argv[1])
