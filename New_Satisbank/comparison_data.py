"""Comparison reads reuse the approved directory, research and Phase 7 engine."""
from datetime import date
from collections import defaultdict
import module_data as data
from bank_profile_data import directory,research,feedback
from dashboard_data import DIMENSIONS,logo_catalog
from recommendation_engine import recommend,financial_matches
from comparison_policy import flags
import comparison_store as store

def category_groups(categories):
    groups=defaultdict(list)
    for row in categories:
        code=row["service_code"]
        if code in ("SAVINGS","CHECKING","TIME_DEPOSIT"):group="Deposits"
        elif code.endswith("_LOAN"):group="Loans"
        elif code.endswith("_CARD"):group="Cards"
        elif code in ("DIGITAL_BANKING","MOBILE_BANKING","ONLINE_BANKING"):group="Digital Banking Services"
        else:group="Other Financial Services"
        groups[group].append(row)
    return [(group,groups[group]) for group in ("Deposits","Loans","Cards","Digital Banking Services","Other Financial Services") if groups[group]]

def comparable_disclosures(items,service):
    if not service or len(items)<2:return []
    inputs={kind:[row for item in items for row in item[kind]] for kind in ("products","rates","fees")}
    criteria=[dict(key="service:"+service,kind="service",service=service)]
    criteria.extend(dict(key=key,kind="financial") for key in ("savings_rate","loan_rate","fees","balance"))
    assessed=financial_matches(inputs,{item["bank_id"] for item in items},criteria,date.today())
    return [dict(criterion=key,records=[dict(bank_id=bank,disclosure=details["records"][0]) for bank,details in matches.items()],
        scope="Comparable disclosures among selected banks; unranked") for key,matches in assessed.items()]

def context(conn,selected,service,user=None,preselected=None):
    entries=directory(conn)
    canonical=data.rows(conn,"SELECT bank_id,official_name,bank_classification FROM sb_bank_identities ORDER BY official_name")
    identities={row["bank_id"]:row for row in canonical}
    categories=data.rows(conn,"SELECT service_id,service_code,service_name FROM sb_service_categories ORDER BY service_name")
    service_name=next((r["service_name"] for r in categories if r["service_id"]==service),"All Categories")
    active=selected or preselected or []
    known={r["bank_id"] for r in entries if r["resolved"]}
    linked=[dict(identities[bank],classification=identities[bank]["bank_classification"],resolved=True,aliases=[]) for bank in active if bank not in known]
    preferences=data.user_preferences(conn,user) if user and selected else None
    result=recommend(conn,user,preferences) if selected else dict(state="not_requested",results=[],evaluated=[])
    statuses=flags(result,selected)
    released=data.recommendation_rows(conn,"sb_public_banks") if selected else []
    measurements=data.satisfaction(conn) if selected else []
    items=[]
    for bank in selected:
        identity=identities[bank]
        products=data.products(conn,bank)
        product_services={r["product_id"]:r.get("service_id") for r in products}
        def applicable(records):
            if not service:return records
            return [r for r in records if r.get("service_id")==service or
                (r.get("service_id") is None and r.get("scope_type")=="PRODUCT"
                 and product_services.get(r.get("product_id"))==service)]
        items.append(dict(identity,name=identity["official_name"],profile=data.bank_profile(conn,bank),
            research=research(measurements,released,bank),feedback=feedback(measurements,released,bank),
            match=statuses[bank],services=data.eligible_services(conn,bank,service),
            products=[r for r in products if not service or r.get("service_id")==service],
            rates=applicable(data.interest_rates(conn,bank)),fees=applicable(data.fees(conn,bank))))
    values=[card for item in items for card in item["research"]["cards"] if card["value"] is not None]
    compatible=len({(card["low"],card["high"]) for card in values})==1 if values else False
    saved=store.list_saved(conn,user)
    already_saved=any(set(r["banks"])==set(selected) and r["service_id"]==(service or None) for r in saved) if selected else False
    service_rankings=[]
    if data.academic_demo() and service:
        from academic_data import summary
        supported={r['bank_id'] for r in data.eligible_services(conn,service=service)}
        # The ordering is overall simulated satisfaction among banks with supported published products.
        # It is not an independently measured service-specific score.
        service_rankings=summary(data.satisfaction(conn),[r for r in data.recommendation_rows(conn,'sb_public_banks') if r['bank_id'] in supported])['rankings']
    return dict(entries=entries,directory_count=len(entries),selectable=sum(r["resolved"] for r in entries),
        linked=linked,identities=identities,logos=logo_catalog(),categories=categories,category_groups=category_groups(categories),
        service=service,service_name=service_name,selected=selected,preselected=active,bank_results=items,
        recommendation=result,chart_available=bool(values) and compatible,chart_scales_incompatible=bool(values) and not compatible,
        dimensions=DIMENSIONS,storage_ready=store.ready(conn),saved=saved,already_saved=already_saved,
        comparable=comparable_disclosures(items,service),service_rankings=service_rankings)
