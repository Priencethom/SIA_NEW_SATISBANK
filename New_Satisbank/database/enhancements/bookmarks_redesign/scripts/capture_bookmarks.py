"""Matched browser captures using disposable accounts only."""
import sys,json,time,base64
from snapshot_bookmarks import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from fixtures import create,client_for
from browser_driver import browser,VIEWPORTS
def capture(phase):
    checks={};shell={};folder=OUT/"screenshots"/phase;folder.mkdir(parents=True,exist_ok=True)
    with snapshot.isolated() as dbname:
        DB_CONFIG["database"]=dbname
        empty,_=create(dbname);full,_=create(dbname,True)
        for engine in (("edge",) if phase=="before" else ("edge","chrome")):
            for label,user in (("empty",empty),("populated",full)):
                client=client_for(app,user)
                with browser(app,client,engine) as (cmd,js,nav):
                    cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
                    for width,height in VIEWPORTS:
                        cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                        for tab in ("banks","comparisons"):
                            nav("/save-banks?tab="+tab);time.sleep(.2)
                            key=f"{engine}-{label}-{width}-{tab}"
                            checks[key+" no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                            checks[key+" valid document"]=js("document.compatMode==='CSS1Compat'&&document.querySelectorAll('head').length===1&&document.querySelectorAll('body').length===1")
                            shell[key]=js("['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,font:c.fontFamily,background:c.backgroundColor}})")
                            if phase=="after":
                                checks[key+" white cards"]=js("[...document.querySelectorAll('[data-bm-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')")
                                checks[key+" counts synced"]=js("document.querySelector('[data-bm-total=banks]').textContent===document.querySelector('[data-bm-tab=banks] [data-bm-tab-count]').textContent&&document.querySelector('[data-bm-total=comparisons]').textContent===document.querySelector('[data-bm-tab=comparisons] [data-bm-tab-count]').textContent")
                                checks[key+" active tab"]=js("document.querySelector('[data-bm-tab="+tab+"]').getAttribute('aria-selected')==='true'")
                                checks[key+" authentic counts"]=js("document.querySelector('[data-bm-total=banks]').textContent==='"+("3" if label=="populated" else "0")+"'&&document.querySelector('[data-bm-total=comparisons]').textContent==='"+("2" if label=="populated" else "0")+"'")
                                checks[key+" logos valid"]=js("[...document.querySelectorAll('[data-bookmarks] img')].every(e=>e.complete&&e.naturalWidth>0)")
                                checks[key+" unique IDs"]=js("(()=>{let a=[...document.querySelectorAll('[id]')].map(e=>e.id);return a.length===new Set(a).size})()")
                            size=cmd("Page.getLayoutMetrics")["cssContentSize"]
                            def shot(name):
                                raw=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                                (folder/(name+".png")).write_bytes(base64.b64decode(raw["data"]))
                            if phase=="after":js("(()=>{let a=document.createElement('aside');a.textContent='ISOLATED TEST ACCOUNT / DEMONSTRATION SAVED RECORDS';a.style='position:fixed;bottom:0;z-index:9999;background:#fff1c2;padding:6px;left:0;right:0;text-align:center;font:11px sans-serif';document.body.append(a)})()")
                            shot(key)
                            if phase=="after" and label=="populated":
                                js("document.querySelector('[data-bm-panel="+tab+"] [data-bm-remove]').click()");time.sleep(.1)
                                checks[key+" confirmation dialog"]=js("document.querySelector('[data-bm-dialog]').open&&getComputedStyle(document.querySelector('[data-bm-dialog]')).backgroundColor==='rgb(255, 255, 255)'")
                                shot(key+"-dialog")
                                cmd("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
                                checks[key+" Escape cancels dialog"]=js("!document.querySelector('[data-bm-dialog]').open")
    (OUT/"validation").mkdir(exist_ok=True)
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,shell=shell)
    (OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,result["passed"],"passed;",result["failed"],"failed",flush=True)
    if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
if __name__=="__main__":capture(sys.argv[1])
