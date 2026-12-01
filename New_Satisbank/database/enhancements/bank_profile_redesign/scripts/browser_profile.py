"""Bank Profile screenshots and browser checks in a temporary Edge profile."""
import base64,json,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
APP=OUT.parents[2]
sys.path.insert(0,str(APP/"database/enhancements/dashboard_redesign/scripts"))
from browser_dashboard import browser,VIEWPORTS

def capture(app,client,phase):
    out=OUT/"screenshots"/phase;out.mkdir(parents=True,exist_ok=True)
    checks={};shell={}
    with browser(app,client) as (command,js,nav):
        for width,height in VIEWPORTS:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            for state,path in [("initial","/bank-profile"),("selected","/bank-profile?bank=SB-007")]:
                nav(path);time.sleep(.15)
                shell[f"{width}-{state}"]=js("""['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,background:c.backgroundColor,color:c.color,font:c.fontFamily}})""")
                size=command("Page.getLayoutMetrics")["cssContentSize"]
                shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,
                    clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                (out/f"{state}_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                checks[f"{width} {state} no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                if phase!="before":
                    checks[f"{width} {state} directory 43"]=js("document.querySelectorAll('[data-directory-entry]').length===43")
                    checks[f"{width} {state} independently scrollable directory"]=js("(()=>{let e=document.querySelector('[data-bank-list]');return e.scrollHeight>e.clientHeight&&getComputedStyle(e).overflowY==='auto'})()")
                    checks[f"{width} {state} main cards white"]=js("[...document.querySelectorAll('[data-bp-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                    checks[f"{width} {state} search label focus"]=js("document.querySelector('#bp-search').focus();document.activeElement.id==='bp-search'")
                    if state=="initial":
                        checks[f"{width} clean initial state"]=js("!!document.querySelector('[data-no-bank]')&&!document.querySelector('[data-bp-rating]')")
                    else:
                        checks[f"{width} five ratings"]=js("document.querySelectorAll('[data-bp-rating]').length===5")
                        checks[f"{width} one selected bank"]=js("document.querySelectorAll('[aria-current=true][data-bank-link]').length===1")
                        checks[f"{width} selected bank visible"]=js("(()=>{let e=document.querySelector('[aria-current=true][data-bank-link]'),r=e.getBoundingClientRect(),p=e.closest('[data-bank-list]').getBoundingClientRect();return r.top>=p.top-1&&r.bottom<=p.bottom+1})()")
                        checks[f"{width} white selected directory card"]=js("getComputedStyle(document.querySelector('[aria-current=true][data-bank-link]')).backgroundColor==='rgb(255, 255, 255)'")
            checks[f"{width} notification opens"]=js("document.querySelector('#notificationButton').click();document.querySelector('#notificationButton').getAttribute('aria-expanded')==='true'")
            command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
            checks[f"{width} notification escape"]=js("document.querySelector('#notificationButton').getAttribute('aria-expanded')==='false'")
        if phase!="before":
            checks.update(interactions(app,command,js,nav))
    result=dict(passed=sum(v is True for v in checks.values()),failed=sum(v is False for v in checks.values()),
        checks=checks,shell=shell,browser="Headless Microsoft Edge; fresh temporary profile; external HTTPS font/icon resources blocked.")
    (OUT/"validation").mkdir(exist_ok=True)
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,"browser",result["passed"],"passed;",result["failed"],"failed")
    return result

def interactions(app,command,js,nav):
    checks={}
    def wait(expression):
        for _ in range(120):
            if js(expression):return True
            time.sleep(.1)
        return False
    nav("/bank-profile");time.sleep(.2)
    checks["search bank name"]=js("var q=document.querySelector('#bp-search');q.value='BDO';q.dispatchEvent(new Event('input'));document.querySelectorAll('[data-directory-entry]:not([hidden])').length===2")
    checks["search clear"]=js("document.querySelector('[data-clear-search]').click();document.querySelectorAll('[data-directory-entry]:not([hidden])').length===43")
    checks["search no matches"]=js("var q=document.querySelector('#bp-search');q.value='zzzz no bank';q.dispatchEvent(new Event('input'));!document.querySelector('[data-search-empty]').hidden")
    checks["empty-state clear"]=js("document.querySelector('[data-clear-empty]').click();document.querySelector('#bp-search').value===''")
    checks["classification filter"]=js("var f=document.querySelector('#bp-classification');f.value='Rural Bank';f.dispatchEvent(new Event('change'));[...document.querySelectorAll('[data-directory-entry]:not([hidden])')].every(e=>e.dataset.classification==='Rural Bank')")
    checks["alias search"]=js("var f=document.querySelector('#bp-classification');f.value='';f.dispatchEvent(new Event('change'));var q=document.querySelector('#bp-search');q.value='bdo-unibank';q.dispatchEvent(new Event('input'));document.querySelectorAll('[data-directory-entry]:not([hidden])').length===1")
    checks["loading state announced before response"]=js("document.querySelector('[data-bank-link][data-bank-id=\"SB-007\"]').click();document.querySelector('[data-profile-panel]').getAttribute('aria-busy')==='true'&&document.querySelector('[data-profile-status]').textContent.includes('Loading')")
    checks["async selection canonical URL"]=wait("location.search.includes('bank=SB-007')&&document.querySelector('[data-selected-bank]')?.dataset.selectedBank==='SB-007'")
    checks["search retained on selection"]=js("document.querySelector('#bp-search').value==='bdo-unibank'")
    checks["bookmark initial not pressed"]=js("document.querySelector('[data-bookmark-button]').getAttribute('aria-pressed')==='false'")
    cookies=command("Network.getCookies",urls=[js("location.origin")])["cookies"]
    cookie=next(c["value"] for c in cookies if c["name"]=="session")
    state=app.session_interface.get_signing_serializer(app).loads(cookie)
    checks["browser bookmark CSRF matches session"]=state.get("csrf_token")==js("document.querySelector('[data-bookmark-form] input[name=csrf_token]').value")
    js("window.profileFetchStatus=null;window.actualProfileFetch=window.fetch;window.fetch=async(...args)=>{var response=await window.actualProfileFetch(...args);window.profileFetchStatus=response.status;return response;}")
    js("document.querySelector('[data-bookmark-form]').requestSubmit()")
    checks["bookmark successful persistence"]=wait("document.querySelector('[data-bookmark-button]')?.getAttribute('aria-pressed')==='true'")
    if not checks["bookmark successful persistence"]:
        checks["bookmark diagnostic"]=js("({status:window.profileFetchStatus,message:document.querySelector('[data-profile-status]').textContent,action:document.querySelector('[data-bookmark-form] input[name=action]').value,busy:document.querySelector('[data-profile-panel]').getAttribute('aria-busy')})")
    js("document.querySelector('[data-bookmark-form]').requestSubmit()")
    checks["bookmark removal persistence"]=wait("document.querySelector('[data-bookmark-button]')?.getAttribute('aria-pressed')==='false'")
    js("document.querySelector('[data-clear-search]').click();document.querySelector('[data-bank-link][data-bank-id=\"SB-002\"]').click()")
    checks["bank switch clears previous profile"]=wait("document.querySelector('[data-selected-bank]')?.dataset.selectedBank==='SB-002'")
    command("Runtime.evaluate",expression="history.back()")
    checks["back restores selected profile"]=wait("document.querySelector('[data-selected-bank]')?.dataset.selectedBank==='SB-007'")
    command("Runtime.evaluate",expression="history.forward()")
    checks["forward restores selected profile"]=wait("document.querySelector('[data-selected-bank]')?.dataset.selectedBank==='SB-002'")
    js("document.querySelector('[data-bank-link][data-bank-id=\"SB-002\"]').click();document.querySelector('[data-bank-link][data-bank-id=\"SB-007\"]').click()")
    checks["rapid selection retains latest bank only"]=wait("document.querySelector('[data-selected-bank]')?.dataset.selectedBank==='SB-007'&&location.search.includes('bank=SB-007')")
    checks["comparison action uses canonical ID"]=js("new URL(document.querySelector('[data-bp-compare]').href).searchParams.get('candidate')==='SB-007'")
    checks["no locations map action disabled"]=js("document.querySelector('[data-map-unavailable]').getAttribute('aria-disabled')==='true'")
    return checks
