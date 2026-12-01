"""Independent expected statistics, eligibility, filter and route validation."""
import copy,json,math
from pathlib import Path
from unittest.mock import patch
from mysql.connector import Error
from analytics_statistics import descriptive,histogram,survey_summary,review_summary,service_summary,eligible,unique,DIMENSIONS
from analytics_data import observations,bsp_context,context
from analytics_fixtures import survey_rows,review_rows,bsp_rows,evidence,populated
OUT=Path(__file__).resolve().parents[1]

def validate(app,client):
    from app import get_db_connection,DB_CONFIG
    if not DB_CONFIG["database"].startswith("satisbank_rp_test_"):raise RuntimeError("Disposable database required")
    stats={};routes={};actual={}
    def check(name,result):stats[name]=bool(result)
    identities={"SB-001":{"official_name":"Fictional A"},"SB-002":{"official_name":"Fictional B"}}
    sample=descriptive([1,2,3,4,5])
    actual["independent_fixture"]=sample
    check("N five",sample["n"]==5);check("mean three",sample["mean"]==3)
    check("median three",sample["median"]==3);check("sample SD square root of 2.5",math.isclose(sample["sd"],math.sqrt(2.5),rel_tol=1e-12))
    check("minimum one and maximum five",sample["minimum"]==1 and sample["maximum"]==5)
    check("even median uses two central observations",descriptive([1,2,4,5])["median"]==3)
    check("one observation SD unavailable",descriptive([4])["sd"] is None)
    check("empty measurements unavailable",all(descriptive([])[k] is None for k in ("mean","median","sd","minimum","maximum")))
    check("invalid finite boolean and missing numbers excluded",descriptive([None,"N/A",True,float("nan"),"Infinity",3])["n"]==1)
    bins=histogram([1,2,3,4,5],1,5)
    check("integer rating frequencies exact",[b["count"] for b in bins]==[1]*5)
    check("integer histogram percentages total 100",sum(b["percent"] for b in bins)==100)
    bins=histogram([1,1.8,2.6,3.4,4.2,5],1,5)
    check("decimal histogram boundaries exact without rounding",[b["count"] for b in bins]==[1,1,1,1,2])
    check("decimal histogram preserves all observations",sum(b["count"] for b in bins)==6)
    survey=survey_summary(survey_rows(),True,identities)
    actual["survey"]={k:survey[k] for k in ("count","statistics","respondents","distribution")}
    check("all eligible respondent count nine",survey["count"]==9)
    check("existing prospective unknown counts seven one one",[r["count"] for r in survey["respondents"]]==[7,1,1])
    check("unknown classification included in denominator",math.isclose(survey["respondents"][0]["percent"],700/9))
    check("prospective and unknown excluded from actual ratings",survey["statistics"][0]["n"]==5)
    check("missing and out of range actual values excluded",survey["statistics"][0]["mean"]==3)
    check("overall explicit instead of four dimension average",survey["cards"][0]["value"]==3 and sum(c["value"] for c in survey["cards"][1:])/4==3.5)
    check("five satisfaction dimensions remain present",len(survey["cards"])==5)
    check("bank summary all represented eligible banks",len(survey["by_bank"]["overall_satisfaction"])==2)
    check("bank samples calculated independently",[b["n"] for b in survey["by_bank"]["overall_satisfaction"]]==[3,2])
    check("prospective only has no actual satisfaction",survey_summary([r for r in survey_rows() if r["respondent_type"]=="Prospective"],True,identities)["cards"][0]["value"] is None)
    mixed=survey_rows();mixed[0]["instrument"]="Incomparable instrument"
    check("mixed instrument suppresses pooled statistics",survey_summary(mixed,True,identities)["cards"][0]["value"] is None)
    mixed=survey_rows();mixed[0]["scale_max"]=10
    check("mixed scales suppress pooled statistics",survey_summary(mixed,True,identities)["cards"][0]["value"] is None)
    malformed=survey_rows();malformed[0]["ratings"]=None
    check("missing rating object handled",survey_summary(malformed,True,identities)["cards"][0]["n"]==4)
    check("unknown source count N A not zero",survey_summary([],False,identities)["count"] is None)
    check("confirmed empty source count zero",survey_summary([],True,identities)["count"]==0)
    check("missing source statistics N A",survey_summary([],False,identities)["statistics"][0]["n"] is None)
    row=survey_rows()[0]
    check("future genuine contract eligible only explicit approved research",bool(eligible(row,"SURVEY_OBSERVATION")))
    for field,value in [("research_release","PENDING"),("consent_status","UNKNOWN"),("evidence_status","UNVERIFIED"),
            ("valid_until","2000-01-01"),("data_class","SYNTHETIC"),("source_url","javascript:alert(1)"),
            ("record_type","ONBOARDING"),("data_label","DEMO ONLY"),("evidence_scope","HISTORICAL_LISTING")]:
        invalid=dict(row,**{field:value})
        check("eligibility rejects "+field,not eligible(invalid,"SURVEY_OBSERVATION"))
    check("genuine record never included by demo contract",not eligible(row,"SURVEY_OBSERVATION",True))
    check("explicit labelled demo allowed only demo mode",eligible(dict(data_label="DEMO ONLY"),"SURVEY_OBSERVATION",True))
    check("exact duplicates counted once",len(unique([row,copy.deepcopy(row)],"respondent_id")[0])==1)
    conflict=copy.deepcopy(row);conflict["ratings"]["overall_satisfaction"]=5
    check("conflicting duplicate excluded entirely",unique([row,conflict],"respondent_id")==([],1))
    check("missing source identity excluded",unique([dict(row,source_id=None)],"respondent_id")==([],0))
    notices=[];source=dict(records=survey_rows(),available=True,supports_service=True,supports_year=True)
    filtered,available=observations(source,"SURVEY_OBSERVATION",False,"SB-001","SVC_SAVINGS","Existing","2025",identities,notices)
    check("bank service respondent year combination",available and len(filtered)==3)
    filtered,_=observations(source,"SURVEY_OBSERVATION",False,None,None,None,"2024",identities,[])
    check("supported year filters observations",not filtered)
    unsupported=dict(source,supports_service=False)
    notices=[];filtered,available=observations(unsupported,"SURVEY_OBSERVATION",False,None,"SVC_SAVINGS",None,None,identities,notices)
    check("unsupported survey service withheld and explained",not filtered and not available and bool(notices))
    reviews=review_summary(review_rows(),True,identities)
    actual["reviews"]=reviews
    check("eligible reviews count includes missing rating",reviews["count"]==8)
    check("classified denominator six",reviews["classified"]==6)
    check("sentiment three two one counts",[r["count"] for r in reviews["sentiment"]]==[3,2,1])
    check("sentiment independent from star rating",reviews["sentiment"][0]["count"]==3 and review_rows()[0]["rating"]==1)
    check("sentiment percent denominator classified only",math.isclose(reviews["sentiment"][0]["percent"],50) and math.isclose(reviews["sentiment"][1]["percent"],100/3))
    check("unclassified not neutral",reviews["unclassified"]==2)
    check("app rating mean and invalid exclusion",reviews["apps"][0]["rating"]==2.5 and reviews["apps"][1]["rating"]==5 and reviews["apps"][1]["valid_n"]==2)
    check("actual review collection period",reviews["apps"][0]["period_start"]=="2025-06-01" and reviews["apps"][0]["period_end"]=="2025-06-04")
    unapproved=[dict(r,method=None) for r in review_rows()]
    check("undocumented sentiment remains unclassified",review_summary(unapproved,True,identities)["classified"]==0)
    notices=[];source=dict(records=review_rows(),available=True,supports_service=False,supports_year=True)
    filtered,available=observations(source,"APP_REVIEW",False,None,"SVC_SAVINGS","Prospective",None,identities,notices)
    check("review respondent and unsupported service retain actual scope",len(filtered)==8 and len(notices)==2)
    services=service_summary(survey_rows(),[dict(service_id="SVC_SAVINGS",service_name="Savings Accounts"),dict(service_id="SVC_CHECKING",service_name="Checking Accounts")])
    actual["services"]=services
    check("service usage and preference counts independent",services[0]["used"]==5 and services[1]["used"]==2 and services[1]["preferred"]==1)
    check("multi response denominator all eligible respondents",math.isclose(services[0]["usage_percent"],500/9))
    check("service experience only valid observations",services[0]["n"]==5 and services[0]["rating"]==3)
    mixed=survey_rows();mixed[0]["period"]="Other period"
    check("incomparable service periods withheld",service_summary(mixed,[dict(service_id="SVC_SAVINGS",service_name="Savings")])[0]["rating"] is None)
    bsp=bsp_context(bsp_rows())
    check("BSP values units geographic scope preserved",bsp["records"][0]["value_numeric"]==10 and bsp["records"][0]["geography"]=="National test scope")
    check("BSP two plus years create line",len(bsp["series"])==1)
    check("single BSP observation never creates trend",not bsp_context(bsp_rows()[:1])["series"])
    check("BSP incompatible units never merged",not bsp_context([bsp_rows()[0],dict(bsp_rows()[1],unit="Other")])["series"])
    check("conflicting same year BSP values suppress trend",not bsp_context(bsp_rows()+[dict(bsp_rows()[0],value_numeric=99)])["series"])
    check("BSP official host required",not bsp_context([dict(bsp_rows()[0],source_url="https://bsp.gov.ph.example.invalid")])["records"])
    irregular=[dict(r,observation_year=y) for r,y in zip(bsp_rows(),[2020,2021,2025])]
    check("BSP year spacing chronological not index spaced",bsp_context(irregular)["series"][0]["points"].split()[1].startswith("166.00,"))
    with get_db_connection() as conn,populated():
        v=context(conn)
        check("populated controller distinct research banks two",v["banks_covered"]==2)
        check("populated controller deterministic strengths",any(i["title"]=="Highest Observed Satisfaction Dimension" and i["text"]=="Trust" for i in v["insights"]))
        check("populated controller no raw private observations rendered","records" not in v["survey"])
        v=context(conn,source="reviews",respondent="Prospective")
        check("source selection excludes survey",v["survey"]["count"] is None and v["reviews"]["count"]==8)
        v=context(conn,source="bsp",bank="SB-001",service="SVC_SAVINGS",respondent="Existing")
        check("BSP unsupported filters retain official scope",len(v["bsp"]["records"])==3 and any("national/sector scope" in n for n in v["notices"]))
        check("unselected sources do not add irrelevant filter warnings",len(v["notices"])==1)
        v=context(conn,bank="SB-001",service="SVC_SAVINGS",respondent="Existing",source="survey",year="2025")
        check("supported combination updates actual controller N and mean",v["survey"]["count"]==3 and v["survey"]["cards"][0]["value"]==3)
    def route(name,result):routes[name]=bool(result)
    for path in ["/analytics","/analytics?classification=synthetic","/analytics?classification=secondary","/analytics?source=reviews","/analytics?bank=SB-001&service=SVC_SAVINGS&respondent=Prospective&source=all"]:
        response=client.get(path)
        route("200 "+path,response.status_code==200)
    html=client.get("/analytics").get_data(as_text=True)
    route("header description exact","Explore customer satisfaction, banking performance and research insights." in html)
    route("verified default no synthetic output","data-demo-banner" not in html)
    route("verified default no private preferences","Fictional locality" not in html and "analytics-review@example.invalid" not in html)
    for query in ["bank=not-valid","service=not-valid","respondent=invalid","source=invalid","classification=invalid","year=1899","year=abc","year=2101","year=%C2%B2%C2%B2%C2%B2%C2%B2","year="+"9"*5000,"classification=secondary&source=reviews","bank=%27%20OR%201=1","source=%3Cscript%3Ealert(1)%3C/script%3E"]:
        route("400 validation "+query,client.get("/analytics?"+query).status_code==400)
    route("legacy private mode redirects profile",client.get("/analytics?classification=preferences").status_code==302 and client.get("/analytics?classification=preferences").location.endswith("/profile"))
    with populated():
        html=client.get("/analytics").get_data(as_text=True)
        route("all populated sections server rendered",all(name in html for name in ["Descriptive Statistics","Satisfaction Distribution","Sentiment Analysis","Fictional App A","National test scope"]))
        with patch("analytics_sources.survey",side_effect=Error("fictional confidential database failure")):
            response=client.get("/analytics")
            route("database failure generic 503",response.status_code==503 and "confidential" not in response.get_data(as_text=True))
    for path in ["/dashboard","/recommendations","/bank-profile?bank=SB-001","/comparison","/profile","/survey","/how-it-works"]:
        response=client.get(path);route("unrelated route preserved "+path,response.status_code==200)
    guest=app.test_client()
    with guest.session_transaction() as state:state["guest"]=True
    route("guest analytics supported",guest.get("/analytics").status_code==200)
    route("guest private mode redirects login",guest.get("/analytics?classification=preferences").location.endswith("/login"))
    anonymous=app.test_client()
    route("anonymous research requires existing access guard",anonymous.get("/analytics").status_code==302)
    for kind,checks in [("statistical",stats),("functional",routes)]:
        result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks)
        if kind=="statistical":result["actual_fixture_results"]=actual;result["independent_expected"]="Mean 3; median 3; sample SD sqrt(10/(5-1)) = sqrt(2.5); valid N 5; sentiment [3,2,1] / 6; unclassified 2."
        (OUT/f"validation/{kind}_results.json").write_text(json.dumps(result,indent=2,default=str),encoding="utf-8")
        print(kind,sum(checks.values()),"passed;",sum(not x for x in checks.values()),"failed",flush=True)
    failures=[name for group in (stats,routes) for name,result in group.items() if not result]
    if failures:raise AssertionError(failures)
