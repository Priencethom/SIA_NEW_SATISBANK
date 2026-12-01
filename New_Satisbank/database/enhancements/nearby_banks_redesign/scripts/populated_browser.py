"""Fictional fixture browser checks, virtual GPS only, no live writes."""
import base64,json,time
from pathlib import Path
from browser_driver import browser,VIEWPORTS
from nearby_fixtures import populated,tiles
OUT=Path(__file__).resolve().parents[1]
MOCK="""window.__gpsCalls=0;window.__gpsMode='success';window.__gpsPoint={latitude:16.040,longitude:120.330,accuracy:25};
Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition(ok,fail,options){
window.__gpsCalls++;window.__gpsOptions=options;
if(window.__gpsMode==='hold'){window.__gpsOK=ok;return;}
if(window.__gpsMode==='denied')return fail({code:1});
if(window.__gpsMode==='timeout')return fail({code:3});
if(window.__gpsMode==='unavailable')return fail({code:2});
ok({coords:window.__gpsPoint});
}}});"""
def capture_populated(app,client):
    checks={};versions={};shots=OUT/"screenshots/populated";shots.mkdir(parents=True,exist_ok=True)
    with populated(ratings=True):
        for engine in ("edge","chrome"):
            with browser(app,client,engine=engine) as (cmd,js,nav):
                cmd("Page.enable");cmd("Page.addScriptToEvaluateOnNewDocument",source=MOCK)
                cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
                def check(name,expression):checks[engine+" "+name]=bool(js(expression))
                def click(selector):js("document.querySelector("+json.dumps(selector)+").click()");time.sleep(.08)
                def change(selector,value):
                    js("(()=>{let e=document.querySelector("+json.dumps(selector)+");e.value="+json.dumps(value)+";e.dispatchEvent(new Event('change',{bubbles:true}));})()")
                    time.sleep(.08)
                def fresh(path="/nearby-banks"):
                    nav(path);time.sleep(.25)
                def count():return js("document.querySelectorAll('[data-nb-branch]').length")
                for width,height in VIEWPORTS:
                    cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                    fresh()
                    check(str(width)+" no automatic GPS","__gpsCalls===0")
                    click("#nb-detect")
                    check(str(width)+" one request correct options","__gpsCalls===1&&__gpsOptions.enableHighAccuracy&&__gpsOptions.maximumAge===0&&__gpsOptions.timeout===15000")
                    check(str(width)+" marker directory sync","document.querySelectorAll('[data-nb-branch]').length===6&&document.querySelectorAll('.nb-branch-marker').length===6")
                    check(str(width)+" detected and nearest","!document.querySelector('[data-nb-location-info]').hidden&&document.querySelector('#nb-sort').value==='nearest'&&document.querySelector('[data-nb-branch]').dataset.nbBranch==='NB-TEST-1'")
                    check(str(width)+" user and accuracy rendered","document.querySelectorAll('#nb-map path[stroke=\"#fff\"]').length===1&&document.querySelectorAll('#nb-map path[stroke=\"#0052cc\"]').length===1")
                    check(str(width)+" no horizontal overflow","document.documentElement.scrollWidth<=innerWidth+1")
                    check(str(width)+" layout order","(()=>{let m=document.querySelector('.nb-map-card').getBoundingClientRect(),d=document.querySelector('.nb-directory').getBoundingClientRect();return innerWidth<=1100?m.top<d.top:m.left>d.left&&Math.abs(m.top-d.top)<2})()")
                    check(str(width)+" branch distance and bank rating","document.querySelector('[data-nb-distance]').textContent==='0 m away'&&document.querySelector('.nb-rating').textContent.includes('4.50')")
                    for state in ("current","manual"):
                        if state=="manual":
                            click('input[type=radio][value=manual]');change("#nb-location-locality","LGU-02")
                            check(str(width)+" manual clears position","document.querySelector('[data-nb-location-info]').hidden&&document.querySelector('#nb-radius').disabled&&document.querySelectorAll('#nb-map path[stroke=\"#fff\"]').length===0&&document.querySelectorAll('[data-nb-branch]').length===3")
                            check(str(width)+" manual no distances","[...document.querySelectorAll('[data-nb-distance]')].every(e=>e.textContent.includes('not applicable'))&&document.querySelector('#nb-sort').value==='az'")
                        js("(()=>{let b=document.createElement('div');b.id='test-fixture-banner';b.textContent='FICTIONAL BRANCH / RATING / GPS FIXTURES - LOCAL TEST TILES';b.style='position:fixed;bottom:0;left:0;right:0;z-index:999999;background:#fff1c2;color:#102442;padding:8px;font:12px sans-serif;text-align:center';document.body.append(b)})()")
                        size=cmd("Page.getLayoutMetrics")["cssContentSize"]
                        shot=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                        (shots/f"{engine}_{state}_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                        js("document.querySelector('#test-fixture-banner').remove()")
                cmd("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
                fresh();click("#nb-detect")
                change("#nb-radius","1")
                check("one km unrounded radius","document.querySelectorAll('[data-nb-branch]').length===2&&document.querySelectorAll('.nb-branch-marker').length===2")
                change("#nb-radius","3")
                check("three km excludes 3.336","document.querySelectorAll('[data-nb-branch]').length===2")
                change("#nb-radius","5")
                check("five km includes 3.336","document.querySelectorAll('[data-nb-branch]').length===3")
                change("#nb-radius","");change("#nb-sort","farthest")
                check("farthest numeric","document.querySelector('[data-nb-branch]').dataset.nbBranch==='NB-TEST-5'")
                change("#nb-bank","SB-001")
                check("multiple same bank branches","document.querySelectorAll('[data-nb-branch]').length===2")
                click('[data-nb-select="NB-TEST-1"]')
                check("list selects marker popup","document.querySelector('[data-nb-branch=\"NB-TEST-1\"]').classList.contains('nb-selected')&&document.querySelector('.nb-marker-selected')&&document.querySelector('.leaflet-popup-content').textContent.includes('FICTIONAL TEST BRANCH 1')")
                change("#nb-bank","SB-002")
                check("stale selection removed","!document.querySelector('.nb-marker-selected')&&!document.querySelector('.nb-selected')&&!document.querySelector('.leaflet-popup')")
                click("[data-nb-reset]")
                check("reset preserves GPS","!document.querySelector('[data-nb-location-info]').hidden&&document.querySelector('#nb-sort').value==='nearest'&&__gpsCalls===1")
                click('.nb-branch-marker[title$="FICTIONAL TEST BRANCH 2"]')
                check("marker selects list","document.querySelector('[data-nb-branch=\"NB-TEST-2\"]').classList.contains('nb-selected')")
                check("destination only external links","[...document.querySelectorAll('.nb-branch-actions a[target=_blank]')].every(e=>e.href.includes('destination=')&&!e.href.includes('origin=')&&e.rel.includes('noopener'))")
                check("canonical profile links","[...document.querySelectorAll('.nb-branch-actions a:not([target])')].every(e=>e.getAttribute('href').startsWith('/bank-profile?bank=SB-'))")
                js("document.querySelector('#nb-search').value='Fictional Test Avenue 4';document.querySelector('#nb-search').dispatchEvent(new Event('input',{bubbles:true}))");time.sleep(.25)
                check("partial address search","document.querySelectorAll('[data-nb-branch]').length===1&&document.querySelectorAll('.nb-branch-marker').length===1")
                click("[data-nb-clear]");click("[data-nb-reset]")
                js("__gpsPoint={latitude:16.070,longitude:120.330,accuracy:20}")
                click("[data-nb-refresh]")
                check("refresh updates order no duplicate GPS marker","__gpsCalls===2&&document.querySelector('[data-nb-branch]').dataset.nbBranch==='NB-TEST-3'&&document.querySelectorAll('#nb-map path[stroke=\"#fff\"]').length===1")
                click("[data-nb-recenter]");click("[data-nb-fit]")
                check("fit recenter maintain map","document.querySelectorAll('.leaflet-container').length===1")
                click("[data-nb-expand]")
                check("expand","document.querySelector('.nb-map-card').getAttribute('aria-modal')==='true'")
                cmd("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27);time.sleep(.1)
                check("escape collapse","!document.querySelector('.nb-map-card').hasAttribute('aria-modal')")
                click(".leaflet-control-zoom-in");click(".leaflet-control-zoom-out")
                check("zoom working no duplicated map","document.querySelectorAll('.leaflet-map-pane').length===1")
                click('input[type=radio][value=manual]');change("#nb-location-locality","LGU-04");click("[data-nb-reset]")
                check("manual reset preserves locality","document.querySelector('#nb-filter-locality').value==='LGU-04'&&document.querySelectorAll('[data-nb-branch]').length===1")
                click('input[type=radio][value=current]')
                check("return to current waits explicit GPS","document.querySelector('[data-nb-location-info]').hidden&&__gpsCalls===2&&document.querySelector('#nb-radius').disabled")
                for mode,expected in (("denied","Location Access Denied"),("timeout","Unable to Detect"),("unavailable","Unable to Detect")):
                    js("__gpsMode="+json.dumps(mode));click("#nb-detect")
                    check(mode+" recovery","document.querySelector('[data-nb-location-status-title]').textContent.includes("+json.dumps(expected)+")&&!document.querySelector('[data-nb-location-retry]').hidden&&document.querySelector('#nb-radius').disabled")
                js("__gpsMode='success';__gpsPoint={latitude:100,longitude:0,accuracy:10}");click("#nb-detect")
                check("invalid coordinate rejected","document.querySelector('[data-nb-location-status-message]').textContent.includes('invalid coordinates')&&document.querySelector('#nb-radius').disabled")
                js("__gpsPoint={latitude:16.040,longitude:120.330,accuracy:2500}");click("#nb-detect")
                check("low accuracy honestly warned","document.querySelector('[data-nb-location-status-message]').textContent.includes('accuracy is low')")
                js("__gpsMode='hold'");click("[data-nb-refresh]")
                before=js("__gpsCalls");click("#nb-detect")
                checks[engine+" pending duplicate prevented"]=js("__gpsCalls")==before
                click('input[type=radio][value=manual]');js("__gpsOK({coords:{latitude:16.040,longitude:120.330,accuracy:10}})")
                check("stale GPS callback ignored","document.querySelector('[data-nb-location-info]').hidden&&document.querySelector('#nb-radius').disabled")
                click('input[type=radio][value=current]');js("Object.defineProperty(navigator,'geolocation',{configurable:true,value:undefined})");click("#nb-detect")
                check("unsupported recovery","document.querySelector('[data-nb-location-status-message]').textContent.includes('not supported')")
                versions[engine]=cmd("Browser.getVersion")["product"]
            # Native browser Geolocation API with CDP virtual coordinates on both trusted local origins.
            for host in ("127.0.0.1","localhost"):
                with browser(app,client,engine=engine,host=host) as (cmd,js,nav):
                    cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
                    nav("/nearby-banks");time.sleep(.2);origin=js("location.origin")
                    cmd("Browser.grantPermissions",origin=origin,permissions=["geolocation"])
                    cmd("Emulation.setGeolocationOverride",latitude=16.040,longitude=120.330,accuracy=35)
                    js("document.querySelector('#nb-detect').click()")
                    for _ in range(60):
                        if js("!document.querySelector('[data-nb-location-info]').hidden"):break
                        time.sleep(.1)
                    checks[engine+" native virtual GPS "+host]=js("isSecureContext&&!document.querySelector('[data-nb-location-info]').hidden&&!document.querySelector('#nb-radius').disabled")
        with tiles(app,fail=True),browser(app,client) as (cmd,js,nav):
            nav("/nearby-banks");time.sleep(.8)
            checks["tile failure independent directory"]=js("!document.querySelector('[data-nb-map-error]').hidden&&document.querySelectorAll('[data-nb-branch]').length===6")
    result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,versions=versions,
        limitations="Fictional in-memory branch/research fixtures; labelled local tiles; virtual GPS, not physical device accuracy. No public OSM sweeps.")
    (OUT/"validation/populated_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("Populated browser",result["passed"],"passed;",result["failed"],"failed",flush=True)
    if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
