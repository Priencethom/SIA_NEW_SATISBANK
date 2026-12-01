"""Profile behavior, isolation and evidence checks on a disposable restored database."""
from copy import deepcopy
from contextlib import ExitStack
import json,os,subprocess,sys
from unittest.mock import patch
from pathlib import Path
from bs4 import BeautifulSoup
from mysql.connector import Error
from snapshot_bank_profile import OUT,APP
from bank_profile_data import directory,research,context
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
    response=client.get("/bank-profile");initial=soup(response)
    check("initial status",response.status_code==200)
    check("43 directory entries",len(initial.select("[data-directory-entry]"))==43)
    check("no initial metrics charts or automatic selection",bool(initial.select_one("[data-no-bank]")) and not initial.select("[data-bp-rating],svg,[aria-current=true][data-bank-link]"))
    with get_db_connection() as db:entries=directory(db)
    check("43 unique resolved identities",len({r["bank_id"] for r in entries})==43 and all(r["resolved"] for r in entries))
    check("directory alphabetically ordered",[r["official_name"].casefold() for r in entries]==sorted(r["official_name"].casefold() for r in entries))
    check("only supported original-scope classifications",len(initial.select("#bp-classification option"))==6 and b"Digital Bank" not in str(initial.select_one("#bp-classification")).encode())
    check("twelve existing logos and neutral fallbacks",len(initial.select("img.bp-logo"))==12 and len(initial.select(".bp-logo-fallback"))==31)
    for image in initial.select("img.bp-logo"):
        check("logo "+image["src"],client.get(image["src"]).status_code==200)
    filtered=soup(client.get("/bank-profile?q=zzzz-no-match"))
    check("server fallback no matches",not filtered.select("[data-directory-entry]:not([hidden])") and not filtered.select_one("[data-search-empty]").has_attr("hidden"))
    filtered=soup(client.get("/bank-profile?q=bdo-unibank"))
    check("server fallback alias search",len(filtered.select("[data-directory-entry]:not([hidden])"))==1)
    filtered=soup(client.get("/bank-profile?classification=Rural+Bank"))
    check("server classification filter",all(e.get("data-classification")=="Rural Bank" for e in filtered.select("[data-directory-entry]:not([hidden])")))
    selected=client.get("/bank-profile?bank=SB-007");page=soup(selected)
    requirements={int(n) for node in page.select("[data-requirement]") for n in node["data-requirement"].split()}
    check("all sixteen requirements represented",requirements==set(range(1,17)))
    check("selected correct canonical identity",page.select_one("[data-selected-bank]")["data-selected-bank"]=="SB-007")
    check("five unavailable ratings",len(page.select("[data-bp-rating]"))==5 and all(e.get_text(strip=True)=="N/A" for e in page.select(".bp-rating-number")))
    check("no fabricated empty charts",not page.select("svg,meter") and len(page.select("[data-chart-empty]"))==2)
    check("ranking unavailable not alphabetical",b"Ranking: N/A" in selected.data)
    check("no operation/safety certainty invented",b"Verified bank safety information is currently limited." in selected.data and b"9.3" not in selected.data)
    check("branch count and disabled map",b"0 Confirmed Branches" in selected.data and bool(page.select_one("[data-map-unavailable][aria-disabled=true]")))
    check("comparison canonical candidate",page.select_one("[data-bp-compare]")["href"]=="/comparison?candidate=SB-007")
    check("comparison candidate accepted",client.get("/comparison?candidate=SB-007").status_code==200)
    check("no private profile data",b"Fictional locality, Pangasinan" not in selected.data)
    outside=soup(client.get("/bank-profile?bank=SB-044"))
    check("other module deep link outside directory preserved",outside.select_one("[data-selected-bank]")["data-selected-bank"]=="SB-044" and len(outside.select("[data-directory-entry]"))==43 and bool(outside.select_one(".bp-notice")))
    for query in ["bank=bad","bank=SB-007' OR 1=1","bank=SB-007&inventory=unknown","classification=Invented","inventory=not-listed","q="+"x"*101]:
        check("invalid selection "+query[:50],client.get("/bank-profile?"+query).status_code==400)
    unresolved=dict(inventory_key="pending-review",bank_id=None,official_name="Fictional Unresolved Inventory Entry",classification="",aliases=[],resolved=False)
    with patch("bank_profile_data.directory",return_value=entries+[unresolved]):
        unresolved_page=soup(client.get("/bank-profile?inventory=pending-review"))
        check("unresolved mapping remains unassociated",bool(unresolved_page.select_one("[data-unresolved-bank]")) and not unresolved_page.select("[data-bp-rating],[data-bookmark-form],[data-bp-compare]"))

    with client.session_transaction() as state:user=state["user_id"];token=state["csrf_token"]
    def post(values,csrf=True):
        return client.post("/bank-profile?bank=SB-007",data={**({"csrf_token":token} if csrf else {}),**values})
    def saved_count(user_id):
        with get_db_connection() as db:
            return data.rows(db,"SELECT COUNT(*) AS count FROM sb_saved_banks WHERE user_id=%s AND bank_id=%s",(user_id,"SB-007"))[0]["count"]
    check("missing csrf blocked",post(dict(bank="SB-007",action="save"),False).status_code==400)
    check("mismatched selected bank blocked",post(dict(bank="SB-002",action="save")).status_code==400)
    check("invalid action blocked",post(dict(bank="SB-007",action="delete-account")).status_code==400)
    check("save bookmark redirects same profile",post(dict(bank="SB-007",action="save")).location.startswith("/bank-profile?bank=SB-007"))
    check("saved status persists in MariaDB",saved_count(user)==1 and soup(client.get("/bank-profile?bank=SB-007")).select_one("[data-bookmark-button]")["aria-pressed"]=="true")
    post(dict(bank="SB-007",action="save"))
    check("duplicate bookmarks prevented",saved_count(user)==1)
    check("Saved Banks synchronized",bool(soup(client.get("/save-banks")).select('a[href="/bank-profile?bank=SB-007"]')))
    with get_db_connection() as db:
        others=data.rows(db,"SELECT id FROM users WHERE id<>%s ORDER BY id LIMIT 1",(user,))
    other=others[0]["id"];before_other=saved_count(other)
    post(dict(bank="SB-007",action="save",user_id=other))
    check("submitted other account ID never changes ownership",saved_count(other)==before_other and saved_count(user)==1)
    post(dict(bank="SB-007",action="remove"))
    check("remove bookmark synchronized",saved_count(user)==0 and soup(client.get("/bank-profile?bank=SB-007")).select_one("[data-bookmark-button]")["aria-pressed"]=="false")
    with patch("modules.data.change_saved_bank",side_effect=Error("Fictional DB failure")):
        check("bookmark error returns 503 no success",post(dict(bank="SB-007",action="save")).status_code==503 and saved_count(user)==0)
    with patch("modules.bank_profile_context",side_effect=RuntimeError("Fictional read failure")):
        check("database exception safe error",client.get("/bank-profile?bank=SB-007").status_code==503)
    with patch("mysql.connector.connect",return_value=None):
        check("database connection failure safe 503",client.get("/bank-profile").status_code==503)

    source=fixture();r=research(source["satisfaction"],source["banks"],"SB-012")
    check("full ranking beyond Dashboard ten-row preview",r["rank"]==12 and r["rated_count"]==12)
    check("populated five ratings and radar",all(c["value"] is not None for c in r["cards"]) and bool(r["radar"]))
    check("Dashboard tie methodology reused",research(source["satisfaction"],source["banks"],"SB-002")["rank"]==1)
    for field,value in [("evidence_status","UNVERIFIED"),("valid_until","2000-01-01"),("data_label","DEMO ONLY"),("value",None),("sample_count",0)]:
        measurements=deepcopy(source["satisfaction"])
        for row in measurements:row[field]=value
        invalid=research(measurements,source["banks"],"SB-007")
        check("withhold invalid research "+field,all(c["value"] is None for c in invalid["cards"]) and invalid["rank"] is None and invalid["radar"] is None)
    partial=[r for r in source["satisfaction"] if r["dimension"]!="loyalty"]
    check("partial dimensions not fabricated",research(partial,source["banks"],"SB-007")["radar"] is None)
    incompatible=deepcopy(source["satisfaction"]);incompatible[0]["instrument"]="Incompatible instrument"
    check("incomparable overall cohorts withheld",research(incompatible,source["banks"],"SB-007")["rank"] is None)
    with ExitStack() as stack:
        for target,value in [
            ("module_data.recommendation_rows",source["banks"]),("module_data.satisfaction",source["satisfaction"]),
            ("module_data.bank_profile",source["profile"]),("module_data.eligible_services",source["profile_services"]),
            ("module_data.products",source["profile_products"]),("module_data.interest_rates",source["profile_rates"]),
            ("module_data.fees",source["profile_fees"]),("module_data.confirmed_locations",source["profile_branches"])]:
            stack.enter_context(patch(target,return_value=value))
        populated=client.get("/bank-profile?bank=SB-007");pop=soup(populated)
        check("populated response",populated.status_code==200)
        check("populated chart and only four radar dimensions",bool(pop.select_one(".bp-radar svg")) and len(pop.select(".bp-bar-row"))==5 and len(pop.select(".bp-radar-labels text"))==4)
        check("verified product rate fee fields",b"Fictional Savings Product" in populated.data and b"ANNUAL" in populated.data and b"Fictional disclosure conditions" in populated.data)
        check("unknown fee not replaced by zero",b"Fee Unknown" in populated.data)
        check("aggregate feedback with context",b"Fictional aggregate feedback" in populated.data and b"Fictional review cohort" in populated.data)
        check("confirmed map uses existing module",pop.select_one("[data-bp-map]")["href"]=="/nearby-banks?bank=SB-007")
        check("source links sanitized",all(not a.get("href","").startswith("javascript:") for a in pop.select("a")))
        from populated_browser import capture_populated
        populated_results=capture_populated(app,client)
        check("populated browser checks",populated_results["failed"]==0)
    with patch("module_data.recommendation_rows",return_value=source["banks"]),patch("module_data.satisfaction",return_value=partial):
        partial_page=soup(client.get("/bank-profile?bank=SB-007"))
        check("partial chart shows missing dimension",not partial_page.select(".bp-radar svg") and len(partial_page.select(".bp-bar-row"))==5)
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as state:guest_token=state["csrf_token"]
    guest.post("/guest",data={"csrf_token":guest_token})
    check("guest browse supported",guest.get("/bank-profile?bank=SB-007").status_code==200)
    guest.get("/login")
    with guest.session_transaction() as state:guest_token=state["csrf_token"]
    check("guest cannot mutate bookmark",guest.post("/bank-profile?bank=SB-007",data=dict(csrf_token=guest_token,bank="SB-007",action="save")).location.endswith("/login"))
    check("anonymous redirected",app.test_client().get("/bank-profile").status_code==302)
    for path in ["/dashboard","/recommendations","/comparison?bank=SB-001&bank=SB-002","/analytics","/nearby-banks?bank=SB-007","/profile","/save-banks","/survey","/how-it-works"]:
        response=client.get(path)
        check("existing module "+path,response.status_code==200 and b"js/bank_profile.js" not in response.data)
    for path in ["templates/5-bankInfo/bankProfile.html","templates/5-bankInfo/_profile_panel.html","static/css/5-bankInfo/bankProfile.css","static/css/5-bankInfo/bootstrap-grid.scoped.css","static/js/bank_profile.js"]:
        raw=(APP/path).read_bytes()
        check("UTF-8 no BOM "+path,not raw.startswith(b"\xef\xbb\xbf") and "\u00ef\u00bb\u00bf" not in raw.decode("utf-8"))
    ids=[node["id"] for node in page.select("[id]")]
    check("no duplicate selected-page IDs",len(ids)==len(set(ids)))
    env=dict(os.environ,SATISBANK_DB_NAME=DB_CONFIG["database"])
    regression=subprocess.run([sys.executable,str(OUT/"scripts/regression_suite.py")],cwd=APP,env=env,capture_output=True,text=True)
    (OUT/"validation/regression_results.txt").write_text(regression.stdout+regression.stderr,encoding="utf-8")
    check("53 original auth profile recommendation regressions",regression.returncode==0)
    output=dict(passed=sum(checks.values()),failed=sum(not value for value in checks.values()),checks=checks,
        policy="All mutation tests use a disposable restored DB; populated banking/research fixtures are in-memory only.")
    (OUT/"validation/functional_results.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print("Functional assertions",output["passed"],"passed;",output["failed"],"failed")
    if output["failed"]:raise SystemExit(1)
