"""Map approved cleaned rows to Phase 3 tables. All source text stays in the envelope."""
from decimal import Decimal, InvalidOperation
from environment import require

# Order follows the actual parent keys. Each typed child follows its own envelope.
ROUTES = {
    "service_taxonomy": ("CONTROLLED","service_categories"),
    "service_aliases": ("CONTROLLED","service_aliases"),
    "bank_master": ("BANK","stage_bank_evidence"),
    "pangasinan_geographic_coverage": ("PRESENCE","stage_presence"),
    "bank_classification": ("BANK","stage_bank_evidence"),
    "bank_official_profiles": ("BANK","stage_bank_evidence"),
    "operating_license_verification": ("BANK","stage_bank_evidence"),
    "digital_bank_coverage": ("BANK","stage_bank_evidence"),
    "bank_id_crosswalk": ("MAPPING","legacy_bank_crosswalk"),
    "branch_presence_matrix": ("PRESENCE","stage_presence"),
    "branch_candidates": ("BRANCH","stage_branch_candidates"),
    "bank_service_evidence": ("SERVICE","stage_service_evidence"),
    "product_catalog": ("PRODUCT","stage_products"),
    "loan_product_details": ("PRODUCT","stage_products"),
    "product_mapping_crosswalk": ("MAPPING","product_mapping_decisions"),
    "interest_rates": ("RATE","stage_rates"),
    "fees_and_balances": ("FEE","stage_fees"),
    "onboarding_option_mappings": ("MAPPING","onboarding_option_mappings"),
    "BSP_Secondary_Data": ("OTHER","stage_records"),
    "Synthetic_Responses": ("DEMO","demo_responses"),
    "Synthetic_Metrics": ("DEMO","demo_metrics"),
    "Synthetic_Reviews": ("DEMO","demo_reviews"),
}
OVERLAPS = {
    "service_availability":"539 normalized service claims from 49 wide rows",
    "loan_types":"882 normalized service claims from 49 wide rows",
    "pangasinan_lgu_matrix":"Canonical bank/LGU counts in branch_presence_matrix",
    "locality_evidence":"Canonical bank/LGU counts in branch_presence_matrix",
    "pangasinan_lgu_summary":"Locality totals in pangasinan_geographic_coverage",
    "bank_coverage":"Derived summary of bank master, geography and financial inventories",
}
PRODUCT_STATUS = {"UNRESOLVED":"UNRESOLVED","EXISTING_MAPPING_VALID":"EXISTING_VALID",
                  "EXISTING_ID_PRESERVED":"EXISTING_VALID"}
SCOPE = {"PRODUCT":"PRODUCT","NAMED_OFFERING_NOT_IN_CATALOG":"UNRESOLVED",
         "UNSPECIFIED_BANK_DISCLOSURE":"BANK","SERVICE":"SERVICE"}


def option_status(row):
    return {"PRESERVED_UNSUPPORTED":"UNSUPPORTED","UNRESOLVED":"UNRESOLVED",
            "EXACT":"RESOLVED","EXACT_ALIAS":"RESOLVED","EXACT_CONTROLLED_VALUE":"RESOLVED",
            "EXACT_UNIQUE_IDENTITY":"RESOLVED"}[row["mapping_status"]]


def mapping_status(name,r):
    if name in ("interest_rates","fees_and_balances","product_mapping_crosswalk"):
        return PRODUCT_STATUS[r.get("product_mapping_status") or r["mapping_status"]]
    if name=="bank_id_crosswalk":
        return "EXACT_MATCH" if r["canonical_bank_id"] else "UNRESOLVED"
    if name=="onboarding_option_mappings":
        status=option_status(r)
        return "EXACT_MATCH" if status=="RESOLVED" else status
    if name in ("product_catalog","bank_service_evidence"):
        return "EXACT_MATCH" if r["service_id"] else "UNSUPPORTED"
    return "NOT_APPLICABLE"


def disclosure(raw, numbers):
    value=raw.strip().lower()
    if not value:
        return "MISSING"
    if "not publish" in value or "not publicly disclosed" in value:
        return "UNDISCLOSED"
    if value in ("unknown","not stated","not yet collected"):
        return "UNKNOWN"
    if value in ("n/a","not applicable"):
        return "NOT_APPLICABLE"
    try:
        Decimal(value.rstrip("%"))
        return "NUMERIC"
    except InvalidOperation:
        return "CONDITIONAL" if any(numbers) or value else "UNKNOWN"


def financial(name,r):
    get=lambda k:r.get(k) or None
    data=dict(bank_id=r["bank_id"],product_id=get("canonical_product_id"),service_id=get("service_id"),
              scope_type=SCOPE[r["scope_type"]], product_mapping_status=mapping_status(name,r),
              currency=get("currency_normalized"),effective_date=get("effective_date_iso"))
    if name=="interest_rates":
        annual=get("annual_interest_rate_numeric")
        data.update(rate_id=r["unique_rate_id"],published_rate_raw=get("published_interest_rate"),
                    rate_period=r["rate_period_standardized"],rate_unit=r["rate_numeric_unit"],
                    annual_rate=annual if r["rate_period_standardized"]=="ANNUAL" else None,
                    minimum_rate=get("minimum_interest_rate_numeric"),maximum_rate=get("maximum_interest_rate_numeric"),
                    minimum_deposit=get("minimum_deposit_amount_numeric"),rate_type_raw=get("rate_type"),
                    expiration_date=get("expiration_date_iso"),conditions_raw=get("disclosure_notes"),
                    tier_raw=get("term_balance_tier"),disclosure_status=disclosure(r["published_interest_rate"],[annual]))
    else:
        state=r["fee_amount_schedule_value_state"]
        data.update(fee_id=r["unique_fee_id"],fee_schedule_raw=get("fee_amount_schedule"),
                    fee_category_raw=get("fee_category"),fee_amount=get("fee_amount_schedule_numeric"),
                    maintaining_balance=get("maintaining_balance_numeric"),initial_deposit=get("minimum_opening_deposit_numeric"),
                    balance_to_earn_interest=get("minimum_balance_to_earn_interest_numeric"),
                    frequency_raw=get("charging_frequency"),conditions_raw=get("fee_conditions"),
                    disclosure_status="CONDITIONAL" if state=="TEXT_OR_CONDITIONAL" else state)
    return data


def typed(write,name,r,stage,ctx):
    """write(table, **columns) accepts internal table/column constants only."""
    table=ROUTES[name][1]
    bank=r.get("bank_id")
    get=lambda k:r.get(k) or None
    data={"stage_id":stage}
    if name=="BSP_Secondary_Data":
        return
    if name=="bank_master":
        write("bank_identities",bank_id=bank,official_name=r["standardized_official_name"],
              legal_name=get("registered_legal_bank_name"),bank_classification=get("standardized_classification"),
              stage_id=stage)
    if table=="stage_bank_evidence":
        data.update(bank_id=bank,proposed_bank_id=bank,raw_official_name=get("official_bank_name"),
                    source_operating_status=get("operating_status") or get("bsp_licensing_operating_status") or get("licensing_status"),
                    source_classification=get("standardized_classification") or get("verified_primary_bsp_classification")
                    or get("bank_type") or get("bsp_classification") or get("bsp_digital_bank_classification"))
    elif name=="bank_id_crosswalk":
        status="RESOLVED" if r["canonical_bank_id"] else "UNRESOLVED"
        data.update(bank_id=get("canonical_bank_id"),mapping_status=status,mapping_basis=r["mapping_basis"])
        write("bank_aliases",normalized_alias=r["legacy_bank_id"],alias_value=r["legacy_bank_name"],**data)
        data.update(legacy_bank_id=r["legacy_bank_id"],legacy_bank_name=r["legacy_bank_name"])
    elif table=="stage_presence":
        if name=="pangasinan_geographic_coverage":
            locality=r["city_municipality"]
            write("localities",lgu_id=r["lgu_id"],locality_name=locality,locality_type=r["lgu_type"].upper())
            data.update(lgu_id=r["lgu_id"],reported_count=r["source_reported_branches"],
                        verified_count=r["verified_physical_branches"])
        else:
            locality=r["city_or_municipality"]
            data.update(bank_id=r["master_bank_id"],lgu_id=ctx["localities"][locality],
                        reported_count=r["reported_branches_source"],verified_count=r["number_of_verified_branches"])
        data.update(raw_locality=locality,presence_status_raw=r["branch_presence_status"])
    elif name=="branch_candidates":
        ev=get("evidence_id")
        data.update(candidate_id=r["candidate_id"],bank_id=bank,lgu_id=get("lgu_id"),branch_name=get("standardized_branch_name"),
                    street_address=get("standardized_address"),latitude=get("latitude"),longitude=get("longitude"),
                    opening_hours_raw=get("operating_days_hours"),locator_status="CORROBORATED" if ev=="EV-004" else "UNKNOWN",
                    locator_evidence_id=ctx["evidence"].get(ev) if ev=="EV-004" else None,
                    closure_evidence_id=ctx["evidence"].get(ev) if ev=="EV-005" else None,
                    historical_closure_date="2025-11-10" if ev=="EV-005" else None,
                    facility_type="AGRI_HUB" if r["facility_type"]=="AGRI_HUB_SOURCE_CLAIM" else "UNKNOWN")
    elif name=="bank_service_evidence":
        data.update(bank_id=bank,service_id=get("service_id"),raw_service_category=r["source_service_category"],
                    availability=r["availability"],availability_basis=r["availability_basis"],raw_availability=get("raw_availability"))
    elif table=="stage_products":
        data.update(product_id=get("canonical_product_id"),bank_id=bank,service_id=get("service_id"),
                    product_name=get("standardized_product_name") or r["official_loan_product_name"],
                    raw_category=get("product_category") or get("loan_category"),product_status_raw=get("product_status"))
    elif name=="product_mapping_crosswalk":
        kind,record,source=ctx["products"][r["source_file"],r["source_row"]]
        require(source["bank_id"]==bank and source["canonical_product_id"]==r["canonical_product_id"],"Crosswalk ownership mismatch")
        data.update(source_record_kind=kind,source_record_id=record,original_product_id_raw=get("source_product_id"),
                    bank_id=bank,product_id=get("canonical_product_id"),scope_type=SCOPE[source.get("scope_type","PRODUCT")],
                    mapping_status=mapping_status(name,r),decision_basis=r["evidence"])
    elif name in ("interest_rates","fees_and_balances"):
        data.update(financial(name,r))
    elif name=="onboarding_option_mappings":
        q=r["question"]
        kind={"Q1":"CLIENT","Q2":"BANK","Q3":"SERVICE","Q4":"PREFERENCE","Q8":"ACCESS"}.get(q,"IMPORTANCE")
        target=get("canonical_identifier") if option_status(r)=="RESOLVED" else None
        data.update(question_code=q,original_value=r["original_option_value"],mapping_status=option_status(r),
                    target_kind=kind,bank_id=target if kind=="BANK" else None,service_id=target if kind=="SERVICE" else None,
                    canonical_value=target if kind not in ("BANK","SERVICE") else None,
                    importance_weight=int(r["original_option_value"]) if kind=="IMPORTANCE" else None,
                    support_notes=r["mapping_basis"]+" | "+r["dataset_support"])
    else:
        raise ValueError("Missing route "+name)
    write(table,**data)

