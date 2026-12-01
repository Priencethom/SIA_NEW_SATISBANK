"""Recommendations presentation and display filters; Phase 7 scoring stays unchanged."""
from collections import defaultdict
from datetime import date
from math import ceil
import re
from flask import abort,render_template,request
import module_data as data
from bank_profile_data import directory,research
from comparison_data import category_groups
from dashboard_data import logo_catalog
from recommendation_engine import recommend,number,financial_matches
from module_data import display_evidence_valid as evidence_valid
from recommendation_config import DEFAULT

DESCRIPTION="Discover banks that match your banking needs and preferences."
SORTS=(("match","Highest Preference Match"),("coverage","Highest Evidence Coverage"),
       ("satisfaction","Highest Customer Satisfaction"),("az","Bank Name A–Z"),("za","Bank Name Z–A"))
RATINGS=("4.5","4.0","3.5","3.0")
PAGE_SIZE=6
MATCH_HELP="Indicates how closely this bank matches your assessable banking preferences based on available eligible evidence."
COVERAGE_HELP="Indicates how much of your applicable weighted banking preferences can be assessed using eligible supporting evidence."

def parse_filters(args,identities,categories):
    keys=("q","bank","service","rating","sort","page")
    if any(len(args.getlist(k))>1 for k in keys):abort(400,"Choose one value for each recommendation filter.")
    values={k:args.get(k,"") for k in keys};values["q"]=values["q"].strip()
    values["sort"]=values["sort"] or "match";values["page"]=values["page"] or "1"
    if len(values["q"])>100 or any(ord(c)<32 or ord(c)==127 for c in values["q"]):
        abort(400,"Use a bank search of up to 100 characters.")
    if values["bank"] and values["bank"] not in identities:abort(400,"Choose a listed bank identity.")
    if values["service"] and values["service"] not in {r["service_id"] for r in categories}:abort(400,"Choose a listed service category.")
    if values["rating"] not in ("",*RATINGS):abort(400,"Choose a listed satisfaction threshold.")
    if values["sort"] not in dict(SORTS):abort(400,"Choose a listed recommendation order.")
    if not values["page"].isascii() or not values["page"].isdigit() or len(values["page"])>6 or int(values["page"])<1:
        abort(400,"Choose a valid result page.")
    values["page"]=int(values["page"])
    return values

def service_support(services,products,identities,today=None):
    today=today or date.today();groups=defaultdict(lambda:dict(claims=set(),products=False))
    for row in services:
        if row.get("bank_id") in identities and evidence_valid(row,"SERVICE_AVAILABILITY",today):
            groups[(row["bank_id"],row["service_id"])]["claims"].add(row.get("availability"))
    for row in products:
        if row.get("bank_id") in identities and evidence_valid(row,"PRODUCT_TERMS",today):
            groups[(row["bank_id"],row["service_id"])]["products"]=True
    return {key for key,value in groups.items() if
        ("Available" in value["claims"] or value["products"]) and "Not Available" not in value["claims"]}

def apply_filters(cards,filters,supported,aliases,rating_supported):
    """Operate only on the complete, already-qualified engine results."""
    chosen=list(cards);term=filters["q"].casefold()
    if term:chosen=[c for c in chosen if term in (c["name"]+" "+" ".join(aliases.get(c["bank_id"],[]))).casefold()]
    if filters["bank"]:chosen=[c for c in chosen if c["bank_id"]==filters["bank"]]
    if filters["service"]:chosen=[c for c in chosen if (c["bank_id"],filters["service"]) in supported]
    if filters["rating"]:
        threshold=number(filters["rating"])
        chosen=[c for c in chosen if rating_supported and c["overall"]["value"] is not None
                and number(c["overall"]["low"])==1 and number(c["overall"]["high"])==5 and c["overall"]["value"]>=threshold]
    order=filters["sort"]
    if order=="coverage":chosen.sort(key=lambda c:(-c["coverage"],c["rank"],c["bank_id"]))
    elif order=="satisfaction":
        known=[c for c in chosen if c["overall"]["value"] is not None];unknown=[c for c in chosen if c["overall"]["value"] is None]
        # Pool ratings only when the shared research helper allows a common scale/cohort.
        known.sort(key=lambda c:(-c["overall"]["value"],c["rank"],c["bank_id"]))
        chosen=known+unknown
    elif order in ("az","za"):chosen.sort(key=lambda c:(c["name"].casefold(),c["bank_id"]),reverse=order=="za")
    return chosen

def empty_message(state):
    return {
        "guest":("Sign In for Personalized Recommendations","Sign in to view recommendations based on your private banking preferences."),
        "incomplete_onboarding":("Complete Your Banking Preferences","Complete the onboarding questionnaire to receive personalized bank recommendations."),
        "missing_preferences":("Complete Your Banking Preferences","Complete the onboarding questionnaire to receive personalized bank recommendations."),
        "no_eligible_banks":("No Recommendations Available Yet","Personalized bank recommendations will appear once sufficient verified banking information is available."),
        "insufficient_evidence":("Insufficient Supporting Information","Available verified information is not sufficient to assess banks against your banking preferences."),
        "unsupported_preferences":("Insufficient Supporting Information","Available verified information does not support the saved preference criteria."),
        "no_matching_candidates":("No Matching Recommendations","Available eligible information does not establish a qualifying preference match."),
        "filtered_empty":("No Matching Recommendations","Try adjusting your search or filters to explore other eligible recommendations."),
        "rating_unavailable":("Verified Satisfaction Ratings Unavailable","The selected minimum rating cannot be evaluated because comparable verified five-point overall ratings are unavailable."),
        "database_unavailable":("Unable to Load Recommendations","We could not retrieve your recommendations. Please try again.")
    }.get(state,("Unable to Load Recommendations","We could not retrieve your recommendations. Please try again."))

def failure_context():
    state="database_unavailable"
    return dict(state=state,heading=empty_message(state)[0],message=empty_message(state)[1],preferences=None,
        filters=dict(q="",bank="",service="",rating="",sort="match",page=1),sorts=SORTS,rating_options=RATINGS,
        entries=[],linked=None,categories=[],category_groups=[],cards=[],total=None,eligible_banks=None,
        qualified_count=None,rating_supported=False,notices=[],configuration=DEFAULT.version,threshold=DEFAULT.minimum_coverage,
        current_banks=[],pages=0,page=1,ready=False,match_help=MATCH_HELP,coverage_help=COVERAGE_HELP,notes=[],query={})

def failure_response(username="Guest"):
    return render_template("4-recommendations/recommendations.html",username=username,page_title="Recommendations",
        page_description=DESCRIPTION,recommendations=failure_context()),503

def context(conn,user,args):
    entries=directory(conn)
    identities={r["bank_id"]:r for r in data.rows(conn,"SELECT bank_id,official_name FROM sb_bank_identities ORDER BY official_name")}
    categories=data.rows(conn,"SELECT service_id,service_code,service_name FROM sb_service_categories ORDER BY service_name")
    filters=parse_filters(args,identities,categories)
    preferences=data.user_preferences(conn,user) if user else None
    result=recommend(conn,user,preferences)
    if result["state"]=="database_unavailable":return failure_context()
    released=data.recommendation_rows(conn,"sb_public_banks")
    measurements=data.satisfaction(conn)
    services=data.recommendation_rows(conn,"sb_public_services")
    products=data.recommendation_rows(conn,"sb_public_products")
    rates=[];fees=[]
    if any(c["kind"]=="financial" and c["value"] is not None for row in result["results"] for c in row["criteria"]):
        rates=data.recommendation_rows(conn,"sb_public_rates");fees=data.recommendation_rows(conn,"sb_public_fees")
    product_names={p["product_id"]:p.get("product_name") for p in products}
    supported=service_support(services,products,identities)
    saved={r["bank_id"] for r in data.saved_banks(conn,user)} if user else set()
    logos=logo_catalog();aliases={r["bank_id"]:r["aliases"] for r in entries if r["resolved"]}
    approved={r["bank_id"]:r for r in released if evidence_valid(r,"CURRENT_BANK_OPERATION",date.today())}
    financial=financial_matches(dict(products=products,rates=rates,fees=fees),approved,result["criteria"],date.today())
    current_ids=set(preferences["answers"].get("current_banks",[])) if preferences and preferences["answers"].get("client_type")=="existing" else set()
    cards=[]
    # Rank, score, coverage and explanation payloads are copied without recalculation.
    for row in result["results"]:
        if row["bank_id"] not in approved:continue
        ratings=research(measurements,released,row["bank_id"])["cards"]
        groups=[dict(key=key,label=label,icon=icon,criteria=[c for c in row["criteria"] if c["state"] in states])
            for key,label,icon,states in [
                ("matched","Matched Preferences","ri-checkbox-circle-line",("matched",)),
                ("partial","Partially Matched Preferences","ri-indeterminate-circle-line",("partially_matched",)),
                ("unmatched","Confirmed Unmatched Preferences","ri-close-circle-line",("confirmed_not_matched",)),
                ("relative","Relative Financial Comparisons","ri-scales-line",("relative_low",)),
                ("unknown","Unavailable or Unassessable Information","ri-information-line",("unknown","unsupported"))]]
        disclosures=[]
        for criterion in row["criteria"]:
            assessed=financial.get(criterion["key"],{}).get(row["bank_id"])
            if assessed and assessed["value"]==criterion["value"]:
                disclosures.extend(dict(d,product_name=product_names.get(d.get("product_id")) or "Released product") for d in assessed["records"])
        cards.append(dict(row,name=identities[row["bank_id"]]["official_name"],ratings=ratings,overall=ratings[0],disclosures=disclosures,
            groups=groups,logo=logos.get(row["bank_id"]),saved=row["bank_id"] in saved,
            current_bank=row["bank_id"] in current_ids,classification=approved[row["bank_id"]].get("bank_classification"),
            applicable_count=len(row["criteria"])))
    rating_supported=any(c["overall"]["value"] is not None and number(c["overall"]["low"])==1 and number(c["overall"]["high"])==5 for c in cards)
    selected=apply_filters(cards,filters,supported,aliases,rating_supported)
    state=result["state"]
    if state=="available" and not selected:state="rating_unavailable" if filters["rating"] and not rating_supported else "filtered_empty"
    pages=ceil(len(selected)/PAGE_SIZE);page=min(filters["page"],max(1,pages));start=(page-1)*PAGE_SIZE
    notices=[]
    if not rating_supported:notices.append("Verified five-point overall satisfaction ratings are unavailable for these eligible results; minimum-rating options are disabled.")
    if filters["service"]:notices.append("The service filter requires verified availability or a released product, excludes conflicting claims, and preserves original match scores. Unverified service availability is not assumed.")
    if filters["sort"]=="satisfaction":notices.append("Only comparable verified satisfaction ratings determine this display order; unrated banks follow rated banks without an assigned zero.")
    known={r["bank_id"] for r in entries if r["resolved"]}
    current=[dict(name=identities[b]["official_name"],logo=logos.get(b)) for b in sorted(current_ids) if b in identities]
    labels={**{b:r["official_name"] for b,r in identities.items()},**{c["service_id"]:c["service_name"] for c in categories}}
    def readable(value):
        return re.sub(r"\b(?:SB-[A-Za-z0-9-]+|SVC_[A-Z0-9_]+|PREF_\d+)\b",lambda m:labels.get(m[0],"Unresolved saved choice"),str(value))
    for card in cards:
        card["display_criteria"]=[dict(c,label=readable(c["label"]),reason=readable(c["reason"])) for c in card["criteria"]]
        for group in card["groups"]:
            group["criteria"]=[dict(c,label=readable(c["label"]),reason=readable(c["reason"])) for c in group["criteria"]]
    view_preferences=None
    if preferences:
        view_preferences=dict(preferences,display={k:readable(v) if isinstance(v,str) else [readable(x) for x in v] for k,v in preferences["display"].items()},
            legacy={k:[readable(v) for v in values] for k,values in preferences["legacy"].items()})
    return dict(failure_context(),state=state,heading=empty_message(state)[0],message=empty_message(state)[1],
        entries=entries,linked=identities.get(filters["bank"]) if filters["bank"] and filters["bank"] not in known else None,
        categories=categories,category_groups=category_groups(categories),filters=filters,preferences=view_preferences,
        cards=selected[start:start+PAGE_SIZE],total=len(selected),qualified_count=len(cards),eligible_banks=result["eligible_banks"],
        rating_supported=rating_supported,notices=notices,current_banks=current,pages=pages,page=page,ready=True,
        configuration=result["configuration"],threshold=result["threshold"],notes=[readable(n) for n in result["notes"]],
        query={k:v for k,v in filters.items() if v and (k!="page" or v!=1)})
