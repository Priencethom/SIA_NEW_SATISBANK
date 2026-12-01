"""Shared reads apply release-view eligibility and preserve missing values."""
import json
import math
from academic_data import enabled as academic_demo
from urllib.parse import urlsplit
from onboarding import get_user_preferences


def rows(conn,sql,args=()):
    with conn.cursor(dictionary=True) as cur:
        cur.execute(sql,args)
        return cur.fetchall()


def bank_identities(conn):
    return rows(conn,"SELECT bank_id,official_name FROM sb_bank_identities ORDER BY official_name,bank_id")


def service_categories(conn):
    return rows(conn,"SELECT service_id,service_name FROM sb_service_categories ORDER BY service_name")


def eligible_rows(conn,view,bank=None,service=None):
    # View names are internal constants, never request input.
    allowed={"sb_public_services","sb_public_products","sb_public_rates","sb_public_fees"}
    if view not in allowed:
        raise ValueError("Unknown release view")
    where=[]
    values=[]
    for column,value in [("bank_id",bank),("service_id",service)]:
        if value:
            where.append("r."+column+"=%s")
            values.append(value)
    sql=("SELECT r.*,c.service_name,e.source_url FROM "+view+" r JOIN sb_source_evidence e ON e.evidence_id=r.evidence_id LEFT JOIN sb_service_categories c ON c.service_id=r.service_id"+
         (" WHERE "+" AND ".join(where) if where else "")+" ORDER BY r.bank_id LIMIT 200")
    return rows(conn,sql,tuple(values))


def eligible_services(conn,bank=None,service=None):
    if academic_demo():
        from academic_data import services
        return services(conn,bank,service)
    return eligible_rows(conn,"sb_public_services",bank,service)


def products(conn,bank=None,service=None):
    if academic_demo():
        from academic_data import published_products
        return published_products(conn,bank,service)
    return eligible_rows(conn,"sb_public_products",bank,service)


def interest_rates(conn,bank=None,service=None):
    if academic_demo():
        from academic_data import published_rates
        return published_rates(conn,bank,service)
    return eligible_rows(conn,"sb_public_rates",bank,service)


def fees(conn,bank=None,service=None):
    return eligible_rows(conn,"sb_public_fees",bank,service)


def safe_url(value):
    if not isinstance(value,str):
        return None
    try:
        parsed=urlsplit(value)
        hostname=parsed.hostname
    except ValueError:
        return None
    return value if parsed.scheme in ("https","http") and hostname and not parsed.username else None


def bank_profile(conn,bank):
    if academic_demo():
        from academic_data import profiles
        item=profiles(conn).get(bank)
        if item:return dict(identity=None,details={'description':item.get('description'),'website':safe_url(item.get('website_url')),'source':safe_url(item.get('profile_source_url')),'contact':item.get('contact'),'reported_status':item.get('status_label'),'source_date':item.get('evidence_date'),'data_status':'Source-reported bank information; not a current operating-status certification'})
    released=rows(conn,"SELECT * FROM sb_public_banks WHERE bank_id=%s",(bank,))
    profile=rows(conn,"""SELECT p.profile_json,e.source_url,e.verified_on FROM sb_operational_profiles p
        JOIN sb_public_banks b ON b.bank_id=p.bank_id
        JOIN sb_source_evidence e ON e.evidence_id=p.evidence_id AND e.subject_bank_id=p.bank_id
        WHERE p.bank_id=%s AND e.evidence_scope='PROFILE_INFORMATION' AND e.verification_status='VERIFIED'
        AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE()""",(bank,))
    details={}
    if profile:
        source=json.loads(profile[0]["profile_json"])
        details={"description":source.get("bank_description") or source.get("description"),
                 "website":safe_url(source.get("official_website")),"source":safe_url(profile[0]["source_url"])}
    return dict(identity=released[0] if released else None,details=details)


def satisfaction(conn,bank=None):
    if academic_demo():
        from academic_data import measurements
        return [r for r in measurements(conn) if not bank or r['bank_id']==bank]
    # The approved schema has no eligible customer-research fact table.
    return []


def secondary_indicators(conn,year=None):
    from academic_data import secondary
    current=secondary(conn,year)
    if current:return current
    return rows(conn,"""SELECT s.indicator,s.observation_year,s.value_numeric,s.value_raw,s.unit,s.geography,e.source_url
        FROM sb_secondary_indicators s JOIN sb_source_evidence e ON e.evidence_id=s.evidence_id
        WHERE e.evidence_scope='SECONDARY_INDICATOR' AND e.verification_status='VERIFIED'
        AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE()"""+
        (" AND s.observation_year=%s" if year else "")+" ORDER BY s.observation_year LIMIT 200",(year,) if year else ())


def confirmed_locations(conn,bank=None,locality=None):
    if academic_demo():
        from academic_data import branch_directory
        return [dict(r,lgu_id=r['locality_id'],locality_name=r['locality'],street_address=r['address']) for r in branch_directory(conn) if (not bank or r['bank_id']==bank) and (not locality or r['locality_id']==locality)]
    filters=[]
    args=[]
    for key,value in [("bank_id",bank),("lgu_id",locality)]:
        if value:
            filters.append("m."+key+"=%s")
            args.append(value)
    data=rows(conn,"""SELECT m.*,b.official_name,l.locality_name FROM sb_confirmed_map_locations m
        JOIN sb_bank_identities b USING(bank_id) JOIN sb_localities l USING(lgu_id)"""+
        (" WHERE "+" AND ".join(filters) if filters else "")+" ORDER BY m.branch_name LIMIT 200",tuple(args))
    return [r for r in data if r["latitude"] is not None and r["longitude"] is not None
            and math.isfinite(float(r["latitude"])) and math.isfinite(float(r["longitude"]))
            and -90<=float(r["latitude"])<=90 and -180<=float(r["longitude"])<=180]


def saved_banks(conn,user):
    return rows(conn,"""SELECT s.bank_id,b.official_name,s.created_at,UNIX_TIMESTAMP(s.created_at) AS saved_epoch FROM sb_saved_banks s
        LEFT JOIN sb_bank_identities b USING(bank_id) WHERE s.user_id=%s ORDER BY s.created_at DESC,s.bank_id""",(user,))


def change_saved_bank(conn,user,bank,remove=False):
    with conn.cursor() as cur:
        if remove:
            cur.execute("DELETE FROM sb_saved_banks WHERE user_id=%s AND bank_id=%s",(user,bank))
        else:
            cur.execute("""INSERT INTO sb_saved_banks(user_id,bank_id) VALUES(%s,%s)
                ON DUPLICATE KEY UPDATE bank_id=VALUES(bank_id)""",(user,bank))
    conn.commit()


def user_preferences(conn,user):
    return get_user_preferences(conn,user)


RECOMMENDATION_KEYS = {
    "sb_public_banks": ("bank_id",),
    "sb_public_services": ("bank_id","service_id"),
    "sb_public_products": ("product_id",),
    "sb_public_rates": ("rate_id",),
    "sb_public_fees": ("fee_id",),
    "sb_confirmed_map_locations": ("branch_id",),
}


def recommendation_rows(conn,view,batch_size=200):
    """Keyset batches run inside the caller's consistent read snapshot."""
    if academic_demo():
        from academic_data import banks,published_products,services,branch_directory
        adapters={'sb_public_banks':banks,'sb_public_products':published_products,'sb_public_services':services,'sb_confirmed_map_locations':branch_directory}
        if view in adapters:return adapters[view](conn)
    if view not in RECOMMENDATION_KEYS or not 1<=batch_size<=1000:
        raise ValueError("Unapproved recommendation retrieval")
    keys=RECOMMENDATION_KEYS[view]
    result=[]
    last=None
    while True:
        args=[]
        predicates=[]
        if last is not None:
            columns="("+",".join("r."+k for k in keys)+")"
            predicates.append(columns+">("+",".join(["%s"]*len(keys))+")")
            args.extend(last)
        joins=""
        fields="r.*"
        if view=="sb_public_banks":
            joins=" JOIN sb_operational_banks o ON o.bank_id=r.bank_id JOIN sb_source_evidence e ON e.evidence_id=o.evidence_id"
            fields+=",o.verified_on,o.valid_until,o.evidence_id,e.source_url,e.evidence_scope,e.verification_status AS evidence_status"
        elif view=="sb_confirmed_map_locations":
            joins=" JOIN sb_operational_branches o ON o.branch_id=r.branch_id JOIN sb_source_evidence e ON e.evidence_id=o.evidence_id"
            fields+=",o.verified_on,o.valid_until,o.evidence_id,e.source_url,e.evidence_scope,e.verification_status AS evidence_status"
        else:
            joins=" JOIN sb_source_evidence e ON e.evidence_id=r.evidence_id"
            fields+=",e.source_url"
        args.append(batch_size)
        page=rows(conn,"SELECT "+fields+" FROM "+view+" r"+joins+
                  (" WHERE "+" AND ".join(predicates) if predicates else "")+
                  " ORDER BY "+",".join("r."+k for k in keys)+" LIMIT %s",tuple(args))
        if not page:
            break
        current=[tuple(row[k] for k in keys) for row in page]
        if len(set(current))!=len(current) or current!=sorted(current) or (last is not None and current[0]<=last):
            raise RuntimeError("Incomplete or duplicated recommendation retrieval")
        result.extend(page)
        last=current[-1]
    return result


def recommendation_inputs(conn,user,preferences=None):
    isolation=rows(conn,"SELECT @@tx_isolation AS isolation_level")[0]["isolation_level"]
    if isolation.upper().replace("_","-")!="REPEATABLE-READ":
        raise RuntimeError("Consistent recommendation retrieval requires repeatable reads")
    preferences=preferences if preferences is not None else user_preferences(conn,user)
    dataset={name:recommendation_rows(conn,view) for name,view in [
        ("banks","sb_public_banks"),("services","sb_public_services"),("products","sb_public_products"),
        ("rates","sb_public_rates"),("fees","sb_public_fees"),("branches","sb_confirmed_map_locations")]}
    dataset.update(preferences=preferences,satisfaction=satisfaction(conn),complete=True,academic_demo=academic_demo(),
                   taxonomy={r["service_id"]:r["service_name"] for r in service_categories(conn)})
    return dataset

def display_evidence_valid(record,scope,today):
    from recommendation_engine import evidence_valid
    if evidence_valid(record,scope,today):return True
    return academic_demo() and record.get('data_origin') in ('SOURCE_REPORTED_BANK_IDENTITY','SUPPORTED_PUBLISHED_PRODUCT')


def demo_analytics(conn,bank=None,respondent=None,year=None,service=None):
    # No service-specific or dated respondent relationship exists in the demo cohort.
    if year or service:
        return dict(metrics=[],sentiment=[],distribution=[],notice="The synthetic cohort has no supported service or period linkage for this filter.")
    filters=["r.data_label='DEMO ONLY'","m.data_label='DEMO ONLY'","r.respondent_id LIKE 'CS09:%'"]
    args=[]
    if bank:
        filters.append("r.bank_id=%s")
        args.append(bank)
    if respondent:
        filters.append("JSON_UNQUOTE(JSON_EXTRACT(r.raw_payload,'$.client_status'))=%s")
        args.append(respondent)
    where=" WHERE "+" AND ".join(filters)
    metrics=rows(conn,"""SELECT COUNT(*) AS respondents,AVG(m.service_quality) AS service_quality,
        AVG(m.trust_security) AS trust_security,AVG(m.digital_banking) AS digital_banking,AVG(m.loyalty) AS loyalty
        FROM sb_demo_responses r JOIN sb_demo_metrics m USING(respondent_id)"""+where,tuple(args))
    distribution=rows(conn,"""SELECT JSON_UNQUOTE(JSON_EXTRACT(r.raw_payload,'$.client_status')) AS client_type,COUNT(*) AS respondents
        FROM sb_demo_responses r JOIN sb_demo_metrics m USING(respondent_id)"""+where+
        " GROUP BY client_type",tuple(args))
    sentiment=[]
    if not respondent:
        sentiment=rows(conn,"""SELECT JSON_UNQUOTE(JSON_EXTRACT(raw_payload,'$.sentiment')) AS sentiment,COUNT(*) AS reviews
            FROM sb_demo_reviews WHERE data_label='DEMO ONLY' AND review_id LIKE 'CS09:%'"""+
            (" AND bank_id=%s" if bank else "")+" GROUP BY sentiment",(bank,) if bank else ())
    return dict(metrics=metrics,sentiment=sentiment,distribution=distribution,
                notice="Review sentiment has no respondent-type relationship." if respondent else "")

