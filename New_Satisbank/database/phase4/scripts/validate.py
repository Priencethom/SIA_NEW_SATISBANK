"""Reconcile actual database facts, joined lineage and preserved source payloads."""
import json
from collections import Counter
from environment import BASE,APP,PROTECTED,counts,fingerprint,query,scalar,schema_hashes,sha,require
from mapping import ROUTES

def checks(conn,base,entries,inputs):
    sizes=counts(conn)
    result={}
    def equal(label,actual,expected):
        result[label]={"passed":actual==expected,"actual":actual,"expected":expected}
    def count(label,sql,expected):
        equal(label,scalar(conn,"SELECT COUNT(*) FROM "+sql),expected)
    equal("Schema and view definitions",schema_hashes(conn)==base["schema"],True)
    equal("Original user, preference and migration records",fingerprint(conn,PROTECTED)==base["protected"],True)
    equal("Dataset, frontend and Phase 3 checksums",all(sha(APP/p)==h for p,h in base["file_checksums"].items()),True)
    for e in entries:
        path=e["path"]
        name=e["name"]
        active=name in ROUTES and e["readiness_status"] not in ("QUARANTINED","REFERENCE ONLY")
        accepted=query(conn,"SELECT records_accepted FROM sb_import_batches WHERE dataset_id=%s AND batch_status='SUCCEEDED'",(path,))
        equal("Batch "+path,accepted,[(int(e["records"]),)] if active else [])
        if not active:
            continue
        rows=inputs[name]
        entity,table=ROUTES[name]
        if entity!="CONTROLLED":
            dest="sb_"+table if entity=="DEMO" else "sb_stage_records"
            saved=query(conn,"SELECT r.source_row,r.source_sha256,r.raw_payload FROM "+dest+
                        " r JOIN sb_source_files f ON r.source_file_id=f.source_file_id AND r.source_sha256=f.source_sha256 AND r.source_file=f.source_file JOIN sb_import_batches b ON b.batch_id=r.batch_id AND b.dataset_id=r.source_file WHERE r.source_file=%s ORDER BY r.source_row",(path,))
            equal("Payload and lineage "+name,len(saved)==len(rows) and all(i==j and h==e["sha256"] and json.loads(payload)==r
                  for j,((i,h,payload),r) in enumerate(zip(saved,rows),2)),True)
            if entity not in ("DEMO","OTHER"):
                equal("Typed children "+name,scalar(conn,"SELECT COUNT(*) FROM sb_"+table+
                      " t JOIN sb_stage_records r USING(stage_id) WHERE r.dataset_id=%s",(path,)),len(rows))
    for t,n in dict(dataset_registry=57,source_evidence=13,service_categories=17,service_aliases=42,bank_identities=49,
                    bank_aliases=44,legacy_bank_crosswalk=44,localities=48,stage_branch_candidates=207,stage_service_evidence=1421,
                    stage_products=116,product_mapping_decisions=505,stage_rates=362,stage_fees=96,onboarding_option_mappings=127,
                    demo_responses=150,demo_metrics=150,demo_reviews=130,secondary_indicators=0).items():
        equal("Table sb_"+t,sizes["sb_"+t],n)
    for n,v in sizes.items():
        if n.startswith("sb_operational_") or base["objects"][n]=="VIEW":
            equal("Release "+n,v,0)
    for label,sql,n in [
        ("Unknown bank operation","sb_bank_identities WHERE current_operating_status='UNKNOWN'",49),
        ("Unlocated branches","sb_stage_branch_candidates WHERE latitude IS NULL AND longitude IS NULL AND current_operating_status='UNKNOWN' AND coordinate_status='MISSING'",207),
        ("EastWest listing only","sb_stage_branch_candidates WHERE bank_id='SB-016' AND locator_status='CORROBORATED' AND locator_evidence_id IS NOT NULL",8),
        ("BDO dated notice only","sb_stage_branch_candidates WHERE bank_id='SB-006' AND historical_closure_date='2025-11-10' AND closure_evidence_id IS NOT NULL",15),
        ("Unresolved legacy IDs","sb_legacy_bank_crosswalk WHERE mapping_status='UNRESOLVED' AND bank_id IS NULL",5),
        ("Unsupported Q3","sb_onboarding_option_mappings WHERE question_code='Q3' AND mapping_status='UNSUPPORTED' AND service_id IS NULL",30),
        ("Importance weights","sb_onboarding_option_mappings WHERE question_code IN ('Q5','Q6','Q7') AND importance_weight=CAST(original_value AS UNSIGNED) AND importance_weight BETWEEN 1 AND 5",15),
        ("Undisclosed fees numeric NULL","sb_stage_fees WHERE disclosure_status='UNDISCLOSED' AND fee_amount IS NULL",71),
        ("Secondary staging","sb_stage_records WHERE data_class='SECONDARY' AND verification_status='UNVERIFIED'",10),
        ("No verified banking claims","sb_stage_records WHERE verification_status='VERIFIED'",0),
        ("No verified source records","sb_source_evidence WHERE verification_status='VERIFIED'",0),
        ("No excluded batches","sb_import_batches WHERE readiness_status IN ('REFERENCE ONLY','QUARANTINED')",0),
        ("No demo payload in staging","sb_stage_records WHERE source_file LIKE '%customer_satisfaction%'",0),
        ("Synthetic metric ownership","sb_demo_metrics m JOIN sb_demo_responses r USING(respondent_id)",150),
        ("Canonical presence pairs","(SELECT bank_id,lgu_id FROM sb_stage_presence WHERE bank_id IS NOT NULL GROUP BY bank_id,lgu_id) pairs",184),
    ]:
        count(label,sql,n)
    unresolved={"family-savings-bank","bank-of-pangasinan","pr-bank","rural-bank-of-pangasinan","rural-bank-of-san-fabian"}
    equal("Unresolved legacy values",{r[0] for r in query(conn,"SELECT legacy_bank_id FROM sb_legacy_bank_crosswalk WHERE bank_id IS NULL")}==unresolved,True)
    for table,expected in [("rates",27),("fees",32)]:
        count("Product ownership "+table,"sb_stage_"+table+" f JOIN sb_stage_products p ON p.product_id=f.product_id AND p.bank_id=f.bank_id",expected)
        count("Unresolved "+table,"sb_stage_"+table+" WHERE product_id IS NULL AND product_mapping_status='UNRESOLVED'",sizes["sb_stage_"+table]-expected)
    for name,table,key,fields in [
        ("fees_and_balances","fees","fee_id",{"fee_amount":"fee_amount_schedule_numeric","maintaining_balance":"maintaining_balance_numeric","initial_deposit":"minimum_opening_deposit_numeric","balance_to_earn_interest":"minimum_balance_to_earn_interest_numeric"}),
        ("interest_rates","rates","rate_id",{"annual_rate":"annual_interest_rate_numeric","minimum_rate":"minimum_interest_rate_numeric","maximum_rate":"maximum_interest_rate_numeric","minimum_deposit":"minimum_deposit_amount_numeric"})]:
        from decimal import Decimal
        actual=query(conn,"SELECT "+key+","+ ",".join(fields)+" FROM sb_stage_"+table)
        expected={r["unique_"+key]:tuple(Decimal(r[k]) if r[k] else None for k in fields.values()) for r in inputs[name]}
        equal("Numeric values including NULL and zero "+name,all(tuple(row[1:])==expected[row[0]] for row in actual),True)
    for state in ("Available","Not Available","Unknown","Unverified"):
        equal("Availability "+state,scalar(conn,"SELECT COUNT(*) FROM sb_stage_service_evidence WHERE availability=%s",(state,)),
              sum(r["availability"]==state for r in inputs["bank_service_evidence"]))
    return result

