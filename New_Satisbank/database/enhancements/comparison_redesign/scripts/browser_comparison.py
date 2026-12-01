"""Comparison screenshots and interactions in a fresh Edge profile."""
import base64,json,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
sys.path.insert(0,str(APP/"database/enhancements/dashboard_redesign/scripts"))
from browser_dashboard import browser,VIEWPORTS
STATES=[("initial","/comparison"),("two","/comparison?bank=SB-007&bank=SB-009"),("three","/comparison?bank=SB-006&bank=SB-009&bank=SB-020")]
def capture(app,client,phase):
    out=OUT/"screenshots"/phase;out.mkdir(parents=True,exist_ok=True)
    checks={};shell={}
    with browser(app,client) as (command,js,nav):
        command("Page.bringToFront")
        command("Emulation.setFocusEmulationEnabled",enabled=True)
        for width,height in VIEWPORTS:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            for state,path in STATES:
                nav(path);time.sleep(.15)
                shell[f"{width}-{state}"]=js("['.top-header','.sidebar'].map(s=>{var e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,background:c.backgroundColor,color:c.color,font:c.fontFamily}})")
                size=command("Page.getLayoutMetrics")["cssContentSize"]
                shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                (out/f"{state}_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                checks[f"{width} {state} no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                if phase!="before":
                    checks[f"{width} {state} white cards"]=js("[...document.querySelectorAll('[data-comparison-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                    checks[f"{width} {state} categories 18"]=js("document.querySelector('#comparison-service').options.length===18")
                    checks[f"{width} {state} 43 bank identities"]=js("document.querySelector('#comparison-bank-1').options.length===44")
                    if state=="initial":
                        checks[f"{width} clean initial"]=js("!!document.querySelector('[data-comparison-empty]')&&!document.querySelector('[data-comp-bank-card]')")
                        checks[f"{width} invalid disabled"]=js("document.querySelector('[data-compare-button]').disabled")
                    else:
                        checks[f"{width} {state} correct columns"]=js("document.querySelectorAll('[data-comp-bank-card]').length==="+("2" if state=="two" else "3"))
                        checks[f"{width} {state} flags clear bank names"]=js("[...document.querySelectorAll('[data-comp-bank-card]')].every(e=>e.querySelector('[data-flag]').getBoundingClientRect().bottom<=e.querySelector('h3').getBoundingClientRect().top+1)")
                        checks[f"{width} {state} tooltip tap"]=js("document.querySelector('[data-flag]').click();!document.querySelector('[role=tooltip]:not([hidden])').hidden")
                        checks[f"{width} {state} tooltip within viewport"]=js("(()=>{var r=document.querySelector('[role=tooltip]:not([hidden])').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight})()")
                        command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
            checks[f"{width} notification preserved"]=js("document.querySelector('#notificationButton').click();document.querySelector('#notificationButton').getAttribute('aria-expanded')==='true'")
            command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
        if phase!="before":
            from comparison_interactions import interactions
            checks.update(interactions(command,js,nav,out))
    result=dict(passed=sum(v is True for v in checks.values()),failed=sum(v is False for v in checks.values()),checks=checks,shell=shell,
        browser="Microsoft Edge, fresh temporary profile; external HTTPS fonts/icons blocked for reproducible offline captures.")
    (OUT/"validation").mkdir(exist_ok=True)
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,"browser",result["passed"],"passed;",result["failed"],"failed")
    return result
