"""Matching state captures and honest mocked-tile browser validation."""
import base64,json,time
from pathlib import Path
from browser_driver import browser,VIEWPORTS
OUT=Path(__file__).resolve().parents[1]
STATES=[("current","/nearby-banks"),("manual","/nearby-banks?mode=manual&locality=LGU-02")]
def capture(app,client,phase):
    checks={};shell={};out=OUT/"screenshots"/phase;out.mkdir(parents=True,exist_ok=True)
    with browser(app,client) as (command,js,nav):
        command("Page.bringToFront");command("Emulation.setFocusEmulationEnabled",enabled=True)
        for width,height in VIEWPORTS:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            for state,path in STATES:
                nav(path);time.sleep(.2)
                key=f"{width}-{state}"
                shell[key]=js("['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,font:c.fontFamily,background:c.backgroundColor,color:c.color}})")
                size=command("Page.getLayoutMetrics")["cssContentSize"]
                shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                (out/f"{state}_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                checks[key+" no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                checks[key+" standards mode"]=js("document.compatMode==='CSS1Compat'")
                if phase!="before":
                    checks[key+" white main cards"]=js("[...document.querySelectorAll('[data-nb-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                    checks[key+" seventeen requirements"]=js("new Set([...document.querySelectorAll('[data-nb-requirement]')].flatMap(e=>e.dataset.nbRequirement.split(' '))).size===17")
                    checks[key+" all bank and locality options"]=js("document.querySelector('#nb-bank').options.length===44&&document.querySelector('#nb-filter-locality').options.length===49")
                    checks[key+" only two location methods"]=js("document.querySelectorAll('input[type=radio][name=mode]').length===2")
                    checks[key+" no invented branch markers"]=js("document.querySelectorAll('.nb-branch-marker').length===0")
                    checks[key+" actual Leaflet initialized once"]=js("window.L?.version==='1.9.4'&&document.querySelectorAll('.leaflet-container').length===1")
                    checks[key+" attribution visible"]=js("document.querySelector('.leaflet-control-attribution').innerText.includes('OpenStreetMap')")
                checks[key+" notification opens"]=js("document.querySelector('#notificationButton').click();document.querySelector('#notificationButton').getAttribute('aria-expanded')==='true'")
                command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,shell=shell,
        scope="Fresh Edge. Automated map states use labelled local test tiles; no automated public OSM pan/zoom requests.")
    (OUT/"validation").mkdir(exist_ok=True)
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,"Nearby browser",result["passed"],"passed;",result["failed"],"failed",flush=True)
    return result
