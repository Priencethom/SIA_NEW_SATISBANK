"""Comparison functionality, evidence, storage/security and unchanged-engine regression."""
from contextlib import ExitStack
from copy import deepcopy
import json,os,subprocess,sys
from unittest.mock import patch
from bs4 import BeautifulSoup
from mysql.connector import Error
from snapshot_comparison import snapshot,OUT,APP
import comparison_store as store
from comparison_policy import flags
from comparison_data import context
from recommendation_engine import evaluate
sys.path.insert(0,str(APP/"database/enhancements/bank_profile_redesign/scripts"))
from profile_fixtures import fixture

def validate(app,client):
    from app import DB_CONFIG,get_db_connection
    import module_data as data
    assert DB_CONFIG["database"].startswith("satisbank_rp_test_")
    checks={}
    def check(name,value):
        checks[name]=bool(value)
        if not value:print("FAILED",name)
    def soup(response):return BeautifulSoup(response.data,"html.parser")
    initial=client.get("/comparison");page=soup(initial)
    check("initial no automatic selection",initial.status_code==200 and bool(page.select_one("[data-comparison-empty]")) and not page.select("[data-comp-bank-card],meter"))
    check("43 inventory identities all bank selects",all(len(s.select("option"))==44 for s in page.select("[data-bank-select]")))
    check("actual 17 categories plus All",len(page.select("#comparison-service option"))==18)
    for query,count in [("bank=SB-007&bank=SB-009",2),("bank=SB-006&bank=SB-009&bank=SB-020",3)]:
        response=client.get("/comparison?"+query);p=soup(response)
        check(str(count)+" bank results",response.status_code==200 and len(p.select("[data-comp-bank-card]"))==count)
        check(str(count)+" five aligned dimensions",len(p.select("[data-satisfaction-cell]"))==5*count)
        check(str(count)+" honest missing ratings",not p.select("meter") and len(p.select("[data-no-chart]"))==1)
    response=client.get("/comparison?bank=SB-007&bank=SB-009");page=soup(response)
    requirements={int(v) for e in page.select("[data-requirement]") for v in e["data-requirement"].split()}
    check("all fifteen requirements",requirements==set(range(1,16)))
    check("neutral insufficient evidence flags",all("Insufficient Data" in e.get_text() for e in page.select("[data-flag]")))
    check("no fabricated personalized scores",all("N/A" in e.get_text() for e in page.select(".comp-match-values")))
    check("bank profiles canonical links",bool(page.select('a[href="/bank-profile?bank=SB-007"]')))
    candidate=soup(client.get("/comparison?candidate=SB-007"))
    check("candidate preselected no results",candidate.select_one("#comparison-bank-1").select_one("option[selected]")["value"]=="SB-007" and not candidate.select("[data-comp-bank-card]"))
    linked=soup(client.get("/comparison?candidate=SB-044"))
    check("outside-inventory canonical deep link preserved",len(linked.select("#comparison-bank-1 option"))==45)
    for query in ["bank=SB-001","bank=SB-001&bank=SB-001","bank=SB-001&bank=BAD","bank=SB-001&bank=SB-002&bank=SB-003&bank=SB-004","service=BAD","candidate=BAD","open=not-an-id"]:
        check("invalid input "+query,client.get("/comparison?"+query).status_code==400)
    check("optional empty third omitted server fallback",client.get("/comparison?bank=SB-007&bank=SB-009&bank=").status_code==200)
    ids=[e["id"] for e in page.select("[id]")]
    check("no duplicate HTML IDs",len(ids)==len(set(ids)))
    for image in page.select("img.comp-logo"):
        check("logo "+image["src"],client.get(image["src"]).status_code==200)
    with client.session_transaction() as state:user=state["user_id"];token=state["csrf_token"]
    def post(values,csrf=True):
        return client.post("/comparison",data={**({"csrf_token":token} if csrf else {}),**values})
    def saved():
        with get_db_connection() as db:return store.list_saved(db,user)
    check("csrf save blocked",post(dict(comparison_action="save",bank=["SB-007","SB-009"]),False).status_code==400)
    response=post(dict(comparison_action="save",bank=["SB-007","SB-009"],service="SVC_SAVINGS",comparison_name="Isolated comparison"))
    check("successful permanent save",response.status_code==302 and len(saved())==1)
    saved_id=saved()[0]["comparison_id"]
    post(dict(comparison_action="save",bank=["SB-009","SB-007"],service="SVC_SAVINGS",comparison_name="Reordered"))
    check("set/category duplicate prevention and updated order",len(saved())==1 and saved()[0]["banks"]==["SB-009","SB-007"])
    reopened=soup(client.get("/comparison?open="+str(saved_id),follow_redirects=True))
    check("reopen preferred order",reopened.select_one("#comparison-bank-1 option[selected]")["value"]=="SB-009")
    check("reopen category",reopened.select_one("#comparison-service option[selected]")["value"]=="SVC_SAVINGS")
    with get_db_connection() as db:
        other=data.rows(db,"SELECT id FROM users WHERE id<>%s ORDER BY id LIMIT 1",(user,))[0]["id"]
        try:store.get_saved(db,other,saved_id);denied=False
        except store.ComparisonNotFound:denied=True
        check("cross-account read blocked",denied)
        try:store.delete(db,other,saved_id);denied=False
        except store.ComparisonNotFound:denied=True
        check("cross-account delete blocked",denied)
    check("unconfirmed deletion blocked",post(dict(comparison_action="delete",comparison_id=saved_id)).status_code==400)
    check("unknown saved record opaque 404",client.get("/comparison?open=999999999").status_code==404)
    with patch("modules.comparison_store.save",side_effect=Error("Isolated fictional failure")):
        check("save failure 503",post(dict(comparison_action="save",bank=["SB-007","SB-009"])).status_code==503)
    post(dict(comparison_action="save",bank=["SB-009","SB-007"],service="SVC_SAVINGS",comparison_name="<script>alert(1)</script>"))
    html=client.get("/comparison").data
    check("saved name escaped",b"<script>alert(1)</script>" not in html and b"&lt;script&gt;" in html)
    check("confirmed delete successful",post(dict(comparison_action="delete",comparison_id=saved_id,delete_confirm="yes")).status_code==302 and not saved())
    for banks in [["SB-007"],["SB-007","SB-007"],["SB-007","BAD"]]:
        check("save server bank validation "+str(banks),post(dict(comparison_action="save",bank=banks)).status_code==400)
    check("save invalid category blocked",post(dict(comparison_action="save",bank=["SB-007","SB-009"],service="BAD")).status_code==400)
    check("save name bounded",post(dict(comparison_action="save",bank=["SB-007","SB-009"],comparison_name="x"*101)).status_code==400)
    with patch("modules.comparison_context",side_effect=RuntimeError("Fictional read error")):
        check("database error safe",client.get("/comparison").status_code==503)
    with patch("mysql.connector.connect",return_value=None):
        check("database connection failure safe",client.get("/comparison").status_code==503)

    # Classification consumes existing engine outputs; no alternative score calculation.
    criteria=[dict(state="matched",label="Supported service",reason="Fictional verified service")]
    def item(bank,score,coverage=100,qualified=True):
        return dict(bank_id=bank,score=score,coverage=coverage,qualified=qualified,supported_count=4,criteria=criteria)
    def result(items):return dict(state="available",results=[r for r in items if r["qualified"]],evaluated=items)
    cases=[
        ("three bands",[item("A",90),item("B",65),item("C",40)],["best","alternative","less"]),
        ("tied best",[item("A",90),item("B",90)],["best","best"]),
        ("no forced negative",[item("A",95),item("B",85)],["best","alternative"]),
        ("no best below approved best boundary",[item("A",70),item("B",65)],["alternative","alternative"]),
        ("all low no best",[item("A",50),item("B",40)],["less","less"]),
        ("exact boundaries",[item("A",75),item("B",60)],["best","alternative"]),
        ("low coverage not negative",[item("A",40,50)],["insufficient"]),
        ("unqualified no negative",[item("A",40,100,False)],["insufficient"])]
    for name,items,expected in cases:
        actual=flags(result(items),[r["bank_id"] for r in items])
        check("approved flags "+name,[actual[r["bank_id"]]["state"] for r in items]==expected)
    check("engine failure never supplies a flag",flags(dict(state="database_unavailable",results=[item("A",90)]),["A"])["A"]["state"]=="insufficient")

    source=fixture()
    for measurement in source["satisfaction"]:
        if measurement["bank_id"]=="SB-009":measurement["value"]=1.2
    engine_result=evaluate(source)
    source["profile_rates"][0]["rate_unit"]="PERCENTAGE_POINTS"
    source["profile_rates"][0]["disclosure_status"]="NUMERIC"
    source["profile_fees"][0]["disclosure_status"]="NUMERIC"
    # Two categories and product-linked rows demonstrate actual category filtering.
    products=source["profile_products"]+[dict(source["profile_products"][0],product_id="FICTIONAL-LOAN",product_name="Fictional Housing Loan",service_id="SVC_HOUSING_LOAN",service_name="Housing Loans")]
    with ExitStack() as stack:
        stack.enter_context(patch("comparison_data.recommend",return_value=engine_result))
        for target,value in [("module_data.recommendation_rows",source["banks"]),("module_data.satisfaction",source["satisfaction"]),
            ("module_data.bank_profile",source["profile"]),("module_data.eligible_services",source["profile_services"]),
            ("module_data.products",products),("module_data.interest_rates",source["profile_rates"]),("module_data.fees",source["profile_fees"])]:
            stack.enter_context(patch(target,return_value=value))
        populated=client.get("/comparison?bank=SB-007&bank=SB-009&bank=SB-001");p=soup(populated)
        check("populated grouped five-dimensional chart",len(p.select(".comp-chart-group"))==5 and len(p.select(".comp-chart-row"))==15)
        check("populated original engine match shown",bool(p.select(".comp-match-values meter")))
        filtered=client.get("/comparison?bank=SB-007&bank=SB-009&service=SVC_SAVINGS")
        fp=soup(filtered)
        check("category excludes unrelated products",b"Fictional Housing Loan" not in filtered.data and b"Fictional Savings Product" in filtered.data)
        check("general satisfaction preserved by filter",len(fp.select("[data-satisfaction-cell]"))==10)
        unfiltered=soup(client.get("/comparison?bank=SB-007&bank=SB-009"))
        check("category never changes overall recommendation scores",[e.get_text() for e in fp.select(".comp-match-values")]==[e.get_text() for e in unfiltered.select(".comp-match-values")])
        check("aggregate feedback available",b"Fictional aggregate feedback" in filtered.data)
        from comparison_populated_browser import capture_populated
        check("populated browser assertions",capture_populated(app,client)["failed"]==0)
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as state:gcsrf=state["csrf_token"]
    guest.post("/guest",data={"csrf_token":gcsrf});guest.get("/login")
    with guest.session_transaction() as state:gcsrf=state["csrf_token"]
    check("guest comparison allowed",guest.get("/comparison?bank=SB-007&bank=SB-009").status_code==200)
    check("guest cannot save",guest.post("/comparison",data=dict(csrf_token=gcsrf,comparison_action="save",bank=["SB-007","SB-009"])).location.endswith("/login"))
    check("anonymous protected",app.test_client().get("/comparison").status_code==302)
    for path in ["/dashboard","/bank-profile","/bank-profile?bank=SB-007","/recommendations","/profile","/survey","/save-banks","/nearby-banks","/analytics"]:
        response=client.get(path)
        check("unchanged module "+path,response.status_code==200 and b"js/comparison.js" not in response.data)
    for path in ["templates/2-comparison/comparison.html","static/css/2-comparison/comparison.css","static/css/2-comparison/bootstrap-grid.scoped.css","static/js/comparison.js"]:
        raw=(APP/path).read_bytes()
        check("UTF-8 no BOM "+path,not raw.startswith(b"\xef\xbb\xbf") and "\u00ef\u00bb\u00bf" not in raw.decode("utf-8"))
    env=dict(os.environ,SATISBANK_DB_NAME=DB_CONFIG["database"])
    regression=subprocess.run([sys.executable,str(OUT/"scripts/regression_suite.py")],cwd=APP,env=env,capture_output=True,text=True)
    (OUT/"validation/regression_results.txt").write_text(regression.stdout+regression.stderr,encoding="utf-8")
    check("original 53 auth profile recommendation regressions",regression.returncode==0)
    output=dict(passed=sum(checks.values()),failed=sum(not value for value in checks.values()),checks=checks,
        isolation="Disposable restored database only. Research/product fixtures remain in memory.")
    (OUT/"validation/functional_results.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print("Functional Comparison assertions",output["passed"],"passed;",output["failed"],"failed")
    if output["failed"]:raise SystemExit(1)
