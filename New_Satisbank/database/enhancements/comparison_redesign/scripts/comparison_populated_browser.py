"""Fictional populated Comparison screenshots and tooltip layout evidence."""
import base64,json,time
from snapshot_comparison import OUT
from browser_comparison import browser,VIEWPORTS
def capture_populated(app,client):
    out=OUT/"screenshots/populated_fictional";out.mkdir(parents=True,exist_ok=True);checks={}
    with browser(app,client) as (command,js,nav):
        command("Page.bringToFront")
        command("Emulation.setFocusEmulationEnabled",enabled=True)
        for width,height in VIEWPORTS:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            nav("/comparison?bank=SB-007&bank=SB-009&bank=SB-001&service=SVC_SAVINGS");time.sleep(.2)
            checks[f"{width} no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
            checks[f"{width} grouped chart"]=js("document.querySelectorAll('.comp-chart-group').length===5")
            checks[f"{width} white surfaces"]=js("[...document.querySelectorAll('[data-comparison-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
            js("var n=document.createElement('p');n.textContent='FICTIONAL TEST FIXTURES ONLY — not live bank research or financial disclosures.';n.style.cssText='color:#102442;padding:12px;border:1px solid #ccd7e7;background:white;font-weight:bold';document.querySelector('[data-comparison-results]').prepend(n)")
            size=command("Page.getLayoutMetrics")["cssContentSize"]
            shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
            (out/f"three_{width}.png").write_bytes(base64.b64decode(shot["data"]))
            if width==1920:
                for state in ("best","alternative","less"):
                    checks["engine-supported "+state+" flag"]=js("!!document.querySelector('.comp-flag-"+state+"')")
                    js("document.querySelector('.comp-flag-"+state+"').focus()")
                    tip=command("Page.captureScreenshot",format="png",captureBeyondViewport=False)
                    (out/f"flag_{state}_1920.png").write_bytes(base64.b64decode(tip["data"]))
                    command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
        js("document.querySelector('[data-flag]').focus()")
        shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=False)
        (out/"tooltip_360.png").write_bytes(base64.b64decode(shot["data"]))
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,notice="Clearly labelled in-memory fictional fixtures; no live operational data.")
    (OUT/"validation/populated_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result
