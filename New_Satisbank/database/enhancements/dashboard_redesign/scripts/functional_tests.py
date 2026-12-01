"""Dashboard, evidence gates, regressions and security in a disposable DB."""
from copy import deepcopy
from datetime import date
import io,json,sys,unittest,os,subprocess
from unittest.mock import patch
from bs4 import BeautifulSoup
from fixtures import populated
from dashboard_data import summarize, dashboard_context, logo_catalog, DIMENSIONS
from recommendation_engine import evaluate
from browser_dashboard import capture

def validate(app,client,out):
    from app import DB_CONFIG,get_db_connection
    assert DB_CONFIG["database"].startswith("satisbank_rp_test_")
    checks={}
    def check(name,value):
        checks[name]=bool(value)
        if not value: print("FAILED",name)
    def soup(response):return BeautifulSoup(response.data,"html.parser")
    response=client.get("/dashboard");page=soup(response)
    check("dashboard status",response.status_code==200)
    check("all eleven requirements",all(page.select(f'[data-section="{i}"]') for i in range(1,12)))
    check("actual account first name",page.select_one(".dash-eyebrow").get_text(strip=True)=="Welcome back, Academic!")
    check("five unavailable ratings, no zero substitutes",len(page.select(".dash-rating-value"))==5 and all(x.get_text(strip=True)=="—" for x in page.select(".dash-rating-value")))
    check("no irrelevant private detail or complete preference breakdown",not page.select(".preference-summary") and b"Fictional locality" not in response.data and not page.select(".dash-welcome meter"))
    check("no meaningless empty chart",not page.select(".dash-chart") and not page.select("meter"))
    check("comparison uses all canonical banks",len(page.select("#bank-1 option"))==50)
    check("three labelled native accessible selects",len(page.select("select[name=bank]"))==3 and all(page.find("label",attrs={"for":x["id"]}) for x in page.select("select[name=bank]")))
    for query in ["bank=SB-001&bank=SB-002","bank=SB-001&bank=SB-002&bank=SB-003"]:
        check("comparison valid "+query,client.get("/comparison?"+query).status_code==200)
    for query in ["bank=SB-001","bank=SB-001&bank=SB-001","bank=SB-001&bank=NOT-A-BANK","bank=SB-001&bank=SB-002&bank=SB-003&bank=SB-004"]:
        check("comparison rejects "+query,client.get("/comparison?"+query).status_code==400)
    check("csrf save protection",client.post("/save-banks",data={"bank":"SB-001","action":"save"}).status_code==400)

    source=populated()
    context=summarize(source["satisfaction"],source["banks"])
    check("populated five scale-correct sample-counted cards",len(context["cards"])==5 and all(c["value"] is not None and c["low"]==1 and c["high"]==5 and c["count"]>0 for c in context["cards"]))
    check("rankings limited ten; top cards five; digital ten",len(context["rankings"])==10 and len(context["top_banks"])==5 and len(context["digital"])==10)
    check("ties use competition ranks", [b["rank"] for b in context["rankings"][:3]]==[1,1,3])
    check("descending rating sort",all(a["overall"]>=b["overall"] for a,b in zip(context["rankings"],context["rankings"][1:])))
    check("evidence-supported insights",len(context["insights"])==2)
    check("canonical existing bank logo lookup",logo_catalog()["SB-007"].endswith("7_BDOUnibank.png"))
    check("all mapped logos exist",all((out.parents[2]/"static"/path).is_file() for path in logo_catalog().values()))
    for field,value in [("evidence_status","UNVERIFIED"),("valid_until","2000-01-01"),("verified_on","2999-01-01"),
            ("comparable",False),("sample_count",0),("sample_count",None),("sample_count",1.5),("value","NaN"),
            ("value",99),("scale_max",1),("instrument",""),("population",""),("period",""),("source_url","javascript:alert(1)"),
            ("data_label","DEMO ONLY"),("evidence_scope","SECONDARY_INDICATOR")]:
        bad=deepcopy(source["satisfaction"])
        for row in bad:row[field]=value
        check("research rejects "+field+"="+str(value),all(c["value"] is None for c in summarize(bad,source["banks"])["cards"]))
    check("unreleased identities excluded",not summarize(source["satisfaction"],[])["rankings"])
    conflict=deepcopy(source["satisfaction"]);conflict[0]["instrument"]="Different research instrument"
    check("incomparable overall cohorts excluded",summarize(conflict,source["banks"])["cards"][0]["value"] is None)
    duplicate=deepcopy(source["satisfaction"]);duplicate.append(deepcopy(duplicate[0]))
    check("duplicate bank measurement excluded",all(b["bank_id"]!="SB-001" for b in summarize(duplicate,source["banks"])["rankings"]))
    nooverall=[r for r in source["satisfaction"] if r["dimension"]!="overall_satisfaction"]
    check("overall never invented from other dimensions",not summarize(nooverall,source["banks"])["rankings"])
    result=evaluate(source)
    check("fixture uses original recommendation engine",result["state"]=="available" and all(r["coverage"]>=70 for r in result["results"]))
    with patch("modules.recommend",return_value=result) as recommendation, patch("module_data.satisfaction",return_value=source["satisfaction"]), patch("module_data.recommendation_rows",return_value=source["banks"]):
        rendered=client.get("/dashboard");pop=soup(rendered)
        check("shared engine called once",recommendation.call_count==1)
        check("preview limited three",len(pop.select(".dash-recommendation"))==3)
        check("top bank five; rankings ten",len(pop.select(".dash-top-banks li"))==5 and len(pop.select(".dash-ranking-table tbody tr"))==10)
        check("digital populated chart",len(pop.select(".dash-chart-row"))==10)
        check("research context visible",b"Fictional review cohort" in rendered.data)
        check("recommendation save uses csrf existing endpoint",all(f.get("action")=="/save-banks" and f.select_one("input[name=csrf_token]") for f in pop.select(".dash-recommendation form")))
        check("logo img and neutral fallbacks",bool(pop.select(".dash-bank-logo[src]")) and bool(pop.select(".dash-bank-fallback")))
        check("match score distinct from satisfaction",b"preference match" in rendered.data and b"separate from customer satisfaction" in rendered.data)
        for image in pop.select(".dash-bank-logo[src]"):
            check("logo asset "+image["src"],client.get(image["src"]).status_code==200)
        populated_browser=capture(app,client,out/"screenshots/populated_fictional","populated")
        (out/"validation/populated_browser.json").write_text(json.dumps(populated_browser,indent=2),encoding="utf-8")
        check("populated browser assertions",populated_browser["failed"]==0)

    with patch("modules.recommend",return_value=dict(result,state="insufficient_evidence",results=[])):
        check("ineligible recommendations not displayed",not soup(client.get("/dashboard")).select(".dash-recommendation"))
    with patch("modules.recommend",return_value=dict(state="database_unavailable",results=[])):
        check("engine failure returns 503",client.get("/dashboard").status_code==503)
    with patch("modules.dashboard_context",side_effect=RuntimeError("fictional failure")):
        check("database exception safe 503",client.get("/dashboard").status_code==503)
    with patch("mysql.connector.connect",return_value=None):
        check("database unavailable safe 503",client.get("/dashboard").status_code==503)

    with client.session_transaction() as state:user=state["user_id"];token=state["csrf_token"]
    with get_db_connection() as db, db.cursor() as cur:
        cur.execute("UPDATE users SET full_name=%s WHERE id=%s",("Updated Fictional Account",user));db.commit()
    check("greeting retrieves actual account instead of stale session",b"Welcome back, Updated!" in client.get("/dashboard").data)
    with get_db_connection() as db, db.cursor() as cur:
        cur.execute("UPDATE users SET full_name=%s WHERE id=%s",("<script>alert(1)</script>",user));db.commit()
    check("greeting is HTML escaped",b"Welcome back, <script>" not in client.get("/dashboard").data)
    with get_db_connection() as db, db.cursor() as cur:
        cur.execute("UPDATE users SET full_name=%s WHERE id=%s",("Academic Review Account",user));db.commit()
    answers=dict(csrf_token=token,intent="save",client_type="prospective",services=["SVC_CHECKING"],
        preferences=["PREF_01"],service_quality="2",trust_security="3",digital_banking="5",accessibility=["No specific preference"])
    with patch("modules.recommend",return_value=dict(state="insufficient_evidence",results=[])) as service:
        check("preference update saves",client.post("/survey",data=answers).status_code==302)
        client.get("/dashboard")
        prefs=service.call_args.args[2]
        check("fresh updated preferences supplied to shared engine",prefs["answers"]["client_type"]=="prospective" and prefs["importance_weights"]["digital_banking"]==5)
    for path in ["/comparison","/analytics","/recommendations","/bank-profile","/nearby-banks","/save-banks","/profile","/profile?edit=1","/profile?password=1","/survey","/how-it-works"]:
        r=client.get(path)
        check("module regression "+path,r.status_code==200 and b"js/dashboard.js" not in r.data and b"css/1-dashboard/dashboard.css" not in r.data)
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as state:token=state["csrf_token"]
    guest.post("/guest",data={"csrf_token":token})
    g=guest.get("/dashboard")
    check("guest safe greeting and sign in action",g.status_code==200 and b"Welcome to SatisBank" in g.data and b"Sign in for personalized recommendations" in g.data)
    check("anonymous dashboard redirects login",app.test_client().get("/dashboard").status_code==302)
    # Root auth and Phase 7 pure recommendation tests: original files run unchanged.
    sys.path.insert(0,str(out.parents[2]/"database/phase7/scripts"))
    env=dict(os.environ,SATISBANK_DB_NAME=DB_CONFIG["database"])
    run=subprocess.run([sys.executable,str(out/"scripts/regression_suite.py")],
        cwd=out.parents[2],env=env,capture_output=True,text=True)
    (out/"validation/regression_tests.txt").write_text(run.stdout+run.stderr,encoding="utf-8")
    check("original auth and engine regressions",run.returncode==0)
    output=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
                regression_cases=json.loads((out/"validation/regression_cases.json").read_text())["tests"],fixture_policy="In-memory fictional research; all account modifications isolated.")
    (out/"validation/functional_results.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print("Functional checks",output["passed"],"passed;",output["failed"],"failed; regression cases",output["regression_cases"])
    if output["failed"]:raise SystemExit(1)
