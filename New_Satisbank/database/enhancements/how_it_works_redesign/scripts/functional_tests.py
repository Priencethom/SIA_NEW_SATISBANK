"""Read-only content/navigation/score audit in a disposable auth fixture environment."""
import sys,secrets,json,io,unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
from bs4 import BeautifulSoup
from werkzeug.security import generate_password_hash
from snapshot_how import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
import module_data as data
import modules
from recommendation_config import DEFAULT,ScoringConfig
from recommendation_engine import score_candidate
checks={}
def check(n,v):checks[n]=bool(v)
def soup(r):return BeautifulSoup(r.data,"html.parser")
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;app.testing=True
    with snapshot.connection(name) as db,db.cursor() as cur:
        users=[]
        for complete in (1,0):
            cur.execute("INSERT INTO users(username,full_name,email,password,onboarding_completed,session_version) VALUES(%s,'How Test Account',%s,%s,%s,1)",
                ("how-"+secrets.token_hex(5),"how-"+secrets.token_hex(5)+"@example.invalid",generate_password_hash(secrets.token_urlsafe(24)),complete))
            users.append(cur.lastrowid)
        db.commit();before=snapshot.fingerprint(db)
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as s:s["guest"]=True
    user=app.test_client()
    with user.session_transaction() as s:s.update(user_id=users[0],user="How Test Account",session_version=1)
    incomplete=app.test_client()
    with incomplete.session_transaction() as s:s.update(user_id=users[1],user="How Test Account",session_version=1)
    response=guest.get("/how-it-works");page=soup(response);text=page.get_text(" ",strip=True)
    check("existing guest route 200",response.status_code==200)
    check("exact page description","Learn how SatisBank helps you explore, compare and discover banks that match your banking preferences." in text)
    check("single shared headline",len(page.select("h1"))==1 and page.select_one("h1").get_text()=="How It Works")
    check("all sixteen requirements",{int(v) for n in page.select("[data-how-requirement]") for v in n["data-how-requirement"].split()}==set(range(1,17)))
    check("four feature highlights",len(page.select(".how-highlight"))==4)
    check("four getting started steps",len(page.select(".how-journey > li"))==4)
    expected={"dashboard":"/dashboard","comparison":"/comparison","analytics":"/analytics","recommendations":"/recommendations","bankProfile":"/bank-profile","nearbyBanks":"/nearby-banks","saveBanks":"/save-banks","profile":"/profile"}
    nav=page.select("[data-how-navigation]")
    check("eight exact endpoint links",{n["data-how-navigation"]:n["href"] for n in nav}==expected)
    for endpoint,path in expected.items():
        check("authenticated navigation "+endpoint,user.get(path).status_code==200)
        actual=guest.get(path)
        check("guest navigation guard "+endpoint,actual.status_code==(302 if endpoint in ("saveBanks","profile") else 200))
    check("anonymous existing login guard",app.test_client().get("/how-it-works").status_code==302)
    check("incomplete onboarding existing guard",incomplete.get("/how-it-works").status_code==302 and incomplete.get("/how-it-works").location.endswith("/survey"))
    for url in ("/privacy-policy","/terms-and-conditions"):
        check("legal link "+url,bool(page.select('a[href="'+url+'"]')) and app.test_client().get(url).status_code==200)
    check("optional Profile link uses existing route",any(n.get_text(strip=True).startswith("View My Profile") for n in page.select('a[href="/profile"]')))
    for n in page.select('a[href^="/"]'):
        r=user.get(n["href"])
        check("internal link no failure "+n["href"],r.status_code in (200,302))
    check("seven supported source categories",len(page.select("[data-how-source]"))==7)
    check("verified existing public external URLs",{n["href"] for n in page.select('a[href^="https://"]')}=={"https://www.bsp.gov.ph/SitePages/FinancialStability/DirBanksFIList.aspx","https://www.openstreetmap.org/copyright"})
    check("external link protection",all(n.get("target")=="_blank" and "noopener" in n.get("rel",[]) for n in page.select('a[href^="https://"]')))
    check("four explained verification states",len(page.select("[data-how-status]"))==4 and all(x in text for x in ("Verified","Needs Verification","Demonstration Only","Unavailable")))
    check("scope and historical restrictions explained","out of date" in text and "scope" in text and "not automatically" in text)
    check("preferences research separated","not automatically treated as customer satisfaction research" in text and "expectations are not actual banking experiences" in text)
    check("four customer research dimensions",[n.select_one("h3").get_text() for n in page.select("[data-how-satisfaction]")]==["Service Quality","Trust","Digital Banking","Customer Loyalty"])
    check("overall measure is separate","separate reported measure" in text and "does not invent an overall score" in text)
    check("loyalty is not added to questionnaire","Customer Loyalty is not an extra onboarding importance question" in text)
    check("six conceptual matching groups",len(page.select("[data-how-dimension]"))==6)
    check("six actual process steps",len(page.select("[data-how-process] > li"))==6)
    check("current criteria weights described","1–5 importance values" in text and "equal default weights" in text and "repeated priorities" in text)
    check("current bank no inferred quality bonus","without an automatic matching bonus or exclusion" in text)
    check("unsupported/access restrictions acknowledged","ATM/mobile/web access and proximity remain unassessed" in text and "Processing-speed and opening-hours priorities currently remain unassessed" in text)
    check("no size licensing or app safety inference","Bank size is not a substitute" in text and "regulator listing alone" in text and "existence of an app alone" in text)
    check("actual imported config used",modules.HOW_RECOMMENDATION_SETTINGS is DEFAULT)
    check("actual current coverage shown",page.select_one("[data-how-coverage-threshold]").get_text()==f"{DEFAULT.minimum_coverage}%")
    check("other eligibility gates present",f"at least {DEFAULT.minimum_assessable_criteria} assessable criteria" in text and "positive relevant" in text and "current eligible operation evidence" in text and "complete evidence retrieval" in text)
    check("engineering threshold limitation","not a scientifically validated guarantee" in text)
    check("scores separated and unknown not zero","Unknown information stays separate from a confirmed non-match" in text and "not a customer satisfaction score" in text)
    check("exact examples are illustrations",len(page.select("[data-how-example]"))==2 and all("Illustrative example only" in n.get_text() for n in page.select("[data-how-example]")))
    with snapshot.connection(name) as db:identities=data.bank_identities(db)
    check("no example linked to actual bank",all(b["official_name"] not in n.get_text() for b in identities for n in page.select("[data-how-example]")))
    example_a=[dict(kind="service",weight=1,value=v) for v in [1,1,1,1,1,1,1,.65,0,None]]
    example_b=[dict(kind="service",weight=1,value=v) for v in [1,1,1,.8,None,None,None,None,None,None]]
    a,b=score_candidate(example_a),score_candidate(example_b)
    check("example A arithmetic agrees with real unchanged scoring",a["score"]==85 and a["coverage"]==90)
    check("example B arithmetic agrees with real unchanged scoring",b["score"]==95 and b["coverage"]==40 and not b["qualified"])
    check("no fake final eligibility claim","Meets the current coverage threshold; all other eligibility rules still apply." in text)
    with patch.object(modules,"HOW_RECOMMENDATION_SETTINGS",ScoringConfig(minimum_coverage=95,minimum_assessable_criteria=3,minimum_match=5)):
        changed=soup(guest.get("/how-it-works"))
        check("threshold read from config no shadow constant",changed.select_one("[data-how-coverage-threshold]").get_text()=="95%")
        check("scenario explanations follow current config","Insufficient coverage at the current threshold" in changed.select_one('[data-how-scenario=a]').get_text())
    check("original config restored",modules.HOW_RECOMMENDATION_SETTINGS is DEFAULT and DEFAULT.minimum_coverage==70)
    check("implemented privacy only","New and changed passwords" in text and "existing secure hashing" in text and "not a bank-grade certification" in text)
    check("GPS explicit optional","only after you choose detection or refresh" in text and "You can decline" in text)
    check("precise location privacy qualified","temporary page memory" in text and "displayed-area tile requests" in text and "no automatically supplied user origin" in text)
    check("no residence based tracking","registered address is not used as your current location" in text and "no continuous GPS tracking" in text)
    check("Haversine actual distance limitation","Haversine distances are approximate straight-line estimates" in text)
    check("evidence gaps and synthetic separated","not that a bank performs poorly" in text and "Synthetic survey/review material" in text and "does not support live bank matches" in text)
    check("genuine source gaps honestly described","no approved genuine survey-observation source" in text and "not a live review feed" in text)
    check("complete academic disclaimer","System Integration and Architecture course project" in text and "does not provide professional financial advice" in text and "Users should confirm current information directly" in text)
    check("no new misleading AI claim","AI-powered" not in text and "machine learning" not in text)
    check("no new page script or simulator",not page.select(".how-it-works-content script,.how-it-works-content input,.how-it-works-content button"))
    with patch("module_data.rows",wraps=data.rows) as reads:
        guest.get("/how-it-works")
        check("no new page data queries",not reads.called)
    with guest.session_transaction() as s:s["csrf_token"]="isolated-form-token"
    check("page rejects POST",guest.post("/how-it-works",data=dict(csrf_token="isolated-form-token")).status_code==405)
    with snapshot.connection(name) as db:check("all page/navigation GETs preserve database",snapshot.fingerprint(db)==before)
    ids=[n["id"] for n in page.select("[id]")]
    check("one standards document unique IDs",response.data.lstrip().startswith(b"<!DOCTYPE html>") and len(ids)==len(set(ids)) and not page.select("body meta,body link[rel=stylesheet]"))
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
 policy="Only temporary auth fixtures inserted in unique disposable restore. How/navigation requests and live app changes are read-only. Example math uses fictional criteria with no banks, not live recommendations.")
(OUT/"validation/functional_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("How functional",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
# Existing pure engine tests and all existing template/encoding guards.
sys.path.insert(0,str(APP/"database/phase7/scripts"))
import engine_tests,test_template_encoding
for label,module in (("engine",engine_tests),("encoding",test_template_encoding)):
    stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    (OUT/f"validation/{label}_output.txt").write_text(stream.getvalue(),encoding="utf-8")
    (OUT/f"validation/{label}_results.json").write_text(json.dumps(dict(tests=r.testsRun,passed=r.testsRun-len(r.errors)-len(r.failures),failed=len(r.errors)+len(r.failures)),indent=2),encoding="utf-8")
    print(label,r.testsRun,"checks",r.wasSuccessful())
    if not r.wasSuccessful():raise SystemExit(1)
