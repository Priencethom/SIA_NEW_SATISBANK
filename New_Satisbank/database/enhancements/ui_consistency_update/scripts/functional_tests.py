"""Functional/security UI regression checks against a disposable database."""
import io,json,os,secrets,sys,unittest
from pathlib import Path
from urllib.parse import urlencode
from bs4 import BeautifulSoup
from werkzeug.datastructures import MultiDict
from test_support import isolated,account,client_for,connect,OUT,APP
checks=[]
def check(name,actual,expected=True):
 passed=actual==expected
 checks.append(dict(test=name,expected=expected,actual=actual,passed=passed))
def soup(r):return BeautifulSoup(r.data,"html.parser")
demo_email="ui-recovery-"+secrets.token_hex(5)+"@example.invalid"
os.environ["SATISBANK_DEMO_MODE"]="1";os.environ["SATISBANK_DEMO_EMAILS"]=demo_email
with isolated() as (app,name):
 user,email,password,answers=account(name);other,_,_,_=account(name)
 c=client_for(app,user);foreign=client_for(app,other);guest=client_for(app)
 def post(path,data,client=c,csrf=True):
  with client.session_transaction() as s:token=s.get("csrf_token")
  fields=MultiDict(data)
  if csrf:fields.add("csrf_token",token)
  return client.post(path,data=fields,follow_redirects=False)
 routes=["/dashboard","/comparison","/analytics","/recommendations","/bank-profile","/nearby-banks","/save-banks","/profile","/how-it-works","/help-support"]
 for path in routes:
  response=c.get(path);page=soup(response)
  check(path+" renders",response.status_code,200)
  check(path+" one document structure",len(page.select("html"))==len(page.select("head"))==len(page.select("body"))==1)
  check(path+" shared CSS and JS",bool(page.select('link[href$="/css/ui_shared.css"]')) and bool(page.select('script[src$="/js/ui_shared.js"]')))
  check(path+" has toast outlet",len(page.select("[data-toast-region]")),1)
 check("Dashboard quick comparison removed",not soup(c.get("/dashboard")).select("[data-quick-comparison]"))
 comp=soup(c.get("/comparison"))
 check("Comparison three shared combobox declarations",len(comp.select("select[data-bank-select][data-searchable]")),3)
 check("Comparison duplicate saved list removed",not comp.select("[data-saved-comparisons]"))
 banks=[o["value"] for o in comp.select("[data-bank-select='1'] option[value]") if o["value"] and not o.has_attr("disabled")][:3]
 query=urlencode([("bank",b) for b in banks[:2]])
 page=soup(c.get("/comparison?"+query))
 check("Two bank result cards",len(page.select("[data-comp-bank-card]")),2)
 check("Bank identity and badge share header",all(h.select_one(".comp-bank-heading") and h.select_one("[data-flag]") for h in page.select(".comp-bank-card-header")) and len(page.select(".comp-bank-card-header"))==2)
 check("Duplicate bank server rule retained",c.get("/comparison?"+urlencode([("bank",banks[0]),("bank",banks[0])])).status_code,400)
 fields=MultiDict([("comparison_action","save"),("bank",banks[0]),("bank",banks[1]),("service",""),("comparison_name","Isolated UI review")])
 result=post("/comparison",fields)
 check("Save comparison redirects",result.status_code,302)
 bookmarks=soup(c.get("/save-banks?tab=comparisons"))
 check("Saved comparison shown in Bookmarks","Isolated UI review" in bookmarks.get_text())
 with connect(name) as db,db.cursor() as cur:
  cur.execute("SELECT comparison_id FROM sb_saved_comparisons WHERE user_id=%s",(user,));comparison_id=cur.fetchone()[0]
 check("Saved comparison owner isolation",foreign.get("/comparison?open="+str(comparison_id)).status_code,404)
 check("Comparison missing CSRF rejected",post("/comparison",fields,csrf=False).status_code,400)
 page=soup(c.get("/analytics"))
 check("Analytics standalone search removed",not page.select("#analytics-bank-search"))
 check("Analytics shared bank combobox",bool(page.select("#analytics-bank[data-searchable]")))
 check("Synthetic Analytics still functional",c.get("/analytics?classification=synthetic").status_code,200)
 page=soup(c.get("/recommendations"))
 check("Recommendation standalone search removed",not page.select("#rec-search"))
 check("Recommendation shared bank combobox",bool(page.select("#rec-bank[data-searchable]")))
 check("Recommendation modal trigger and dialog",bool(page.select("[data-preferences-open]")) and bool(page.select("[data-preferences-dialog]")))
 for value in range(1,6):
  c.get("/survey?edit=1&return_to=recommendations")
  current=MultiDict(answers);current["intent"]="save";current["service_quality"]=str(value)
  check("Existing survey saves rating "+str(value),post("/survey",current).status_code,302)
  page=soup(c.get("/recommendations"));rating=page.select(".ui-importance")[0]
  check("Five displayed stars for rating "+str(value),len(rating.select("[data-active]")),5)
  check("Correct active stars for rating "+str(value),len(rating.select('[data-active="true"]')),value)
  check("Accessible numeric meaning rating "+str(value),str(value)+" out of 5" in rating.get("aria-label",""))
 check("Survey ownership injection rejected",c.get("/survey?user_id="+str(other)).status_code,400)
 check("Survey save missing CSRF rejected",post("/survey",answers,csrf=False).status_code,400)
 check("Survey invalid rating rejected",post("/survey",dict(answers,service_quality="6",intent="save")).status_code,422)
 page=soup(c.get("/profile"))
 check("Profile shared preference dialog",bool(page.select("[data-preferences-dialog]")) and bool(page.select("[data-preferences-open]")))
 check("Personal Information default avatar",bool(page.select('[data-profile-section="personal"] [aria-label="Default profile avatar"]')))
 page=soup(c.get("/bank-profile?bank="+banks[0]))
 check("Bank Profile standalone search removed",not page.select("#bp-search"))
 check("Classification searchable",bool(page.select("#bp-classification[data-searchable]")))
 check("Internal bank ID hidden from eyebrow",all(banks[0] not in p.get_text() for p in page.select(".bp-eyebrow")))
 page=soup(c.get("/nearby-banks"))
 check("Nearby standalone searches removed",not page.select("#nb-search,#nb-locality-search"))
 check("Nearby bank and both locality fields enhanced",len(page.select("select[data-searchable]")),3)
 check("Leaflet map and payload retained",bool(page.select("#nb-map")) and bool(page.select("#nb-data")))
 page=soup(c.get("/how-it-works"))
 check("How It Works getting started removed",not page.select('[data-how-section="getting-started"]'))
 check("How It Works four feature cards",len(page.select(".how-highlight")),4)
 for path in ("/login","/register","/forgot-password","/privacy-policy","/terms-and-conditions"):
  response=guest.get(path);check(path+" authentication route renders",response.status_code,200)
  check(path+" shared toast outlet",bool(soup(response).select("[data-toast-region]")))
 page=soup(guest.get("/login"))
 check("Login Quick Tour public controls",bool(page.select("[data-quick-tour]")) and bool(page.select("[data-tour-open]")))
 check("Login actions retained",bool(page.select('form[action="/guest"]')) and bool(page.select('a[href="/register"]')) and bool(page.select('a[href="/forgot-password"]')))
 for path in ("/profile","/survey","/save-banks"):
  check(path+" unauthenticated guard",guest.get(path).status_code,302)
 for kind in ("success","error","warning","info"):
  with guest.session_transaction() as state:state["_flashes"]=[(kind,"Isolated <script>alert(1)</script> notification check")]
  page=soup(guest.get("/login"));node=page.select_one("[data-toast]")
  check(kind+" flash escaped in toast",node.get("data-kind")==kind and not node.select("script") and "<script>" in node.get_text())
 # Existing complete authentication regression suite, with only its isolated email fixture aligned.
 sys.path.insert(0,str(APP))
 import test_auth
 test_auth.EMAIL=demo_email
 result=unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromModule(test_auth))
 check("Existing authentication regression suite",result.wasSuccessful())
 checks.append(dict(test="Existing authentication suite test count",expected="executed",actual=result.testsRun,passed=result.testsRun>0))
 if result.failures or result.errors:
  (OUT/"auth_regression_failures.txt").write_text("\n".join(text for _,text in result.failures+result.errors),encoding="utf8")
report=dict(environment="Disposable database and fictional accounts only; database removed on exit",checks=checks,passed=sum(c["passed"] for c in checks),failed=sum(not c["passed"] for c in checks))
(OUT/"functional_results.json").write_text(json.dumps(report,indent=2),encoding="utf8")
print(json.dumps({k:v for k,v in report.items() if k!="checks"},indent=2))
print(json.dumps([c for c in checks if not c["passed"]],indent=2))
