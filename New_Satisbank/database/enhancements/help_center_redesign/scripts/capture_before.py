"""Read-only guest screenshots with actual existing online Remix icons; no DB mutation."""
import sys,json,time,base64
from snapshot_help import APP,OUT
sys.path.insert(0,str(APP))
from app import app
from browser_driver import browser,VIEWPORTS
from icon_fixture import cached_icons
def capture(phase):
    checks={};shell={};versions={};folder=OUT/"screenshots"/phase;folder.mkdir(parents=True,exist_ok=True)
    client=app.test_client();client.get("/login")
    with client.session_transaction() as s:s["guest"]=True
    for engine in (("edge",) if phase=="before" else ("edge","chrome")):
        with cached_icons(app),browser(app,client,engine=engine) as (cmd,js,nav):
            cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
            versions[engine]=cmd("Browser.getVersion")["product"]
            for width,height in VIEWPORTS:
                cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                nav("/help-support")
                for _ in range(40):
                    if js("document.fonts.check('16px remixicon')"):break
                    time.sleep(.1)
                time.sleep(.2);key=f"{engine}-{width}"
                checks[key+" no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                checks[key+" valid document"]=js("document.compatMode==='CSS1Compat'&&document.querySelectorAll('head').length===1&&document.querySelectorAll('body').length===1")
                checks[key+" existing pinned icon font loads in test cache"]=js("document.fonts.check('16px remixicon')")
                shell[key]=js("['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,font:c.fontFamily,background:c.backgroundColor}})")
                if phase=="after":
                    checks[key+" white main cards"]=js("[...document.querySelectorAll('[data-how-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                    checks[key+" sixteen requirements"]=js("new Set([...document.querySelectorAll('[data-how-requirement]')].flatMap(e=>e.dataset.howRequirement.split(' '))).size===16")
                    checks[key+" eight clickable navigation cards"]=js("document.querySelectorAll('[data-how-navigation]').length===8&&[...document.querySelectorAll('[data-how-navigation]')].every(e=>e.tagName==='A'&&e.getAttribute('href').startsWith('/'))")
                    checks[key+" illustrated scores labelled"]=js("document.querySelectorAll('[data-how-example]').length===2&&[...document.querySelectorAll('[data-how-example]')].every(e=>e.textContent.includes('Illustrative example only'))")
                    checks[key+" icons supported"]=js("[...document.querySelectorAll('.how-it-works-content i[class*=ri-]')].every(e=>{let c=getComputedStyle(e,'::before').content;return c!=='none'&&c!=='normal'&&c!=='\"\"'})")
                    checks[key+" unique IDs"]=js("(()=>{let a=[...document.querySelectorAll('[id]')].map(e=>e.id);return a.length===new Set(a).size})()")
                    checks[key+" mobile flow vertical"]=js("innerWidth>600||getComputedStyle(document.querySelector('[data-how-process]')).gridTemplateColumns.split(' ').length===1")
                size=cmd("Page.getLayoutMetrics")["cssContentSize"]
                result=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                (folder/f"{engine}_{width}.png").write_bytes(base64.b64decode(result["data"]))
                if phase=="after" and engine=="edge" and width==1366:
                    for part in ("introduction","getting-started","explore","sources","preferences-research","satisfaction","matching","process","scores","privacy","limitations","notice"):
                        rect=js("(()=>{let r=document.querySelector('[data-how-section="+part+"]').getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,width:r.width,height:r.height,scale:1}})()")
                        result=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=rect)
                        (folder/f"{part}_1366.png").write_bytes(base64.b64decode(result["data"]))
    (OUT/"validation").mkdir(exist_ok=True)
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,shell=shell,versions=versions,
        privacy="Read-only guest renders with a test-only cache of the existing pinned icon assets; no private account, test insert, GPS request, map-tile request or external link navigation.")
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,result["passed"],"passed;",result["failed"],"failed")
    if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
if __name__=="__main__":capture(sys.argv[1])
