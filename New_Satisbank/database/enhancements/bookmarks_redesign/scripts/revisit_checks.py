"""Back-navigation must refresh saved states after removal in another screen."""
import sys,json,time
from snapshot_bookmarks import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from fixtures import create,client_for
from browser_driver import browser
import module_data as data
import comparison_store as store
sys.path.insert(0,str(APP/"database/enhancements/recommendations_redesign/scripts"))
from recommendations_fixtures import populated
checks={}
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name
    for engine in ("edge","chrome"):
        user,_=create(name,True);client=client_for(app,user);client.get("/save-banks")
        with client.session_transaction() as s:token=s["csrf_token"]
        client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="5",trust_security="5",digital_banking="5",accessibility=["Mobile banking applications"]))
        with populated(count=3),browser(app,client,engine=engine) as (cmd,js,nav):
            cmd("Page.enable")
            scenarios=[
             ("profile","/bank-profile?bank=SB-002","document.querySelector('[data-bookmark-button]')?.getAttribute('aria-pressed')==='false'"),
             ("recommendations","/recommendations","document.querySelector('[data-rec-bookmark] [name=bank][value=\"SB-002\"]')?.closest('form').querySelector('button').getAttribute('aria-pressed')==='false'"),
             ("dashboard","/dashboard","!!document.querySelector('[data-dash-bookmark] [name=bank][value=\"SB-002\"]')")]
            for label,path,condition in scenarios:
                with snapshot.connection(name) as db:data.change_saved_bank(db,user,"SB-002")
                nav(path);time.sleep(.2);nav("/save-banks");time.sleep(.2)
                with snapshot.connection(name) as db:data.change_saved_bank(db,user,"SB-002",True)
                js("history.back()")
                good=False
                for _ in range(70):
                    if js("location.pathname==="+json.dumps(path.split("?")[0])+"&&("+condition+")"):good=True;break
                    time.sleep(.1)
                checks[engine+" Back refresh "+label]=good
            path="/comparison?bank=SB-002&bank=SB-001"
            nav(path);time.sleep(.2);nav("/save-banks?tab=comparisons");time.sleep(.2)
            with snapshot.connection(name) as db:
                saved=next(r for r in store.list_saved(db,user) if r["service_id"] is None);store.delete(db,user,saved["comparison_id"])
            js("history.back()")
            good=False
            for _ in range(70):
                if js("location.pathname==='/comparison'&&!!document.querySelector('#comp-save-form button')&&!document.querySelector('#comp-save-form button').disabled"):good=True;break
                time.sleep(.1)
            checks[engine+" Back refresh comparison"]=good
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
 scope="Actual history.back in Edge/Chrome; removals in isolated DB emulate another screen, no live changes.")
(OUT/"validation/revisit_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Revisit",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
