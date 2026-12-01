"""Dashboard presentation of released research; never a second matching engine."""
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import re
from recommendation_engine import number
from module_data import display_evidence_valid as evidence_valid
import module_data as data

DIMENSIONS = (
    ("overall_satisfaction", "Overall Customer Satisfaction", "ri-star-line"),
    ("service_quality", "Service Quality", "ri-customer-service-2-line"),
    ("trust_security", "Trust", "ri-shield-check-line"),
    ("digital_banking", "Digital Banking", "ri-smartphone-line"),
    ("loyalty", "Customer Loyalty", "ri-heart-line"),
)

def logo_catalog():
    """Existing numbered assets encode the canonical bank identity, not a rating."""
    result = {}
    folder = Path(__file__).resolve().parent / "static/images/BankLogo"
    for path in sorted(folder.glob("*")):
        match = re.fullmatch(r"(\d+)_.*\.(?:png|jpe?g|webp)",path.name,re.I)
        if match:
            result["SB-" + match[1].zfill(3)] = "images/BankLogo/" + path.name
    return result

def summarize(measurements, banks, today=None):
    if data.academic_demo():
        from academic_data import summary
        return summary(measurements,banks)
    """Fail closed on missing evidence, conflicting facts or incompatible cohorts.

    Contract extends the shared performance measurements with sample_count and
    period. There is no eligible live research fact table yet; satisfaction()
    intentionally returns []. An authorized future retrieval adapter must supply
    this contract. No synthetic analytics or onboarding ratings are read here.
    """
    today = today or date.today()
    identities = {r["bank_id"]: r for r in banks
                  if evidence_valid(r,"CURRENT_BANK_OPERATION",today)}
    by_dimension = defaultdict(list)
    for row in measurements:
        key = row.get("dimension")
        value, low, high = (number(row.get(k)) for k in ("value","scale_min","scale_max"))
        count = number(row.get("sample_count"))
        if (key not in dict((k,t) for k,t,_ in DIMENSIONS)
            or row.get("bank_id") not in identities or row.get("comparable") is not True
            or not row.get("instrument") or not row.get("population") or not row.get("period")
            or not data.safe_url(row.get("source_url"))
            or not evidence_valid(row,"MEASUREMENT_"+key.upper(),today)
            or None in (value,low,high,count) or high<=low or not low<=value<=high
            or count<=0 or count!=int(count) or row.get("data_label")=="DEMO ONLY"):
            continue
        by_dimension[key].append(dict(row,value=value,scale_min=low,scale_max=high,sample_count=int(count)))
    cards=[]; ratings=defaultdict(dict)
    for key,label,icon in DIMENSIONS:
        group = by_dimension[key]
        signatures = {(r["instrument"],r["population"],r["period"],r["scale_min"],r["scale_max"]) for r in group}
        if len(signatures)!=1: group=[]
        duplicates=Counter(r["bank_id"] for r in group)
        group=[r for r in group if duplicates[r["bank_id"]]==1]
        card=dict(key=key,label=label,icon=icon,value=None)
        if group:
            count=sum(r["sample_count"] for r in group)
            value=sum(r["value"]*r["sample_count"] for r in group)/count
            first=group[0]
            card.update(value=value,low=first["scale_min"],high=first["scale_max"],count=count,
                        percent=(value-first["scale_min"])/(first["scale_max"]-first["scale_min"])*100,
                        context=first["instrument"]+" · "+first["population"]+" · "+first["period"])
            card["sources"] = sorted({r["source_url"] for r in group})
            for row in group: ratings[row["bank_id"]][key]=row
        cards.append(card)
    ranked=[]
    for bank_id, metrics in ratings.items():
        if "overall_satisfaction" in metrics:
            ranked.append(dict(identities[bank_id],metrics=metrics,overall=metrics["overall_satisfaction"]["value"]))
    ranked.sort(key=lambda r:(-r["overall"],r["bank_id"]))
    last=None;rank=0
    for i,row in enumerate(ranked,1):
        if last!=row["overall"]:rank=i
        row["rank"]=rank;last=row["overall"]
    digital=[dict(identities[k],rating=v["digital_banking"]) for k,v in ratings.items() if "digital_banking" in v]
    digital.sort(key=lambda r:(-r["rating"]["value"],r["bank_id"]))
    insights=[]
    # Cross-dimension findings require identical instruments/cohorts/period/scales.
    available=[c for c in cards if c["value"] is not None]
    contexts={(c["context"],c["low"],c["high"]) for c in available}
    if len(available)>=2 and len(contexts)==1:
        highest=max(c["value"] for c in available);lowest=min(c["value"] for c in available)
        if highest!=lowest:
            for title,value in [("Highest-rated dimension",highest),("Lowest-rated dimension",lowest)]:
                chosen=[c for c in available if c["value"]==value]
                insights.append(dict(title=title,label=", ".join(c["label"] for c in chosen),
                    value=value,low=chosen[0]["low"],high=chosen[0]["high"],context=chosen[0]["context"]))
    return dict(cards=cards,rankings=ranked[:10],top_banks=ranked[:5],digital=digital[:10],insights=insights)

def dashboard_context(conn,user_id):
    released=data.recommendation_rows(conn,"sb_public_banks")
    result=summarize(data.satisfaction(conn),released)
    result["logos"]=logo_catalog()
    result["bank_details"]={r["bank_id"]:r for r in released
                            if evidence_valid(r,"CURRENT_BANK_OPERATION",date.today())}
    result["saved_bank_ids"]={r["bank_id"] for r in data.saved_banks(conn,user_id)} if user_id else set()
    result["first_name"]=None
    if user_id:
        account=data.rows(conn,"SELECT full_name,username FROM users WHERE id=%s",(user_id,))
        if account:
            name=account[0]["full_name"] or account[0]["username"]
            result["first_name"]=name.split()[0] if name and name.strip() else None
    return result
