"""Recommendations behavior, original scoring and security checks on a disposable DB."""
from copy import deepcopy
from decimal import Decimal
import json,sys
from pathlib import Path
from unittest.mock import patch
from bs4 import BeautifulSoup
from mysql.connector import Error
from werkzeug.datastructures import MultiDict
from app import DB_CONFIG,get_db_connection
import module_data as data
from recommendations_data import context,parse_filters,apply_filters,service_support
from recommendations_fixtures import populated,inputs,proof
from recommendation_engine import evaluate
OUT=Path(__file__).resolve().parents[1]

def params(**values):return MultiDict(values)

def validate(app,clients,post):
    assert DB_CONFIG["database"].startswith("satisbank_rp_test_")
    checks={}
    def check(name,value):checks[name]=bool(value)
    def soup(response):return BeautifulSoup(response.data,"html.parser")
    client=clients["existing"];prospective=clients["prospective"];guest=clients["guest"]
    with client.session_transaction() as state:user=state["user_id"]
    with prospective.session_transaction() as state:other=state["user_id"]
    with get_db_connection() as conn:
        before_preferences=data.user_preferences(conn,user)
        before_bookmarks=data.saved_banks(conn,user)
    page=soup(client.get("/recommendations"))
    check("original directory all 43 plus All Banks",len(page.select("#rec-bank option"))==44)
    check("17 canonical services plus All Categories",len(page.select("#rec-service option"))==18)
    check("all five display sort choices",len(page.select("#rec-sort option"))==5)
    check("private existing client and multiple current banks",len(page.select(".rec-current-banks li"))==2)
    check("importance distinct from satisfaction","Personal importance" in page.get_text())
    check("prospective current bank section absent",not soup(prospective.get("/recommendations")).select(".rec-current-banks"))
    check("guest cannot view private preference selections",not soup(guest.get("/recommendations")).select(".rec-preferences-grid"))
    check("guest contextual sign in state",soup(guest.get("/recommendations")).select_one("[data-rec-state]")["data-rec-state"]=="guest")
    check("live verified evidence empty rather than fake recommendations",not page.select("[data-rec-bank]") and "No Recommendations Available Yet" in page.get_text())
    check("unsupported satisfaction options disabled",all(option.has_attr("disabled") for option in page.select("#rec-rating option[value]") if option["value"]))
    check("requested description in unchanged shared header","Discover banks that match your banking needs and preferences." in page.select_one(".top-header").get_text())
    for query in ["bank=invalid","service=invalid","rating=4.8","sort=invalid","page=0","page=-1","page=%C2%B2","page=999999999","q="+"a"*101,"bank=SB-001&bank=SB-002","bank=%27%20OR%201=1","sort=_external"]:
        check("invalid filter rejected "+query[:130],client.get("/recommendations?"+query).status_code==400)
    with populated() as fixture:
        with get_db_connection() as conn:
            view=context(conn,user,params())
            preferences=data.user_preferences(conn,user)
            result=evaluate(inputs(preferences))
            expected={r["bank_id"]:r for r in result["results"]}
            check("complete engine result set counted before pagination",view["qualified_count"]==8 and view["total"]==8 and len(view["cards"])==6 and view["pages"]==2)
            check("original scores coverage ranks and ties preserved",all((c["score"],c["coverage"],c["rank"],c["tied"])==tuple(expected[c["bank_id"]][k] for k in ("score","coverage","rank","tied")) for c in view["cards"]))
            check("engine scores positive and actual coverage threshold",all(c["score"]>0 and c["coverage"]>=70 for c in view["cards"]))
            check("first two results share original rank",view["cards"][0]["rank"]==view["cards"][1]["rank"]==1 and view["cards"][0]["tied"])
            check("scores independently expected 100 and 13 of 15 evidence weight",view["cards"][0]["score"]==100 and abs(view["cards"][0]["coverage"]-Decimal(1300)/15)<Decimal("0.00001"))
            check("supporting ratings actual 4.8 scale and N",view["cards"][0]["overall"]["value"]==Decimal("4.8") and view["cards"][0]["overall"]["count"]==20)
            check("all five research dimensions",len(view["cards"][0]["ratings"])==5)
            check("confirmed and unknown explanation groups distinguished",any(g["key"]=="unknown" and g["criteria"] for g in view["cards"][0]["groups"]))
            check("prospective does not receive current bank label",not any(c["current_bank"] for c in context(conn,other,params())["cards"]))
            for query in [params(q="aSENSO"),params(bank="SB-001"),params(service="SVC_CHECKING"),params(rating="4.5"),params(sort="coverage"),params(sort="satisfaction"),params(sort="az"),params(sort="za"),params(page="2")]:
                filtered=context(conn,user,query)
                check("preserve original normalization "+str(dict(query)),all(c["score"]==expected[c["bank_id"]]["score"] and c["coverage"]==expected[c["bank_id"]]["coverage"] and c["rank"]==expected[c["bank_id"]]["rank"] for c in filtered["cards"]))
            check("canonical partial casefold search",context(conn,user,params(q="aSeNsO"))["total"]==1)
            check("approved alias search",context(conn,user,params(q="ASIA UNITED BANK"))["total"]==1)
            check("temporary category filters verified supporting service",context(conn,user,params(service="SVC_CHECKING"))["total"]==4)
            check("unsupported service produces explained no matching state",context(conn,user,params(service="SVC_AUTO_LOAN"))["state"]=="filtered_empty")
            check("verified overall rating threshold excludes lower and unknown",context(conn,user,params(rating="4.5"))["total"]==2)
            check("combined filters canonical and case insensitive",context(conn,user,params(q="asenso",bank="SB-001",service="SVC_SAVINGS",rating="4.5"))["total"]==1)
            check("pagination filters entire result set",len(context(conn,user,params(page="2"))["cards"])==2)
            check("alphabetical sorting does not relabel original recommendation rank",context(conn,user,params(sort="za"))["cards"][0]["rank"]!=1)
            check("temporary filters never overwrite saved preferences",data.user_preferences(conn,user)["answers"]==before_preferences["answers"])
        rendered=soup(client.get("/recommendations"))
        check("populated six cards server rendered",len(rendered.select("[data-rec-bank]"))==6)
        check("bank profile links canonical",rendered.select_one("[data-rec-bank=SB-001] .rec-card-actions a")["href"].endswith("bank=SB-001"))
        check("comparison fallback canonical candidate","candidate=SB-001" in rendered.select_one("[data-rec-bank=SB-001] [data-rec-compare]")["href"])
        check("no exposed raw evidence identifiers","MEASUREMENT_SERVICE_QUALITY-SB-001" not in rendered.get_text())
        check("no injected script from search",not soup(client.get("/recommendations?q=%3Cscript%3Ealert(1)%3C/script%3E")).select("[data-recommendations] script"))
        for i in range(2):check("bookmark idempotent save "+str(i),post(client,"/recommendations",dict(bank="SB-001",action="save")).status_code==302)
        with get_db_connection() as conn:
            owned=[r for r in data.saved_banks(conn,user) if r["bank_id"]=="SB-001"]
            check("one bookmark row per account and bank",len(owned)==1)
            check("other account cannot see bookmark",not any(r["bank_id"]=="SB-001" for r in data.saved_banks(conn,other)))
        check("filled bookmark state from database",soup(client.get("/recommendations")).select_one("[data-rec-bank=SB-001] .rec-bookmark")["aria-pressed"]=="true")
        check("Saved Banks synchronization",b"ASENSO" in client.get("/save-banks").data)
        check("Bank Profile synchronization",client.get("/bank-profile?bank=SB-001").status_code==200)
        check("cross account supplied user_id ignored",post(prospective,"/recommendations",dict(bank="SB-002",action="save",user_id=str(user))).status_code==302)
        with get_db_connection() as conn:check("cross account mutation remains session owned",any(r["bank_id"]=="SB-002" for r in data.saved_banks(conn,other)) and not any(r["bank_id"]=="SB-002" for r in data.saved_banks(conn,user)))
        check("remove bookmark via existing storage",post(client,"/recommendations",dict(bank="SB-001",action="remove")).status_code==302)
        check("removed state reflected",soup(client.get("/recommendations")).select_one("[data-rec-bank=SB-001] .rec-bookmark")["aria-pressed"]=="false")
        for path in ["/comparison?bank=SB-001&bank=SB-002","/comparison?bank=SB-001&bank=SB-002&bank=SB-003"]:
            check("comparison canonical prepopulation "+path,client.get(path).status_code==200)
        check("comparison duplicate validation preserved",client.get("/comparison?bank=SB-001&bank=SB-001").status_code==400)
        with patch("modules.recommendations_context",side_effect=Error("fictional confidential failure")):
            response=client.get("/recommendations")
            check("recommendation failure specific 503 not zero",response.status_code==503 and b"Unable to Load Recommendations" in response.data and b"fictional confidential" not in response.data)
        with patch("app.mysql.connector.connect",side_effect=Error("fixture unavailable")):
            response=client.get("/recommendations")
            check("account guard DB failure same 503 page",response.status_code==503 and b"Unable to Load Recommendations" in response.data)
    with populated(missing_ratings=True):
        missing=soup(client.get("/recommendations"))
        check("eligible recommendation may lack supporting ratings",len(missing.select("[data-rec-bank]"))==6 and "N/A" in missing.get_text())
        check("minimum filter explicitly unavailable rather than zero score",soup(client.get("/recommendations?rating=4.5")).select_one("[data-rec-state]")["data-rec-state"]=="rating_unavailable")
    with populated(financial=True):
        with get_db_connection() as conn:
            full=context(conn,user,params());filtered=context(conn,user,params(bank="SB-002"))
            bank=filtered["cards"][0];original=next(c for c in full["cards"] if c["bank_id"]=="SB-002")
            check("financial normalization keeps full candidate peers after filter",bank["score"]==original["score"])
            check("relative low financial score is not a confirmed nonmatch",any(c["state"]=="relative_low" for c in bank["criteria"]) and not bank["groups"][2]["criteria"])
            check("financial explanation exact selected scope currency period conditions",len(bank["disclosures"])==1 and bank["disclosures"][0]["currency"]=="PHP" and bank["disclosures"][0]["frequency_raw"]=="Monthly" and bank["disclosures"][0]["fee_amount"]==20)
    with populated(financial=True,incompatible_currency=True):
        with get_db_connection() as conn:
            view=context(conn,user,params(bank="SB-002"))
            check("incompatible financial currencies withheld",not view["cards"][0]["disclosures"] and any(c["kind"]=="financial" and c["state"]=="unknown" for c in view["cards"][0]["criteria"]))
    supported=proof("SERVICE_AVAILABILITY","SB-001",service_id="SVC_SAVINGS",availability="Available")
    check("contradictory service claims excluded",not service_support([supported,dict(supported,availability="Not Available")],[],{"SB-001":{}}))
    check("unverified service claims excluded",not service_support([dict(supported,evidence_status="UNVERIFIED")],[],{"SB-001":{}}))
    source=inputs(before_preferences)
    source["satisfaction"]=[];source["services"]=[]
    with patch("module_data.recommendation_inputs",return_value=source):
        check("insufficient evidence never shown as recommended",soup(client.get("/recommendations")).select_one("[data-rec-state]")["data-rec-state"]=="insufficient_evidence")
    check("CSRF required for bookmarks",client.post("/recommendations",data=dict(bank="SB-001",action="save")).status_code==400)
    check("invalid canonical bookmark rejected",post(client,"/recommendations",dict(bank="invalid",action="save")).status_code==400)
    check("guest cannot bookmark",post(guest,"/recommendations",dict(bank="SB-001",action="save")).status_code==302)
    check("anonymous recommendation access guarded",app.test_client().get("/recommendations").status_code==302)
    for path in ["/survey?return_to=https://example.invalid","/survey?return_to=//example.invalid","/survey?return_to=profile"]:
        check("external and nonallowlisted return rejected "+path,client.get(path).status_code==400)
    # Update the original preference row in this disposable DB via the unchanged questionnaire.
    response=client.get("/survey?edit=1&return_to=recommendations")
    check("existing questionnaire prepopulated",response.status_code==200 and bool(soup(response).select('input[name=services][value=SVC_SAVINGS][checked]')))
    with client.session_transaction() as state:token=state["csrf_token"]
    changed=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001","SB-002"],services=["SVC_SAVINGS"],preferences=["PREF_01"],
        service_quality="5",trust_security="4",digital_banking="3",accessibility=["Mobile banking applications"])
    response=client.post("/survey",data=changed)
    check("safe questionnaire return to Recommendations",response.status_code==302 and response.location.endswith("/recommendations"))
    with get_db_connection() as conn:
        after=data.user_preferences(conn,user)
        check("existing preference row updated with actual new weights",after["importance_weights"]["service_quality"]==5 and after["importance_weights"]["trust_security"]==4)
        rows=data.rows(conn,"SELECT COUNT(*) AS n FROM user_preferences WHERE user_id=%s",(user,))
        check("preference update creates no duplicate record",rows[0]["n"]==1)
    with populated():
        with get_db_connection() as conn:
            actual=context(conn,user,params());direct=evaluate(inputs(data.user_preferences(conn,user)))
            check("updated weights use same engine output",actual["cards"][0]["score"]==direct["results"][0]["score"] and actual["cards"][0]["coverage"]==direct["results"][0]["coverage"])
        import modules,comparison_data
        traces={};original_recommend=modules.recommend
        def recorded(label,*args,**kwargs):
            value=original_recommend(*args,**kwargs);traces[label]=value;return value
        with patch("modules.recommend",side_effect=lambda *a,**k:recorded("dashboard",*a,**k)),patch("comparison_data.recommend",side_effect=lambda *a,**k:recorded("comparison",*a,**k)):
            dash=client.get("/dashboard");profile=client.get("/profile");comparison=client.get("/comparison?bank=SB-001&bank=SB-002")
        check("Dashboard Profile and Comparison share saved update",all(r.status_code==200 for r in [dash,profile,comparison]))
        signature=lambda value:[(r["bank_id"],r["score"],r["coverage"],r["rank"]) for r in value["results"]]
        check("Dashboard and Comparison use identical current scores coverage ranks",signature(traces["dashboard"])==signature(traces["comparison"])==signature(direct))
    # Isolated legacy/manual preferences are tested as adapter values, without live changes.
    fixture=deepcopy(after);fixture["legacy"]["services"]=["Legacy service note","SVC_UNKNOWN"];fixture["display"]["services"]=["Other — Fictional service"]
    with populated(),patch("module_data.user_preferences",return_value=fixture):
        page=soup(client.get("/recommendations"))
        check("manual Other and legacy notes preserved human readable","Fictional service" in page.get_text() and "Legacy service note" in page.get_text() and "SVC_UNKNOWN" not in page.get_text())
    # An incomplete fictional account remains allowed to see its completion state.
    incomplete=app.test_client()
    check("isolated incomplete registration",post(incomplete,"/register",dict(full_name="Incomplete Review Client",address="Fictional academic locality",email="incomplete-recommendations@example.invalid",
        password="Another unique academic passphrase 2026!",confirm_password="Another unique academic passphrase 2026!",terms="on")).status_code==302)
    check("incomplete onboarding explicit completion state",soup(incomplete.get("/recommendations")).select_one("[data-rec-state]")["data-rec-state"]=="incomplete_onboarding")
    for path in ["templates/4-recommendations/recommendations.html","static/css/4-recommendations/recommendations.css","static/js/recommendations.js","static/css/4-recommendations/bootstrap-grid.scoped.css"]:
        raw=(OUT.parents[2]/path).read_bytes();text=raw.decode("utf-8")
        check("UTF8 no markers "+path,not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text)
    html=soup(client.get("/recommendations"));ids=[e["id"] for e in html.select("[id]")]
    check("valid single document metadata in head",len(html.select("html"))==len(html.select("head"))==len(html.select("body"))==1 and bool(html.select("head title")) and not html.select("body link[rel=stylesheet],body meta"))
    check("no duplicate HTML IDs",len(ids)==len(set(ids)))
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
        policy="All account/preference/bookmark modification tests used a unique restored disposable DB; fictional source contracts only in memory.")
    (OUT/"validation/functional_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("Recommendations functional",result["passed"],"passed;",result["failed"],"failed",flush=True)
    if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
