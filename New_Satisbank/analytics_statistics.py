"""Deterministic descriptive calculations; no inference, NLP or private records."""
from collections import Counter,defaultdict
from decimal import Decimal
import json,math,statistics
from recommendation_engine import number,evidence_valid,day
from module_data import safe_url
from datetime import date

DIMENSIONS=(("overall_satisfaction","Overall Customer Satisfaction","ri-star-line"),
    ("service_quality","Service Quality","ri-customer-service-2-line"),("trust_security","Trust","ri-shield-check-line"),
    ("digital_banking","Digital Banking","ri-smartphone-line"),("loyalty","Customer Loyalty","ri-heart-line"))

def eligible(row,kind,demo=False):
    if demo:return row.get("data_label")=="DEMO ONLY"
    return (row.get("record_type")==kind and row.get("data_class")=="VERIFIED_RESEARCH"
        and row.get("research_release")=="APPROVED" and row.get("consent_status")=="CONSENTED"
        and evidence_valid(row,"OTHER",date.today()) and safe_url(row.get("source_url"))
        and row.get("data_label")!="DEMO ONLY")

def unique(records,key):
    groups=defaultdict(list)
    for row in records:
        if row.get(key) and row.get("source_id"):groups[(row["source_id"],row[key])].append(row)
    output=[];conflicts=0
    for group in groups.values():
        signatures={json.dumps(row,sort_keys=True,default=str) for row in group}
        if len(signatures)==1:output.append(group[0])
        else:conflicts+=1
    return output,conflicts

def descriptive(values):
    values=[float(v) for v in values if number(v) is not None and math.isfinite(float(number(v)))]
    return dict(n=len(values),mean=statistics.mean(values) if values else None,
        median=statistics.median(values) if values else None,
        sd=statistics.stdev(values) if len(values)>1 else None,
        minimum=min(values) if values else None,maximum=max(values) if values else None)

def histogram(values,low,high):
    if not values:return []
    values=[number(v) for v in values];low=number(low);high=number(high)
    integer_scale=low==low.to_integral_value() and high==high.to_integral_value() and high-low<=10 and all(v==v.to_integral_value() for v in values)
    if integer_scale:
        bins=[dict(label=str(i),count=sum(v==i for v in values)) for i in range(int(low),int(high)+1)]
    else:
        step=(high-low)/Decimal(5)
        bins=[]
        for i in range(5):
            a,b=low+i*step,low+(i+1)*step
            count=sum(a<=v and (v<b if i<4 else v<=b) for v in values)
            bins.append(dict(label=f"{a:.2f}–{b:.2f}"+(" inclusive" if i==4 else " (upper exclusive)"),count=count))
    maximum=max(b["count"] for b in bins) or 1
    for row in bins:row.update(percent=100*row["count"]/len(values),height=100*row["count"]/maximum)
    return bins

def survey_summary(records,available,identities):
    counts=Counter(row.get("respondent_type") if row.get("respondent_type") in ("Existing","Prospective") else "Unknown" for row in records)
    respondents=[dict(label=label,count=counts[label],percent=100*counts[label]/len(records) if records else None,
        offset=sum(100*counts[k]/len(records) for k in ("Existing","Prospective","Unknown")[:i]) if records else 0)
        for i,label in enumerate(("Existing","Prospective","Unknown"))]
    experienced=[row for row in records if row.get("respondent_type")=="Existing" and row.get("comparable") is True]
    cards=[];statistics_rows=[];by_bank={};values_by_key={}
    for key,label,icon in DIMENSIONS:
        valid=[]
        for row in experienced:
            ratings=row.get("ratings") if isinstance(row.get("ratings"),dict) else {}
            value,low,high=(number(ratings.get(key)),number(row.get("scale_min")),number(row.get("scale_max")))
            if (None in (value,low,high) or not low<=value<=high or high<=low
                or not row.get("instrument") or not row.get("population") or not row.get("period")):continue
            valid.append((row,value,low,high))
        signatures={(r["instrument"],r["population"],r["period"],a,b) for r,v,a,b in valid}
        incompatible=len(signatures)>1
        if incompatible:valid=[]
        if valid and all(r.get('data_label')=='DEMO ONLY' for r,v,a,b in valid) and len(valid)<3:valid=[]
        values=[v for r,v,a,b in valid];stats=descriptive(values)
        low,high=(valid[0][2],valid[0][3]) if valid else (None,None)
        card=dict(key=key,label=label,icon=icon,value=stats["mean"],low=low,high=high,n=stats["n"] if available else None,
            incompatible=incompatible,context=" · ".join(str(x) for x in next(iter(signatures))[:3]) if len(signatures)==1 else "")
        cards.append(card);statistics_rows.append(dict(stats,key=key,label=label,n=stats["n"] if available else None))
        values_by_key[key]=values
        banks=defaultdict(list)
        for row,value,a,b in valid:
            if row.get("bank_id") in identities:banks[row["bank_id"]].append(value)
        by_bank[key]=[dict(bank_id=bank,name=identities[bank]["official_name"],value=descriptive(observations)["mean"],
            n=len(observations),low=low,high=high) for bank,observations in sorted(banks.items(),key=lambda item:identities[item[0]]["official_name"].casefold()) if len(observations)>=3 or not any(r.get('data_label')=='DEMO ONLY' for r in experienced)]
    overall=cards[0]
    distribution=histogram(values_by_key["overall_satisfaction"],overall["low"],overall["high"]) if overall["value"] is not None else []
    return dict(count=len(records) if available else None,cards=cards,statistics=statistics_rows,respondents=respondents,
        distribution=distribution,by_bank=by_bank,records=records)

def review_summary(records,available,identities):
    labels=Counter();groups=defaultdict(list);methods=set()
    for row in records:
        label=str(row.get("sentiment","")).strip().title()
        classified=label in ("Positive","Neutral","Negative") and row.get("sentiment_verified") is True and isinstance(row.get("method"),str) and bool(row["method"].strip())
        labels[label if classified else "Unclassified"]+=1
        if classified:methods.add(row["method"])
        groups[(row.get("bank_id"),row.get("app_name") or row.get("platform") or "Application not specified")].append(row)
    classified=sum(labels[label] for label in ("Positive","Neutral","Negative"))
    sentiment=[dict(label=label,count=labels[label],percent=100*labels[label]/classified if classified else None)
        for label in ("Positive","Neutral","Negative")]
    apps=[]
    for (bank,app),group in groups.items():
        valid=[]
        for row in group:
            value,a,b=number(row.get("rating")),number(row.get("scale_min")),number(row.get("scale_max"))
            if None not in (value,a,b) and b>a and a<=value<=b:valid.append((value,a,b))
        scales={(a,b) for v,a,b in valid}
        if len(scales)!=1:valid=[]
        low,high=(valid[0][1],valid[0][2]) if valid else (None,None)
        values=[v for v,a,b in valid]
        apps.append(dict(bank_id=bank,name=identities.get(bank,{}).get("official_name","Bank mapping unavailable"),app=app,
            count=len(group),rating=descriptive(values)["mean"],low=low,high=high,valid_n=len(values),
            distribution=histogram(values,low,high) if values else [],
            period_start=min((str(day(r["review_date"])) for r in group if day(r.get("review_date"))),default="Not available"),
            period_end=max((str(day(r["review_date"])) for r in group if day(r.get("review_date"))),default="Not available"),
            sources=sorted({r["source_url"] for r in group if safe_url(r.get("source_url"))})))
    dates=[day(r.get("review_date")) for r in records if day(r.get("review_date"))]
    return dict(count=len(records) if available else None,apps=apps,sentiment=sentiment,classified=classified if available else None,
        unclassified=labels["Unclassified"] if available else None,methods=sorted(methods),app_count=len(apps),
        period_start=str(min(dates)) if dates else "Not available",period_end=str(max(dates)) if dates else "Not available")

def links(row,key):
    value=row.get(key)
    return set(value) if isinstance(value,(list,tuple,set,dict)) else set()


def service_summary(records,categories):
    total=len(records);result=[]
    for category in categories:
        code=category["service_id"]
        used=[r for r in records if code in links(r,"used_services")]
        preferred=[r for r in records if code in links(r,"preferred_services")]
        values=[]
        for row in used:
            if row.get("respondent_type")!="Existing" or row.get("comparable") is not True:continue
            ratings=row.get("service_ratings") if isinstance(row.get("service_ratings"),dict) else {}
            value=number(ratings.get(code));a=number(row.get("scale_min"));b=number(row.get("scale_max"))
            if (None not in (value,a,b) and b>a and a<=value<=b and row.get("instrument") and row.get("population") and row.get("period")):
                values.append((value,a,b,row["instrument"],row["population"],row["period"]))
        scales={(a,b,i,p,t) for v,a,b,i,p,t in values}
        comparable=len(scales)==1
        if used or preferred:
            result.append(dict(id=code,name=category["service_name"],used=len(used),preferred=len(preferred),
                usage_percent=100*len(used)/total if total else None,preference_percent=100*len(preferred)/total if total else None,
                rating=descriptive([v[0] for v in values])["mean"] if comparable else None,
                n=len(values) if comparable else 0,high=values[0][2] if comparable else None))
    return result
