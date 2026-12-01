"""Fictional populated charts/products at all five required viewport sizes."""
import base64,json,time
from snapshot_bank_profile import OUT
from browser_profile import browser,VIEWPORTS
def capture_populated(app,client):
    out=OUT/"screenshots/populated_fictional";out.mkdir(parents=True,exist_ok=True)
    checks={}
    with browser(app,client) as (command,js,nav):
        for width,height in VIEWPORTS:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            nav("/bank-profile?bank=SB-007");time.sleep(.2)
            checks[f"{width} no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
            checks[f"{width} five values"]=js("document.querySelectorAll('[data-bp-rating] meter').length===5")
            checks[f"{width} bar chart and radar"]=js("document.querySelectorAll('.bp-bar-row').length===5&&document.querySelectorAll('.bp-radar-labels text').length===4")
            checks[f"{width} cards white"]=js("[...document.querySelectorAll('[data-bp-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
            checks[f"{width} map canonical filter"]=js("new URL(document.querySelector('[data-bp-map]').href).searchParams.get('bank')==='SB-007'")
            size=command("Page.getLayoutMetrics")["cssContentSize"]
            shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
            (out/f"selected_{width}.png").write_bytes(base64.b64decode(shot["data"]))
        # Simulate a failed async bank load: retain prior profile, announce failure, release loading state.
        command("Network.setBlockedURLs",urls=["https://*","*bank-profile?bank=SB-002*"])
        js("document.querySelector('[data-bank-link][data-bank-id=\"SB-002\"]').click()")
        for _ in range(100):
            if js("document.querySelector('[data-profile-panel]').getAttribute('aria-busy')==='false'"):break
            time.sleep(.1)
        checks["failed fetch retains previous identity"]=js("document.querySelector('[data-selected-bank]').dataset.selectedBank==='SB-007'&&location.search.includes('bank=SB-007')")
        checks["failed fetch announces error"]=js("document.querySelector('[data-profile-status]').textContent.length>0")
    result=dict(passed=sum(checks.values()),failed=sum(not value for value in checks.values()),checks=checks,
        fixture_notice="Fictional in-memory measurements and disclosures only; no live research or operational writes.")
    (OUT/"validation/populated_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result
