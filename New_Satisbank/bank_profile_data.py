"""Bank Profile presentation using canonical MariaDB lineage and eligible shared reads."""
from collections import defaultdict
from datetime import date
import json,math
from dashboard_data import DIMENSIONS,logo_catalog,summarize
import module_data as data
from recommendation_engine import evidence_valid

SOURCE="cleaned/bank_master_and_scope/bank_master.csv"
SCOPE="PHYSICAL_BANK_SOURCE_CLAIM"

def directory(conn):
    if data.academic_demo():
        return [dict(r,inventory_key=r['bank_id'],classification=r['bank_classification'] or '',aliases=[],resolved=True) for r in data.rows(conn,'SELECT bank_id,official_name,bank_classification FROM sb_bank_identities ORDER BY official_name')]
    records=data.rows(conn,"""SELECT s.stage_id,s.raw_payload,b.bank_id,b.official_name,b.bank_classification
        FROM sb_stage_records s LEFT JOIN sb_bank_identities b ON b.stage_id=s.stage_id
        AND b.bank_id=JSON_UNQUOTE(JSON_EXTRACT(s.raw_payload,'$.bank_id'))
        WHERE s.entity_type='BANK' AND s.source_file=%s
        AND JSON_UNQUOTE(JSON_EXTRACT(s.raw_payload,'$.institution_presence_type'))=%s""",(SOURCE,SCOPE))
    aliases=defaultdict(list)
    for row in data.rows(conn,"SELECT bank_id,alias_value,normalized_alias FROM sb_bank_aliases WHERE mapping_status='RESOLVED'"):
        aliases[row["bank_id"]].extend([row["alias_value"],row["normalized_alias"]])
    entries=[]
    for row in records:
        payload=json.loads(row["raw_payload"])
        bank_id=row["bank_id"]
        name=row["official_name"] or payload.get("official_bank_name") or "Unresolved inventory entry"
        entries.append(dict(inventory_key=str(row["stage_id"]),bank_id=bank_id,official_name=name,
            classification=row["bank_classification"] or "",aliases=aliases[bank_id] if bank_id else [],
            resolved=bool(bank_id)))
    # A lineage conflict must not silently bind financial information to an identity.
    counts=defaultdict(int)
    for entry in entries:
        if entry["bank_id"]:counts[entry["bank_id"]]+=1
    for entry in entries:
        if entry["bank_id"] and counts[entry["bank_id"]]>1:
            entry.update(bank_id=None,resolved=False,classification="",aliases=[])
    return sorted(entries,key=lambda r:(r["official_name"].casefold(),r["inventory_key"]))

def research(measurements,released,bank):
    overall=summarize(measurements,released)
    selected=[row for row in released if row["bank_id"]==bank]
    supported={c["key"] for c in overall["cards"] if c["value"] is not None}
    # Preserve labels while withholding dimensions whose global cohorts conflict.
    cards=[]
    for card in summarize(measurements,selected)["cards"]:
        if card["key"] not in supported:card=dict(key=card["key"],label=card["label"],icon=card["icon"],value=None)
        cards.append(card)
    rated=[]
    if "overall_satisfaction" in supported:
        for identity in released:
            summary=summarize(measurements,[identity])
            if summary["rankings"]:rated.append(summary["rankings"][0]["overall"])
    value=cards[0]["value"]
    rank=1+sum(v>value for v in rated) if value is not None else None
    if data.academic_demo() and (cards[0].get('count',0)<5):rank=None
    dimensions=[c for c in cards if c["key"]!="overall_satisfaction"]
    compatible=all(c["value"] is not None for c in dimensions) and len({(c["low"],c["high"],c["context"]) for c in dimensions if c["value"] is not None})==1
    radar=None
    if compatible:
        # Native responsive SVG: four measured dimensions only.
        points=[]
        for i,card in enumerate(dimensions):
            fraction=float((card["value"]-card["low"])/(card["high"]-card["low"]))
            angle=-math.pi/2+i*math.pi/2
            points.append(f"{150+82*fraction*math.cos(angle):.2f},{130+82*fraction*math.sin(angle):.2f}")
        radar=dict(points=" ".join(points),low=dimensions[0]["low"],high=dimensions[0]["high"])
    return dict(cards=cards,rank=rank,rated_count=len(rated),radar=radar)

def feedback(measurements,released,bank):
    if data.academic_demo():
        return next((r.get('feedback_summary') for r in measurements if r['bank_id']==bank and r['dimension']=='overall_satisfaction'),None)
    # Future aggregate feedback contract on an eligible explicit overall measure.
    eligible=summarize(measurements,[r for r in released if r["bank_id"]==bank])
    if not eligible["rankings"]:return None
    measure=eligible["rankings"][0]["metrics"]["overall_satisfaction"]
    document=measure.get("feedback_summary")
    if not isinstance(document,dict) or not isinstance(document.get("summary"),str):return None
    def themes(key):
        values=document.get(key)
        return [v for v in values if isinstance(v,str)] if isinstance(values,list) else []
    return dict(summary=document["summary"],positive=themes("positive"),
        concerns=themes("concerns"),count=measure["sample_count"],
        source_url=measure["source_url"],context=measure["instrument"]+" · "+measure["population"]+" · "+measure["period"])

def context(conn,bank=None,inventory=None,user=None):
    entries=directory(conn)
    result=dict(entries=entries,count=len(entries),resolved=sum(r["resolved"] for r in entries),
        classifications=sorted({r["classification"] for r in entries if r["classification"]}),
        logos=logo_catalog(),selected=None,unresolved=None)
    if inventory:
        result["unresolved"]=next((r for r in entries if r["inventory_key"]==inventory and not r["resolved"]),None)
        if not result["unresolved"]:raise LookupError("Unknown unresolved inventory entry")
        return result
    if not bank:return result
    identity=data.rows(conn,"SELECT bank_id,official_name,bank_classification FROM sb_bank_identities WHERE bank_id=%s",(bank,))
    if not identity:raise LookupError("Unknown canonical bank")
    released=data.recommendation_rows(conn,"sb_public_banks")
    measurements=data.satisfaction(conn)
    profile=data.bank_profile(conn,bank)
    research_data=research(measurements,released,bank)
    saved={r["bank_id"] for r in data.saved_banks(conn,user)} if user else set()
    entry=next((r for r in entries if r["bank_id"]==bank),None)
    result["selected"]=dict(identity[0],profile=profile,research=research_data,feedback=feedback(measurements,released,bank),
        aliases=entry["aliases"] if entry else [],in_inventory=bool(entry),bookmarked=bank in saved,
        services=data.eligible_services(conn,bank),products=data.products(conn,bank),
        rates=data.interest_rates(conn,bank),fees=data.fees(conn,bank),branches=data.confirmed_locations(conn,bank),
        operation=next((r for r in released if r["bank_id"]==bank and evidence_valid(r,"CURRENT_BANK_OPERATION",date.today())),None))
    return result
