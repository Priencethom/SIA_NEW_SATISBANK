"""Read-only route/content/support tests; any account fixtures stay in a disposable restore."""
import sys,json,secrets,unittest,io,os
from collections import Counter
from unittest.mock import patch
from urllib.parse import urlsplit,parse_qs,unquote
from bs4 import BeautifulSoup
from werkzeug.security import generate_password_hash
from snapshot_help import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
import help_center_data as content
from recommendation_config import DEFAULT,ScoringConfig
checks={};support={}
def check(key,value):checks[key]=bool(value)
def soup(r):return BeautifulSoup(r.data,"html.parser")
def support_check(key,value):support[key]=bool(value);check("support "+key,value)
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;app.testing=True
    with snapshot.connection(name) as db,db.cursor() as cur:
        users=[]
        for complete in (1,0):
            cur.execute("INSERT INTO users(username,full_name,email,password,onboarding_completed,session_version) VALUES(%s,'Help Test Account',%s,%s,%s,1)",("help-"+secrets.token_hex(5),"help-"+secrets.token_hex(5)+"@example.invalid",generate_password_hash(secrets.token_urlsafe(24)),complete))
            users.append(cur.lastrowid)
        db.commit();before=snapshot.fingerprint(db)
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as s:s["guest"]=True
    user=app.test_client()
    with user.session_transaction() as s:s.update(user_id=users[0],user="Help Test Account",session_version=1)
    incomplete=app.test_client()
    with incomplete.session_transaction() as s:s.update(user_id=users[1],user="Help Test Account",session_version=1)
    r=guest.get("/help-support");page=soup(r);root=page.select_one("[data-help-root]");text=root.get_text(" ",strip=True)
    check("reuse existing Help route",r.status_code==200 and any(rule.endpoint=="helpSupport" and rule.rule=="/help-support" for rule in app.url_map.iter_rules()))
    check("no duplicate Help route",sum(rule.endpoint=="helpSupport" for rule in app.url_map.iter_rules())==1)
    check("exact title shared once",len(page.select("h1"))==1 and page.select_one("h1").get_text()=="Help Center")
    check("requested page description","Find answers, explore helpful guides and learn how to make the most of SatisBank." in page.get_text())
    check("exact introduction","How can we help you?" in text and "Search for answers to your questions about SatisBank." in text)
    check("nineteen requirements",{int(x) for e in root.select("[data-help-requirement]")+[root] for x in e.get("data-help-requirement","").split()}==set(range(1,20)))
    check("six category cards",len(root.select("[data-help-category]"))==6)
    check("seven category filters",len(root.select("[data-help-filter]"))==7)
    check("52 FAQ records",len(content.FAQS)==len(root.select("[data-help-faq]"))==52)
    check("category membership counts",Counter(e["data-help-faq-category"] for e in root.select("[data-help-faq]"))=={"getting-started":6,"account":9,"ratings":9,"recommendations":8,"features":12,"privacy":8})
    check("single authoritative questions and answers",all(page.select_one("#hc-question-"+f[0]).get_text(strip=True)==f[2] and page.select_one("#hc-answer-"+f[0]+" p").get_text()==f[3].format(coverage="70",assessable=2) for f in content.FAQS))
    check("search accessible",root.select_one("[data-help-search]")["placeholder"]=="Search help topics..." and page.select_one('label[for="hc-search"]') is not None)
    check("result count not hardcoded",str(len(content.FAQS)) in root.select_one("[data-help-count]").get_text())
    check("default all and collapsed",root.select_one("[data-help-filter=all]")["aria-pressed"]=="true" and all(e["aria-expanded"]=="false" for e in root.select("[data-help-toggle]")))
    check("ten expandable guides",len(root.select("[data-help-guide]"))==10 and all(e.select_one("ol li") and e.select_one("a[href]") for e in root.select("[data-help-guide]")))
    check("fourteen troubleshooting topics",len(root.select(".hc-issue"))==14)
    check("recommendation short six stages",len(root.select(".hc-process li"))==6)
    check("config original actual DEFAULT",content.DEFAULT is DEFAULT and DEFAULT.minimum_coverage==70)
    check("coverage guide actual DEFAULT",root.select_one("[data-help-coverage]").get_text()=="70%")
    check("threshold and other eligibility stated","70%" in root.select_one("#hc-answer-threshold").get_text() and "at least 2 assessable criteria" in text and "Coverage alone is not enough" in text)
    with patch.object(content,"DEFAULT",ScoringConfig(minimum_coverage=95,minimum_assessable_criteria=3)):
        changed=soup(guest.get("/help-support"))
        check("no separate coverage constant",changed.select_one("[data-help-coverage]").get_text()=="95%" and "95%" in changed.select_one("#hc-answer-threshold").get_text() and "at least 3 assessable criteria" in changed.get_text())
    check("unchanged config restored",content.DEFAULT is DEFAULT and DEFAULT.minimum_coverage==70)
    check("real email verification explained","current password" in root.select_one("#hc-answer-email").get_text() and "no email-link or one-time-code" in root.select_one("#hc-answer-email").get_text())
    check("recovery limitation no fake email service","not a secure production recovery" in text and "does not send a recovery email" in text)
    check("eight question onboarding unchanged","existing eight-question" in text and "Update Onboarding Questionnaire" in text)
    check("actual rating mean with separate overall","arithmetic mean" in text and "not an invented average" in text)
    check("satisfaction research four dimensions",all(x in text for x in ("Service Quality","Trust","Digital Banking","Customer Loyalty")))
    check("no private research substitution","private onboarding" in text and "separate from public research" in text and "synthetic demonstrations" in text)
    check("match coverage distinguished","weighted fit" in text and "weighted share" in text)
    check("unsupported matching transparent","ATM/mobile/web" in text and "proximity" in text and "remain unassessed" in text)
    check("actual compare limit and save","two or three different" in text and "Save Comparison" in text and "Open Comparison" in text)
    check("nearby actual methods","Use My Current Location" in text and "Select City or Municipality" in text)
    check("distance Haversine truthful","Haversine" in text and "straight-line" in text and "not road distance or travel time" in text)
    check("qualified privacy location","temporary page memory" in text and "displayed-area tile requests" in text and "No continuous GPS tracking" in text)
    check("institution text from authorized brief","Pangasinan State University" in text and "Urdaneta City Campus" in text)
    check("academic and banking disclaimer","Academic course project" in text and "not a production banking system" in text and "not an official banking institution" in text)
    check("existing legal docs and How reused",{"/privacy-policy","/terms-and-conditions","/how-it-works"}=={e["href"] for e in root.select("[data-help-section=legal] a")})
    check("signed-in Help",user.get("/help-support").status_code==200)
    check("anonymous login guard",app.test_client().get("/help-support").status_code==302)
    check("incomplete onboarding guard",incomplete.get("/help-support").status_code==302 and incomplete.get("/help-support").location.endswith("/survey"))
    stale=app.test_client()
    with stale.session_transaction() as s:s.update(user_id=users[0],user="Help Test Account",session_version=9999)
    check("expired session guard",stale.get("/help-support").status_code==302)
    for url in sorted({e["href"] for e in root.select('a[href^="/"]')}):
        result=user.get(url)
        check("internal route "+url,result.status_code in (200,302))
    with patch("mysql.connector.connect") as connect:
        guest.get("/help-support")
        check("guest Help no new database query",not connect.called)
    with guest.session_transaction() as s:s["csrf_token"]="isolated-help-form-token"
    check("Help rejects POST",guest.post("/help-support",data={"csrf_token":"isolated-help-form-token"}).status_code==405)
    ids=[e["id"] for e in page.select("[id]")]
    check("valid unique ID document",r.data.lstrip().startswith(b"<!DOCTYPE html>") and len(ids)==len(set(ids)) and not page.select("body meta,body link[rel=stylesheet]"))
    check("no support form ticket action",not root.select("form,textarea"))
    original=app.config.get("SUPPORT_EMAIL","")
    with patch.dict(app.config,SUPPORT_EMAIL=""):
        missing=soup(guest.get("/help-support"))
        support_check("empty missing message and no dead action","Support contact information is not available yet." in missing.get_text() and not missing.select("[data-help-contact]"))
    test_address="help+review@example.invalid"
    with patch.dict(app.config,SUPPORT_EMAIL=test_address):
        configured=soup(guest.get("/help-support"));link=configured.select_one("[data-help-contact]")
        parsed=urlsplit(link["href"])
        support_check("configured address actual value",configured.select_one("[data-help-support-email]").get_text()==test_address)
        support_check("mailto encoded address",parsed.scheme=="mailto" and unquote(parsed.path)==test_address)
        support_check("only fixed subject no private body",parse_qs(parsed.query)=={"subject":["SatisBank Support Request"]})
        support_check("no private account details",not any(x in link["href"] for x in ("How Test","Help Test","user_id","session","address","password")))
    for i,value in enumerate((None,123,"","bad","javascript:alert(1)","a@example.invalid\r\nBcc:other@example.invalid","a@example.invalid?body=secret","<b>@example.invalid",".bad@example.invalid","a..b@example.invalid","a@"+"a"*64+".invalid")):
        support_check("unsafe configuration rejected "+str(i),content.support_contact(value)==dict(email="",url=""))
    support_check("whitespace trimmed",content.support_contact("  help@example.invalid  ")["email"]=="help@example.invalid")
    with patch.dict(app.config,SUPPORT_EMAIL='<script>alert(1)</script>'):
        invalid=soup(guest.get("/help-support"))
        support_check("invalid rendered honestly",invalid.select_one("[data-help-support-missing]") is not None and not invalid.select("[data-help-contact]"))
    support_check("runtime config preserved",app.config.get("SUPPORT_EMAIL","")==original)
    with snapshot.connection(name) as db:check("all page/route actions preserve restored DB",snapshot.fingerprint(db)==before)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
scope="Only random temporary completed/incomplete account fixtures in a unique disposable restore. Live DB read-only. Support config examples use reserved example.invalid and send no email.")
(OUT/"validation/functional_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
(OUT/"validation/support_results.json").write_text(json.dumps(dict(passed=sum(support.values()),failed=sum(not v for v in support.values()),checks=support,live_configured=bool(content.support_contact(app.config.get("SUPPORT_EMAIL",""))["email"])),indent=2),encoding="utf-8")
print("Help functional",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
sys.path.insert(0,str(APP/"database/phase7/scripts"))
import engine_tests,test_template_encoding
for label,module in (("engine",engine_tests),("encoding",test_template_encoding)):
    stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    (OUT/f"validation/{label}_output.txt").write_text(stream.getvalue(),encoding="utf-8")
    (OUT/f"validation/{label}_results.json").write_text(json.dumps(dict(tests=r.testsRun,passed=r.testsRun-len(r.errors)-len(r.failures),failed=len(r.errors)+len(r.failures)),indent=2),encoding="utf-8")
    print(label,r.testsRun,"checks",r.wasSuccessful())
    if not r.wasSuccessful():raise SystemExit(1)
