"""Deterministic content matching. Database reads live in module_data."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from recommendation_config import DEFAULT, DEFAULT_WEIGHT, PRIORITIES, PERFORMANCE, ACCESS


def number(value):
    if value is None or isinstance(value,bool):
        return None
    try:
        result=Decimal(str(value))
        return result if result.is_finite() else None
    except InvalidOperation:
        return None


def day(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError,ValueError):
        return None


def evidence_valid(record,scope,today):
    start,end=day(record.get("verified_on")),day(record.get("valid_until"))
    return (record.get("evidence_status")=="VERIFIED" and record.get("evidence_scope")==scope
            and start is not None and end is not None and start<=today<=end
            and record.get("evidence_id") is not None)


def reference(record):
    return {key:str(record.get(key) or "") for key in ("evidence_id","source_url","verified_on","valid_until")}


def criterion_registry(preferences,taxonomy):
    answers=preferences["answers"]
    criteria={}
    notes=[]
    def add(key,label,kind,weight=DEFAULT_WEIGHT,**extra):
        criteria.setdefault(key,dict(key=key,label=label,kind=kind,weight=weight,**extra))
    for service in dict.fromkeys(answers.get("services",[])):
        if service=="Not sure yet":
            notes.append("Not sure yet supplies no service constraint.")
        elif service=="Other":
            add("manual_service","Other service — "+answers.get("other_service",""),"unsupported")
        elif service in taxonomy:
            add("service:"+service,taxonomy[service],"service",service=service)
        else:
            add("unsupported:"+service,service,"unsupported")
    for key,label in PERFORMANCE.items():
        weight=preferences.get("importance_weights",{}).get(key)
        add(key,label,"performance",weight=weight,dimension=key)
    for priority in dict.fromkeys(answers.get("preferences",[])):
        item=PRIORITIES.get(priority)
        if item is None:
            add("unsupported:"+priority,priority,"unsupported")
            continue
        key,label=item
        if key in PERFORMANCE:
            continue
        if key=="physical_access":
            add("access:branches","Confirmed physical branch availability","access",channel="branches")
            add("access:atms","Nearby ATMs","access",channel="atms")
        else:
            add(key,label,"financial" if key in ("fees","balance","loan_rate","savings_rate") else "unknown")
    for value in dict.fromkeys(answers.get("accessibility",[])):
        if value=="No specific preference":
            continue
        channel=ACCESS.get(value)
        if channel:
            add("access:"+channel,value,"access",channel=channel)
        else:
            add("unsupported:"+value,value,"unsupported")
    legacy=answers.get("legacy",{})
    for group,values in legacy.items():
        for value in dict.fromkeys(values):
            notes.append("Saved "+group.replace("_"," ")+" — "+value+" remains unresolved or unsupported.")
            if group in ("services","preferences","accessibility"):
                add("legacy:"+group+":"+value,value,"unsupported")
    if answers.get("other_bank"):
        notes.append("Manual bank name — "+answers["other_bank"]+" has no inferred bank identity.")
    return list(criteria.values()),notes


def financial_normalize(values,higher=False):
    """One observation per bank, at least two banks. Tied values receive neutral 0.5."""
    clean={bank:number(v) for bank,v in values.items()}
    clean={bank:v for bank,v in clean.items() if v is not None and v>=0}
    if len(clean)<2:
        return {}
    low,high=min(clean.values()),max(clean.values())
    if low==high:
        return {bank:Decimal("0.5") for bank in clean}
    return {bank:(value-low)/(high-low) if higher else (high-value)/(high-low)
            for bank,value in clean.items()}


def financial_matches(inputs,candidates,criteria,today):
    product_counts=Counter(r.get("product_id") for r in inputs["products"])
    products={r["product_id"]:r for r in inputs["products"]
              if product_counts[r["product_id"]]==1
              if r.get("bank_id") in candidates and evidence_valid(r,"PRODUCT_TERMS",today)}
    requested={c["service"] for c in criteria if c["kind"]=="service"}
    output={}
    for criterion in criteria:
        key=criterion["key"]
        if criterion["kind"]!="financial":
            continue
        is_rate=key in ("loan_rate","savings_rate")
        field={"loan_rate":"annual_rate","savings_rate":"annual_rate","fees":"fee_amount","balance":"maintaining_balance"}[key]
        groups=defaultdict(lambda:defaultdict(list))
        for r in inputs["rates" if is_rate else "fees"]:
            product=products.get(r.get("product_id"))
            scope="RATE_TERMS" if is_rate else "FEE_TERMS"
            value=number(r.get(field))
            if (r.get("bank_id") not in candidates or not product or product["bank_id"]!=r["bank_id"]
                or r.get("scope_type")!="PRODUCT" or not evidence_valid(r,scope,today)
                or value is None or value<0):
                continue
            service=product.get("service_id")
            if requested and service not in requested:
                continue
            if key=="loan_rate" and not str(service).endswith("_LOAN"):
                continue
            if key in ("savings_rate","balance") and service not in ("SVC_SAVINGS","SVC_CHECKING","SVC_TIME_DEPOSIT"):
                continue
            effective=day(r.get("effective_date"))
            expiry=day(r.get("expiration_date"))
            if effective is None or effective>today or (r.get("expiration_date") and (expiry is None or expiry<today)):
                continue
            currency=r.get("currency")
            conditions=r.get("conditions_raw")
            missing_descriptors={"unknown","not stated","not available","not verified","n/a","not publicly disclosed"}
            if (not currency or len(currency)!=3 or not currency.isalpha() or currency!=currency.upper()
                or not conditions or conditions.strip().casefold() in missing_descriptors):
                continue
            if is_rate:
                if r.get("rate_period")!="ANNUAL" or r.get("rate_unit")!="PERCENTAGE_POINTS" or not r.get("tier_raw") or r["tier_raw"].strip().casefold() in missing_descriptors:
                    continue
                if r.get("disclosure_status")!="NUMERIC":
                    continue
                detail=(r["rate_period"],r["rate_unit"],r["tier_raw"])
            else:
                if r.get("disclosure_status")!="NUMERIC" or not r.get("frequency_raw") or not r.get("fee_schedule_raw"):
                    continue
                detail=(r["frequency_raw"],r["fee_schedule_raw"])
            # Exact descriptors prevent implicit product/period/promotion conversions.
            group=(service,currency,"PRODUCT",str(effective),str(expiry),conditions,*detail)
            groups[group][r["bank_id"]].append((value,r))
        usable=[]
        for group,banks in groups.items():
            coherent={bank:items for bank,items in banks.items() if len({v for v,_ in items})==1}
            normalized=financial_normalize({bank:items[0][0] for bank,items in coherent.items()},key=="savings_rate")
            if normalized:
                usable.append((group,coherent,normalized))
        if not usable:
            continue
        largest=max(len(g[2]) for g in usable)
        selected=[g for g in usable if len(g[2])==largest]
        if len(selected)!=1:
            continue
        group,banks,normalized=selected[0]
        output[key]={bank:dict(value=value,records=[r for _,r in banks[bank]],group=group) for bank,value in normalized.items()}
    return output


def evaluate_criterion(criterion,bank,inputs,financial,today):
    if inputs.get('academic_demo') is True:
        from academic_data import assess
        return assess(criterion,bank,inputs)
    kind=criterion["kind"]
    records=[]
    value=None
    reason="Eligible comparable evidence is unavailable."
    if kind=="unsupported":
        reason="This saved preference has no supported canonical assessment."
    elif kind=="service":
        code=criterion["service"]
        services=[r for r in inputs["services"] if r.get("bank_id")==bank and r.get("service_id")==code
                  and evidence_valid(r,"SERVICE_AVAILABILITY",today)]
        products=[r for r in inputs["products"] if r.get("bank_id")==bank and r.get("service_id")==code
                  and evidence_valid(r,"PRODUCT_TERMS",today)]
        claims={r.get("availability") for r in services}
        if ("Available" in claims and "Not Available" in claims) or ("Not Available" in claims and products):
            reason="Conflicting eligible availability claims prevent assessment."
        elif claims=={"Not Available"}:
            value=Decimal(0)
            records=services
            reason="The selected service is confirmed unavailable."
        elif "Available" in claims or products:
            value=Decimal(1)
            records=services+products
            reason="Eligible service availability or a released product supports this selected category."
    elif kind=="financial":
        assessed=financial.get(criterion["key"],{}).get(bank)
        if assessed:
            value=assessed["value"]
            records=assessed["records"]
            reason="This is a relative comparison of comparable financial disclosures across at least two eligible banks. A zero identifies the lower relative position in that comparison group."
    elif kind=="performance":
        # Future verified-measurement adapter. The current database supplies no such rows.
        dimension=criterion["dimension"]
        metrics=[r for r in inputs.get("satisfaction",[]) if r.get("bank_id")==bank
                 and r.get("dimension")==dimension and r.get("comparable") is True
                 and r.get("instrument") and r.get("population")
                 and evidence_valid(r,"MEASUREMENT_"+dimension.upper(),today)]
        signatures={(r.get("instrument"),r.get("population"),str(r.get("scale_min")),str(r.get("scale_max"))) for r in inputs.get("satisfaction",[])
                    if r.get("dimension")==dimension and evidence_valid(r,"MEASUREMENT_"+dimension.upper(),today)}
        if len(signatures)>1:
            metrics=[]
        values=[]
        for r in metrics:
            low,high,observed=number(r.get("scale_min")),number(r.get("scale_max")),number(r.get("value"))
            if None not in (low,high,observed) and high>low and low<=observed<=high:
                values.append(((observed-low)/(high-low),r))
        if values and len({v for v,_ in values})==1:
            value=values[0][0]
            records=[r for _,r in values]
            reason="A verified comparable performance measurement supports this criterion."
        elif values:
            reason="Conflicting measurements prevent assessment."
    elif kind=="access":
        if criterion["channel"]=="branches":
            records=[r for r in inputs["branches"] if r.get("bank_id")==bank
                     and evidence_valid(r,"CURRENT_BRANCH_OPERATION",today)
                     and number(r.get("latitude")) is not None and -90<=number(r["latitude"])<=90
                     and number(r.get("longitude")) is not None and -180<=number(r["longitude"])<=180]
            if records:
                value=Decimal(1)
                reason="A confirmed physical branch exists. Proximity is unassessed."
        else:
            reason="Channel-specific evidence or voluntary location needed for this preference is unavailable."
    state="unsupported" if kind=="unsupported" else "unknown"
    if value is not None:
        state="matched" if value==1 else "confirmed_not_matched" if value==0 else "partially_matched"
    if kind=="financial" and value==0:
        state="relative_low"
    return dict(**criterion,state=state,value=value,reason=reason,evidence=[reference(r) for r in records])


def score_candidate(criteria,config=DEFAULT):
    for c in criteria:
        if number(c["weight"]) is None or number(c["weight"])<=0:
            raise ValueError("Criterion weights must be finite and positive")
        if c["value"] is not None and (number(c["value"]) is None or not 0<=number(c["value"])<=1):
            raise ValueError("Criterion match must be between zero and one")
    applicable=sum(Decimal(str(c["weight"])) for c in criteria if c["weight"] is not None)
    assessed=[c for c in criteria if c["value"] is not None and c["weight"] is not None]
    weight=sum(Decimal(str(c["weight"])) for c in assessed)
    coverage=100*weight/applicable if applicable else Decimal(0)
    score=100*sum(Decimal(str(c["weight"]))*Decimal(str(c["value"])) for c in assessed)/weight if weight else None
    relevant=any(c["kind"] in ("service","financial","access") and c["value"] is not None and c["value"]>0 for c in assessed)
    valid_weights=all(number(c["weight"]) is not None and number(c["weight"])>0 for c in criteria)
    qualified=(score is not None and valid_weights and coverage>=Decimal(str(config.minimum_coverage))
               and len(assessed)>=config.minimum_assessable_criteria and relevant and score>config.minimum_match)
    return dict(score=score,coverage=coverage,supported_count=len(assessed),qualified=qualified)


def rank_candidates(candidates):
    ordered=sorted(candidates,key=lambda r:(-r["score"],-r["coverage"],-r["supported_count"],r["bank_id"]))
    previous=None
    rank=0
    for position,row in enumerate(ordered,1):
        signature=(row["score"],row["coverage"],row["supported_count"])
        if signature!=previous:
            rank=position
        row["rank"]=rank
        row["tied"]=sum((r["score"],r["coverage"],r["supported_count"])==signature for r in ordered)>1
        previous=signature
    return ordered


def evaluate(inputs,config=DEFAULT,today=None):
    today=today or date.today()
    preferences=inputs.get("preferences")
    result=dict(state="insufficient_evidence",results=[],evaluated=[],notes=[],criteria=[],
                configuration=config.version,threshold=config.minimum_coverage,eligible_banks=0,preferences=preferences)
    if not preferences:
        result["state"]="guest"
        return result
    if not preferences.get("completed"):
        result["state"]="incomplete_onboarding"
        return result
    if not preferences.get("updated_at"):
        result["state"]="missing_preferences"
        return result
    criteria,notes=criterion_registry(preferences,inputs.get("taxonomy",{}))
    result.update(criteria=criteria,notes=notes)
    if any(c["weight"] is None or number(c["weight"]) is None or not 1<=number(c["weight"])<=5 for c in criteria):
        result["state"]="incomplete_onboarding"
        result["notes"].append("A saved importance weight is missing or invalid. Update the questionnaire.")
        return result
    if not inputs.get("complete"):
        result["notes"].append("Complete evidence retrieval could not be established.")
        return result
    counts=Counter(r["bank_id"] for r in inputs["banks"])
    banks={r["bank_id"]:r for r in inputs["banks"] if counts[r["bank_id"]]==1
           and (evidence_valid(r,"CURRENT_BANK_OPERATION",today) or
                inputs.get('academic_demo') is True and r.get('data_origin')=='SOURCE_REPORTED_BANK_IDENTITY')}
    if inputs.get('academic_demo') is True:
        result['notes'].append('Academic demonstration: synthetic CS09 satisfaction and source-supported bank information; not a verified financial recommendation.')
    result["eligible_banks"]=len(banks)
    if not banks:
        result["state"]="no_eligible_banks"
        return result
    if not any(c["kind"] not in ("unsupported","performance","unknown") for c in criteria):
        result["state"]="unsupported_preferences"
        return result
    financial=financial_matches(inputs,banks,criteria,today)
    for bank,identity in banks.items():
        assessed=[evaluate_criterion(c,bank,inputs,financial,today) for c in criteria]
        scores=score_candidate(assessed,config)
        row=dict(bank_id=bank,name=identity["official_name"],criteria=assessed,
                 current_bank=bank in preferences["answers"].get("current_banks",[]),
                 configuration=config.version,operation_evidence=reference(identity),**scores)
        result["evaluated"].append(row)
    result["results"]=rank_candidates([r for r in result["evaluated"] if r["qualified"]])
    if result["results"]:
        result["state"]="available"
    elif any(r["coverage"]>=config.minimum_coverage and r["supported_count"]>=config.minimum_assessable_criteria for r in result["evaluated"]):
        result["state"]="no_matching_candidates"
    return result


def recommend(conn,user_id,preferences=None,config=DEFAULT):
    if user_id is None:
        return evaluate({},config)
    from module_data import recommendation_inputs
    from mysql.connector import Error
    from onboarding import CatalogUnavailable
    try:
        return evaluate(recommendation_inputs(conn,user_id,preferences),config)
    except (Error,CatalogUnavailable,RuntimeError):
        result=evaluate({},config)
        result["state"]="database_unavailable"
        return result

