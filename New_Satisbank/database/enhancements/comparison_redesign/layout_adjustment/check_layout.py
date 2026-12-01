"""Targeted layout/interaction review; all account setup in a disposable database."""
import base64,json,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parent;APP=OUT.parents[3]
sys.path.insert(0,str(APP/"database/enhancements/comparison_redesign/scripts"))
from snapshot_comparison import snapshot
sys.path.insert(0,str(APP/"database/enhancements/dashboard_redesign/scripts"))
from browser_dashboard import browser
from app import app,DB_CONFIG
from bs4 import BeautifulSoup
expected=["comp-results-title","comp-explorer-title","comp-top-service-title","comp-ratings-title","comp-chart-title","comp-feedback-title","comp-save-title","comp-saved-title"]
checks={}
def check(name,value):
    checks[name]=bool(value)
    if not value:print("FAILED",name)
with snapshot.isolated() as name:
    assert name.startswith("satisbank_rp_test_")
    original=DB_CONFIG["database"];DB_CONFIG["database"]=name
    try:
        with snapshot.connection(name) as db,db.cursor() as cur:
            cur.execute((APP/"database/enhancements/comparison_redesign/migrations/001_saved_comparisons.proposed.sql").read_text());db.commit()
        app.testing=True
        client=app.test_client();client.get("/register")
        with client.session_transaction() as state:token=state["csrf_token"]
        password="A unique academic passphrase 2026!"
        result=client.post("/register",data=dict(csrf_token=token,full_name="Academic Review Account",address="Fictional locality, Pangasinan",email="layout-review@example.invalid",password=password,confirm_password=password,terms="on"))
        assert result.status_code==302
        client.get("/survey")
        with client.session_transaction() as state:token=state["csrf_token"]
        result=client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="4",trust_security="5",digital_banking="3",accessibility=["Mobile banking applications"]))
        assert result.status_code==302
        response=client.get("/comparison?bank=SB-007&bank=SB-009&service=SVC_SAVINGS")
        page=BeautifulSoup(response.data,"html.parser")
        check("requested section order",[e["id"] for e in page.select(".comp-result-area h2[id]")]==expected)
        check("selected service in both headings","Savings Accounts" in page.select_one("#comp-explorer-title").get_text() and page.select_one("#comp-top-service-title").get_text()=="Top Banks for Savings Accounts")
        check("identity cards preserved",len(page.select("[data-comp-bank-card]"))==2)
        check("top Save Comparison links to existing save form",page.select_one(".comp-selector-save")["href"]=="#comp-save-form")
        ids=[e["id"] for e in page.select("[id]")]
        check("no duplicate IDs",len(ids)==len(set(ids)))
        with browser(app,client) as (command,js,nav):
            command("Page.bringToFront");command("Emulation.setFocusEmulationEnabled",enabled=True)
            def wait(code):
                for _ in range(120):
                    if js(code):return True
                    time.sleep(.1)
                return False
            for width,height in [(1366,768),(390,844)]:
                command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                for state,path in [("initial","/comparison"),("selected","/comparison?bank=SB-007&bank=SB-009&service=SVC_SAVINGS")]:
                    nav(path)
                    assert wait("document.readyState==='complete'&&location.search==="+json.dumps(path.partition("?")[2] and "?"+path.partition("?")[2]))
                    time.sleep(.15)
                    check(f"{width} {state} no overflow",js("document.documentElement.scrollWidth<=innerWidth+1"))
                    check(f"{width} {state} search hidden until requested",js("[...document.querySelectorAll('.comp-bank-search-panel')].every(e=>e.hidden)"))
                    if width>1000:
                        check(f"{width} {state} action buttons below dropdowns",js("document.querySelector('[data-compare-button]').getBoundingClientRect().top>=document.querySelector('#comparison-bank-1').getBoundingClientRect().bottom"))
                        check(f"{width} {state} Save at top right",js("document.querySelector('.comp-selector-save').getBoundingClientRect().top<document.querySelector('#comparison-bank-1').getBoundingClientRect().top"))
                    size=command("Page.getLayoutMetrics")["cssContentSize"]
                    shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
                    (OUT/f"{state}_{width}.png").write_bytes(base64.b64decode(shot["data"]))
            check("search toggle opens and focuses",js("document.querySelector('[data-toggle-bank-search=\"1\"]').click();!document.querySelector('#comparison-search-1').hidden&&document.activeElement.matches('[data-bank-search=\"1\"]')"))
            check("alias search retained",js("var q=document.querySelector('[data-bank-search=\"1\"]');q.value='bdo-unibank';q.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('#comparison-bank-1').options.length===2"))
            command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
            check("search Escape closes",js("document.querySelector('#comparison-search-1').hidden"))
            js("var s=document.querySelector('#comparison-service');s.value='SVC_CHECKING';s.dispatchEvent(new Event('change',{bubbles:true}))")
            check("category updates new headings",wait("document.querySelector('#comp-top-service-title').textContent==='Top Banks for Checking Accounts'&&document.querySelector('[data-comparison-results]').getAttribute('aria-busy')==='false'"))
            check("routine update message removed",js("document.querySelector('[data-comparison-status]').textContent===''"))
            js("document.querySelector('[data-reset-comparison]').click()")
            check("reset still clears results",wait("!!document.querySelector('[data-comparison-empty]')&&location.search===''"))
            check("routine reset message removed",js("document.querySelector('[data-comparison-status]').textContent===''"))
    finally:DB_CONFIG["database"]=original
report=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,scope="Three frontend files only; no live DB or schema mutations.")
(OUT/"validation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("Targeted layout checks",report["passed"],"passed;",report["failed"],"failed")
if report["failed"]:raise SystemExit(1)
