"""All populated results are fictional in-memory adapters, never live research."""
import base64,json,time
from analytics_browser import browser,VIEWPORTS,OUT
from analytics_fixtures import populated

def capture_populated(app,client):
    checks={};out=OUT/"screenshots/populated";out.mkdir(parents=True,exist_ok=True)
    with populated(),browser(app,client) as (command,js,nav):
        command("Page.bringToFront");command("Emulation.setFocusEmulationEnabled",enabled=True)
        for width,height in VIEWPORTS:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            nav("/analytics");time.sleep(.25)
            js("var banner=document.createElement('p');banner.textContent='FICTIONAL TEST FIXTURES ONLY — NOT GENUINE RESEARCH';banner.style='padding:14px;border:2px solid #0052cc;color:#0052cc;background:#fff;font-weight:700';document.querySelector('[data-analytics]').prepend(banner)")
            checks[f"{width} populated no page overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
            checks[f"{width} populated all white cards"]=js("[...document.querySelectorAll('[data-analytics-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
            checks[f"{width} populated all chart types present"]=js("!!document.querySelector('.ana-histogram-bar')&&!!document.querySelector('.ana-donut svg')&&!!document.querySelector('.ana-bank-bar meter')&&!!document.querySelector('.ana-line-values')&&!!document.querySelector('.ana-sentiment-stack')")
            checks[f"{width} populated service usage preference satisfaction table"]=js("document.querySelector('[data-analytics-section=\"9\"]').innerText.includes('55.56%')")
            checks[f"{width} populated thirteen sections"]=js("new Set([...document.querySelectorAll('[data-analytics-section]')].flatMap(e=>e.dataset.analyticsSection.split(' '))).size===13")
            checks[f"{width} populated bank metric switch"]=js("var m=document.querySelector('[data-bank-metric-select]');m.value='trust_security';m.dispatchEvent(new Event('change',{bubbles:true}));!document.querySelector('[data-bank-metric=trust_security]').hidden")
            checks[f"{width} histogram keyboard tooltip focus"]=js("document.querySelector('.ana-histogram-bar').focus();document.activeElement.classList.contains('ana-histogram-bar')")
            size=command("Page.getLayoutMetrics")["cssContentSize"]
            shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
            (out/f"fictional_{width}.png").write_bytes(base64.b64decode(shot["data"]))
    result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,
        scope="Fictional in-memory approved-contract fixtures only. No fixture inserts. A permanent warning is visible on every captured screenshot.")
    (OUT/"validation/populated_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("Populated browser",result["passed"],"passed;",result["failed"],"failed",flush=True)
    if result["failed"]:raise AssertionError([n for n,v in checks.items() if not v])
