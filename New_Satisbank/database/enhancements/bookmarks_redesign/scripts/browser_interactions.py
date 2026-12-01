"""Real browser actions against isolated persistence; never live records."""
import sys,time,json
from unittest.mock import patch
from snapshot_bookmarks import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from fixtures import create,client_for
from browser_driver import browser
sys.path.insert(0,str(APP/"database/enhancements/recommendations_redesign/scripts"))
from recommendations_fixtures import populated
checks={}
with snapshot.isolated() as dbname:
    DB_CONFIG["database"]=dbname
    for engine in ("edge","chrome"):
        user,_=create(dbname,True);c=client_for(app,user);c.get("/save-banks")
        with c.session_transaction() as s:token=s["csrf_token"]
        c.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="5",trust_security="5",digital_banking="5",accessibility=["Mobile banking applications"]))
        with populated(count=3),browser(app,c,engine=engine) as (cmd,js,nav):
            cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
            cmd("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
            def check(n,e):checks[engine+" "+n]=bool(js(e))
            def click(selector):js("(()=>{let e=document.querySelector("+json.dumps(selector)+");e.focus();e.click()})()");time.sleep(.15)
            def search(term):js("document.querySelector('#bm-search').value="+json.dumps(term)+";document.querySelector('#bm-search').dispatchEvent(new Event('input',{bubbles:true}))");time.sleep(.1)
            def ready(selector):
                for _ in range(80):
                    if js("!!document.querySelector("+json.dumps(selector)+")"):return
                    time.sleep(.1)
                raise AssertionError("Missing "+selector)
            nav("/save-banks");time.sleep(.3)
            search("aSiA")
            check("partial case insensitive only saved results","[...document.querySelectorAll('[data-bm-bank]')].filter(e=>!e.hidden).length===1&&document.querySelector('[data-bm-total=banks]').textContent==='3'")
            search("Fictional fixture classification")
            check("classification search","[...document.querySelectorAll('[data-bm-bank]')].filter(e=>!e.hidden).length===2")
            search("zz-no-saved-bank")
            check("no matches distinct from no saved records","!document.querySelector('[data-bm-no-match]').hidden&&document.querySelector('[data-bm-total=banks]').textContent==='3'")
            click("[data-bm-clear]")
            check("clear restores all saved cards","[...document.querySelectorAll('[data-bm-bank]')].every(e=>!e.hidden)")
            click("[data-bm-tab=comparisons]")
            check("tabs update URL without account loss","location.search.includes('tab=comparisons')&&!document.querySelector('[data-bm-panel=comparisons]').hidden")
            cmd("Input.dispatchKeyEvent",type="keyDown",key="ArrowLeft",code="ArrowLeft",windowsVirtualKeyCode=37)
            check("keyboard tabs","document.querySelector('[data-bm-tab=banks]').getAttribute('aria-selected')==='true'")
            nav("/save-banks?tab=comparisons");time.sleep(.3)
            check("refresh retains selected tab","document.querySelector('[data-bm-tab=comparisons]').getAttribute('aria-selected')==='true'")
            click("[data-bm-panel=comparisons] [data-bm-remove]")
            check("dialog has native focus containment","document.querySelector('[data-bm-dialog]').open&&document.querySelector('[data-bm-dialog]').contains(document.activeElement)")
            click("[data-bm-cancel]")
            check("cancel closes without removal","!document.querySelector('[data-bm-dialog]').open&&document.querySelectorAll('[data-bm-comparison]').length===2")
            click("[data-bm-panel=comparisons] [data-bm-remove]")
            # Force one failed removal response; original records/card remain.
            js("window.__realFetch=window.fetch;window.fetch=()=>Promise.resolve(new Response('fictional failure',{status:503}))")
            js("document.querySelector('[data-bm-remove-form]').requestSubmit()");time.sleep(.25)
            check("failed removal stays retryable no success","document.querySelector('[data-bm-dialog]').open&&!document.querySelector('[data-bm-confirm]').disabled&&document.querySelector('[data-bm-dialog-error]').textContent.includes('Unable to remove')&&document.querySelectorAll('[data-bm-comparison]').length===2")
            # Hold the actual response after persistence to inspect duplicate/pending guard.
            js("window.__fetchCalls=0;window.fetch=(...args)=>{__fetchCalls++;return __realFetch(...args).then(r=>new Promise(resolve=>setTimeout(()=>resolve(r),350)))};document.querySelector('[data-bm-remove-form]').requestSubmit();document.querySelector('[data-bm-remove-form]').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}))")
            check("pending removal locked","document.querySelector('[data-bm-confirm]').disabled&&__fetchCalls===1")
            time.sleep(.6)
            check("comparison removal count and tab sync","document.querySelectorAll('[data-bm-comparison]').length===1&&document.querySelector('[data-bm-total=comparisons]').textContent==='1'&&document.querySelector('[data-bm-tab=comparisons] [data-bm-tab-count]').textContent==='1'&&document.querySelector('[data-bm-tab=comparisons]').getAttribute('aria-selected')==='true'")
            click("[data-bm-panel=comparisons] [data-bm-remove]");js("document.querySelector('[data-bm-remove-form]').requestSubmit()");time.sleep(.6)
            check("last comparison removal empty","document.querySelector('[data-bm-panel=comparisons]').textContent.includes('No Saved Comparisons at the Moment')&&document.querySelector('[data-bm-total=banks]').textContent==='3'")
            click("[data-bm-tab=banks]")
            click('[data-bm-bank="SB-001"] [data-bm-remove]')
            check("bank confirmation actual name","document.querySelector('#bm-dialog-description').textContent.includes('ASENSO')&&document.querySelector('#bm-dialog-title').textContent==='Remove Saved Bank?'")
            js("document.querySelector('[data-bm-remove-form]').requestSubmit()");time.sleep(.6)
            check("bank removed only one relationship","document.querySelectorAll('[data-bm-bank]').length===2&&document.querySelector('[data-bm-total=banks]').textContent==='2'")
            nav("/bank-profile?bank=SB-001");time.sleep(.3)
            check("profile sees unsaved state","document.querySelector('[data-bookmark-button]').getAttribute('aria-pressed')==='false'")
            click("[data-bookmark-button]");time.sleep(.45)
            check("profile save updates icon after response","document.querySelector('[data-bookmark-button]').getAttribute('aria-pressed')==='true'&&document.querySelector('[data-bookmark-button]').title==='Remove from Bookmarks'&&document.querySelector('[data-bookmark-status]').textContent.includes('added to your bookmarks')")
            nav("/recommendations");time.sleep(.3)
            check("recommendation cards available only isolated fixture","document.querySelectorAll('[data-rec-bookmark]').length>0")
            form=js("document.querySelector('[data-rec-bookmark] [name=bank]').value")
            click('[data-rec-bookmark] button[type=submit]');time.sleep(.5)
            check("recommendation saved state reflects removal","document.querySelector('[data-rec-bookmark] button').getAttribute('aria-pressed')==='false'")
            nav("/dashboard");time.sleep(.3)
            from module_data import saved_banks
            with snapshot.connection(dbname) as db:known=[r["bank_id"] for r in saved_banks(db,user)]
            check("Dashboard existing action reflects current records","(()=>{const known="+json.dumps(known)+";const cards=[...document.querySelectorAll('.dash-recommendation')];return cards.length>0&&cards.every(e=>{let id=new URL(e.querySelector('a[href*=bank-profile]').href).searchParams.get('bank');return known.includes(id)?!!e.querySelector('a[title=\"Remove from Bookmarks\"]'):!!e.querySelector('[data-dash-bookmark]')})})()")
            nav("/comparison?bank=SB-002&bank=SB-001&service=SVC_SAVINGS");time.sleep(.3)
            check("removed comparison shows save action","!document.querySelector('#comp-save-form button').disabled")
            click("#comp-save-form button");time.sleep(.5)
            check("comparison save confirmed state","document.querySelector('#comp-save-form button').disabled&&document.querySelector('#comp-save-form button').textContent.includes('Comparison Saved')")
            check("comparison View Bookmarks link targets tab","!!document.querySelector('a[href=\"/save-banks?tab=comparisons\"]')")
            nav("/save-banks?tab=comparisons");time.sleep(.3)
            check("comparison explicit save visible in Bookmarks","document.querySelectorAll('[data-bm-comparison]').length===1&&document.querySelector('[data-bm-total=comparisons]').textContent==='1'")
            opening=js("document.querySelector('[data-bm-comparison] a').getAttribute('href')")
            nav(opening);time.sleep(.4)
            check("saved comparison restores order and category","document.querySelector('#comparison-bank-1').value==='SB-002'&&document.querySelector('#comparison-bank-2').value==='SB-001'&&document.querySelector('#comparison-service').value==='SVC_SAVINGS'&&document.querySelectorAll('[data-comp-bank-card]').length===2")
result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,
 scope="Fresh Edge/Chrome profiles; actual isolated save/remove requests. Fictional eligible research/preferences only in disposable test environment; no live inserts.")
(OUT/"validation/browser_interactions.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Browser interactions",result["passed"],"passed;",result["failed"],"failed",flush=True)
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
