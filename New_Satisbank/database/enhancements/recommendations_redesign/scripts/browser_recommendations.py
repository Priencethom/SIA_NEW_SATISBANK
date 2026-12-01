"""Fresh-profile matching Recommendations screens; no live account mutation."""
import base64,json,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
sys.path.insert(0,str(APP/"database/enhancements/dashboard_redesign/scripts"))
from browser_dashboard import browser,VIEWPORTS

def capture(app,clients,phase):
    checks={};shell={};out=OUT/"screenshots"/phase;out.mkdir(parents=True,exist_ok=True)
    for state,client in clients.items():
        with browser(app,client) as (command,js,nav):
            command("Page.bringToFront");command("Emulation.setFocusEmulationEnabled",enabled=True)
            for width,height in VIEWPORTS:
                command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                nav("/recommendations");time.sleep(.2)
                key=f"{width}-{state}"
                shell[key]=js("['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,font:c.fontFamily,background:c.backgroundColor,color:c.color}})")
                size=command("Page.getLayoutMetrics")["cssContentSize"]
                shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                (out/f"{state}_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                checks[key+" no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                checks[key+" standards mode"]=js("document.compatMode==='CSS1Compat'")
                if phase!="before":
                    checks[key+" white main cards"]=js("[...document.querySelectorAll('[data-rec-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                    checks[key+" thirteen requirements"]=js("new Set([...document.querySelectorAll('[data-rec-section]')].flatMap(e=>e.dataset.recSection.split(' '))).size===13")
                    checks[key+" directory and service choices"]=js("document.querySelector('#rec-bank').options.length===44&&document.querySelector('#rec-service').options.length===18")
                    checks[key+" keyboard search focus"]=js("document.querySelector('#rec-search').focus();document.activeElement.id==='rec-search'")
                    checks[key+" no bogus bank cards"]=js("!document.querySelector('[data-rec-bank]')")
                checks[key+" notification opens"]=js("document.querySelector('#notificationButton').click();document.querySelector('#notificationButton').getAttribute('aria-expanded')==='true'")
                command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,shell=shell,
        browser="Fresh Microsoft Edge headless at all five requested viewports. Inherited harness blocks external HTTPS fonts/icons.")
    (OUT/"validation").mkdir(exist_ok=True)
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,"Recommendations browser",result["passed"],"passed;",result["failed"],"failed",flush=True)
    return result
