"""Fresh-profile Edge checks and matching Analytics screenshots."""
import base64,json,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
sys.path.insert(0,str(APP/"database/enhancements/dashboard_redesign/scripts"))
from browser_dashboard import browser,VIEWPORTS
STATES=[("verified","/analytics"),("synthetic","/analytics?classification=synthetic"),("bsp","/analytics?classification=secondary")]
def capture(app,client,phase):
    out=OUT/"screenshots"/phase;out.mkdir(parents=True,exist_ok=True)
    checks={};shell={}
    with browser(app,client) as (command,js,nav):
        command("Page.bringToFront");command("Emulation.setFocusEmulationEnabled",enabled=True)
        for width,height in VIEWPORTS:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            for state,path in STATES:
                nav(path);time.sleep(.2)
                shell[f"{width}-{state}"]=js("['.top-header','.sidebar'].map(s=>{var e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,background:c.backgroundColor,color:c.color,font:c.fontFamily}})")
                size=command("Page.getLayoutMetrics")["cssContentSize"]
                shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                (out/f"{state}_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                checks[f"{width} {state} no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                if phase!="before":
                    checks[f"{width} {state} white main cards"]=js("[...document.querySelectorAll('[data-analytics-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                    checks[f"{width} {state} thirteen sections"]=js("new Set([...document.querySelectorAll('[data-analytics-section]')].flatMap(e=>e.dataset.analyticsSection.split(' '))).size===13")
                    checks[f"{width} {state} actual bank options"]=js("document.querySelector('#analytics-bank').options.length===44")
                    checks[f"{width} {state} actual service options"]=js("document.querySelector('#analytics-service').options.length===18")
                    checks[f"{width} {state} keyboard focus"]=js("document.querySelector('#analytics-bank').focus();document.activeElement.id==='analytics-bank'")
                    if state=="verified":checks[f"{width} default not synthetic"]=js("!document.querySelector('[data-demo-banner]')&&!document.querySelector('.ana-donut svg')")
            checks[f"{width} notification opens"]=js("document.querySelector('#notificationButton').click();document.querySelector('#notificationButton').getAttribute('aria-expanded')==='true'")
            command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
        if phase!="before":
            from analytics_interactions import interactions
            checks.update(interactions(command,js,nav,out))
    result=dict(passed=sum(v is True for v in checks.values()),failed=sum(v is False for v in checks.values()),checks=checks,shell=shell,
        browser="Microsoft Edge headless; fresh temporary profile; external HTTPS font/icon resources blocked.")
    (OUT/"validation").mkdir(exist_ok=True)
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,"Analytics browser",result["passed"],"passed;",result["failed"],"failed")
    return result
