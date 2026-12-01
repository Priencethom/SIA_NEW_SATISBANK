"""Source-separated Analytics preparation; all statistics stay outside templates."""
from collections import defaultdict,Counter
from datetime import date
from urllib.parse import urlsplit
import math
import module_data as data
import analytics_sources as sources
from analytics_statistics import DIMENSIONS,eligible,unique,survey_summary,review_summary,service_summary,links
from recommendation_engine import day,number
from bank_profile_data import directory
from comparison_data import category_groups
from dashboard_data import summarize

SOURCES=(("all","All Eligible Sources"),("survey","Customer Survey"),("bsp","BSP and Official Secondary Reports"),("reviews","Customer Reviews"))

def observations(source,kind,demo,bank,service,respondent,year,identities,notices):
    if source.get("excluded"):return [],False
    records=[r for r in source["records"] if eligible(r,kind,demo) and r.get("bank_id") in identities]
    key="respondent_id" if kind=="SURVEY_OBSERVATION" else "review_id"
    records,conflicts=unique(records,key)
    if conflicts:notices.append(f"{conflicts} conflicting duplicate {kind.lower().replace('_',' ')} identities were excluded.")
    if bank:records=[r for r in records if r["bank_id"]==bank]
    if kind=="SURVEY_OBSERVATION":
        if service and not source.get("supports_service"):
            notices.append(source.get("reason") or "Survey research has no supported service-level relationship for this filter.")
            return [],False
        if year and not source.get("supports_year"):
            notices.append("Survey collection dates are unsupported; the year filter cannot be applied to this source.")
            return [],False
        if service:records=[r for r in records if service in links(r,"used_services")|links(r,"preferred_services")|links(r,"service_ratings")]
        if respondent:records=[r for r in records if r.get("respondent_type")==respondent]
        if year:records=[r for r in records if day(r.get("observed_on")) and day(r["observed_on"]).year==int(year)]
    else:
        if respondent:notices.append("Respondent Type does not apply to app reviews; review results retain their bank/application scope.")
        if service:
            if source.get("supports_service"):records=[r for r in records if service in links(r,"service_ids")]
            else:notices.append("Banking Service does not apply to these app reviews; their bank/application scope is retained.")
        if year:
            if source.get("supports_year"):records=[r for r in records if day(r.get("review_date")) and day(r["review_date"]).year==int(year)]
            else:
                notices.append("Verified review dates are unavailable; review results cannot use the year filter.")
                return [],False
    return records,source["available"]

def bsp_context(records):
    clean=[];groups=defaultdict(list)
    for row in records:
        try:year=int(row["observation_year"])
        except (TypeError,ValueError,KeyError):continue
        url=data.safe_url(row.get("source_url"))
        host=urlsplit(url).hostname.lower() if url else ""
        if not any(host==domain or host.endswith('.'+domain) for domain in ('bsp.gov.ph','pdic.gov.ph')) or not 1900<=year<=2100:continue
        item={k:row.get(k) for k in ("publication","indicator","value_numeric","value_raw","unit","geography","source_url")}
        item["year"]=year;clean.append(item)
        if number(item["value_numeric"]) is not None and row.get('period_type','YEAR')=='YEAR' and all(item.get(k) for k in ("indicator","unit","geography")):
            groups[(item["indicator"],item["unit"],item["geography"],row.get('denominator'))].append(item)
    series=[]
    for (indicator,unit,geography,denominator),rows in groups.items():
        by_year=defaultdict(list)
        for row in rows:by_year[row["year"]].append(row)
        if any(len({number(r["value_numeric"]) for r in year_rows})!=1 for year_rows in by_year.values()):continue
        ordered=[by_year[y][0] for y in sorted(by_year)]
        if len(ordered)<2:continue
        values=[float(number(row["value_numeric"])) for row in ordered];low=min(0,min(values));high=max(0,max(values))
        span=high-low or 1
        points=" ".join(f"{90+(row['year']-ordered[0]['year'])*380/(ordered[-1]['year']-ordered[0]['year']):.2f},{180-(v-low)*150/span:.2f}" for row,v in zip(ordered,values))
        series.append(dict(indicator=indicator,unit=unit,geography=geography,rows=ordered,points=points,
            low=low,high=high,first=ordered[0]["year"],last=ordered[-1]["year"]))
    return dict(records=clean,series=series)

def context(conn,bank=None,service=None,respondent=None,source="all",demo=False,year=None):
    entries=directory(conn)
    identities={r["bank_id"]:r for r in data.rows(conn,"SELECT bank_id,official_name FROM sb_bank_identities ORDER BY official_name")}
    categories=data.rows(conn,"SELECT service_id,service_code,service_name FROM sb_service_categories ORDER BY service_name")
    notices=[]
    survey_source=(sources.demo_survey(conn) if demo else sources.survey(conn)) if source in ("all","survey") else dict(excluded=True,available=False,records=[],aggregates=[],supports_service=False,supports_year=False)
    review_source=(sources.demo_reviews(conn) if demo else sources.reviews(conn)) if source in ("all","reviews") else dict(excluded=True,available=False,records=[],supports_service=False,supports_year=False)
    survey_records,survey_available=observations(survey_source,"SURVEY_OBSERVATION",demo,bank,service,respondent,year,identities,notices)
    review_records,reviews_available=observations(review_source,"APP_REVIEW",demo,bank,service,respondent,year,identities,notices)
    survey=survey_summary(survey_records,survey_available,identities)
    preference_results=[]
    if demo:
        for key,label in [('reason_for_choosing_a_bank','Bank Selection Factors'),('preferred_accessibility','Preferred Accessibility')]:
            counts=Counter(r.get('preference_details',{}).get(key) for r in survey_records if r.get('preference_details',{}).get(key))
            preference_results.append(dict(label=label,values=[dict(label=k,count=v) for k,v in counts.most_common()],expectations=False))
        expected=[]
        for key,label in [('expected_service_quality','Service Quality'),('expected_convenience','Convenience'),('expected_security','Security'),('expected_digital_banking_performance','Digital Banking')]:
            values=[number(r.get('preference_details',{}).get(key)) for r in survey_records if r.get('respondent_type')=='Prospective' and number(r.get('preference_details',{}).get(key)) is not None]
            expected.append(dict(label=label,value=sum(values)/len(values) if values else None,count=len(values)))
        preference_results.append(dict(label='Prospective Client Expectations',values=expected,expectations=True))
    reviews=review_summary(review_records,reviews_available,identities)
    if not demo and survey_source.get("aggregates") and not survey_available and not (service or respondent or year):
        records=[r for r in survey_source["aggregates"] if not bank or r.get("bank_id")==bank]
        released=data.recommendation_rows(conn,"sb_public_banks")
        aggregate=summarize(records,released)
        allowed={c["key"] for c in aggregate["cards"] if c["value"] is not None}
        for original,card in zip(survey["cards"],aggregate["cards"]):
            if card["value"] is not None:original.update(value=card["value"],n=card["count"],low=card["low"],high=card["high"],context=card["context"])
        for key,label,icon in DIMENSIONS:
            if key not in allowed:continue
            for identity in released:
                card=next(c for c in summarize(records,[identity])["cards"] if c["key"]==key)
                if card["value"] is not None:survey["by_bank"][key].append(dict(bank_id=identity["bank_id"],name=identity["official_name"],value=card["value"],n=card["count"],low=card["low"],high=card["high"]))
        notices.append("Released bank-level averages can be displayed, but raw respondent counts, median, SD and distributions remain unavailable.")
    bsp=bsp_context(sources.bsp(conn,year)) if source in ("all","bsp") else dict(records=[],series=[])
    if source in ("all","bsp") and (bank or service or respondent):
        notices.append("BSP indicators retain their actual national/sector scope; bank, service and respondent filters do not apply.")
    if demo:notices.append("CS09 simulated survey/review results are isolated. Official BSP statistics are displayed separately and never averaged into satisfaction or recommendation scores. Private onboarding accounts are excluded.")
    if respondent=="Prospective":notices.append("Prospective client expectations are counted separately and excluded from actual customer satisfaction statistics.")
    services=service_summary(survey_records,categories) if survey_available and survey_source["supports_service"] else []
    covered={r["bank_id"] for r in survey_records+review_records}
    bank_count=len(covered) if survey_available or reviews_available else None
    insights=[]
    cards=[c for c in survey["cards"] if c["value"] is not None]
    if len(cards)>1 and len({(str(c["low"]),str(c["high"]),c["context"]) for c in cards})==1:
        highest=max(c["value"] for c in cards);lowest=min(c["value"] for c in cards)
        if highest!=lowest:
            for heading,value in [("Highest Observed Satisfaction Dimension",highest),("Lowest Observed Satisfaction Dimension",lowest)]:
                selected=[c for c in cards if c["value"]==value]
                insights.append(dict(title=heading,text=", ".join(c["label"] for c in selected),value=value,high=selected[0]["high"],n=selected[0]["n"],context=selected[0]["context"]))
    if reviews["classified"]:
        for row in reviews["sentiment"]:
            insights.append(dict(title=row["label"]+" Classified Review Sentiment",text=f"{row['count']} of {reviews['classified']} classified reviews; unclassified reviews excluded from this denominator.",percent=row["percent"]))
    if services:
        maximum=max(r["used"] for r in services)
        if maximum:insights.append(dict(title="Most Commonly Used Service",text=", ".join(r["name"] for r in services if r["used"]==maximum)+f" · {maximum} eligible respondents. Multiple responses permitted."))
    survey.pop("records",None)
    known={r["bank_id"] for r in entries if r["resolved"]}
    return dict(entries=entries,identities=identities,categories=categories,category_groups=category_groups(categories),
        linked=identities.get(bank) if bank and bank not in known else None,
        bank=bank,service=service,respondent=respondent,source=source,source_options=SOURCES,demo=demo,year=year,
        survey=survey,reviews=reviews,bsp=bsp,services=services,insights=insights,
        banks_covered=bank_count,notices=list(dict.fromkeys(notices)),
        survey_available=survey_available,reviews_available=reviews_available,dimensions=DIMENSIONS,preference_results=preference_results)
