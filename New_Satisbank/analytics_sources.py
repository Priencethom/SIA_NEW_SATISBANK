"""Analytics retrieval boundaries. Genuine observation stores do not exist yet."""
from datetime import date
import json
from urllib.parse import urlsplit
import module_data as data

def survey(conn):
    # Existing satisfaction service supplies eligible bank-level aggregates only.
    # Never read onboarding accounts or quarantined observations as research.
    return dict(available=False,records=[],aggregates=[],supports_service=False,supports_year=False,
        reason="No approved genuine survey-observation store is available.")

def reviews(conn):
    return dict(available=False,records=[],supports_service=False,supports_year=False,
        reason="No approved genuine bank app review store is available.")

def bsp(conn,year=None):
    from academic_data import secondary
    current=secondary(conn,year)
    if current:return current
    records=data.rows(conn,"""SELECT s.indicator_id,s.publication,s.indicator,s.observation_year,
        s.value_numeric,s.value_raw,s.unit,s.geography,e.source_url,e.verified_on,e.valid_until
        FROM sb_secondary_indicators s JOIN sb_source_evidence e ON e.evidence_id=s.evidence_id
        WHERE e.evidence_scope='SECONDARY_INDICATOR' AND e.verification_status='VERIFIED'
        AND e.verified_on<=CURRENT_DATE() AND e.valid_until>=CURRENT_DATE()"""+
        (" AND s.observation_year=%s" if year else "")+" ORDER BY s.indicator,s.unit,s.geography,s.observation_year",
        (year,) if year else ())
    return [r for r in records if data.safe_url(r.get("source_url")) and
            (urlsplit(r["source_url"]).hostname.lower()=="bsp.gov.ph" or urlsplit(r["source_url"]).hostname.lower().endswith(".bsp.gov.ph"))]

def demo_survey(conn):
    from academic_data import responses
    records=[]
    for r in responses(conn):
        records.append(dict(source_id='CS09',respondent_id=r['_record_id'],bank_id=r['bank_id'],
            respondent_type=r['client_status'],ratings=r['_cs08_scores'],scale_min=1,scale_max=5,
            instrument='CS08-v1',population='CS09 synthetic cohort',period='2026-11-28 simulated cohort',
            observed_on=r['survey_simulation_date'],data_label='DEMO ONLY',comparable=bool(r['_cs08_eligible']),
            used_services=r['_canonical_used_services'],preferred_services=r['_canonical_preferred_services'],
            preference_details={k:v for k,v in r.items() if k.startswith('expected_') or k in ('preferred_accessibility','reason_for_choosing_a_bank')}))
    return dict(available=True,records=records,aggregates=[],supports_service=True,supports_year=True,reason='')

def demo_reviews(conn):
    from academic_data import reviews
    records=[dict(review_id=r['_record_id'],source_id='CS09',bank_id=r['bank_id'],rating=r['rating'],
        platform=r['platform'],review_date=None,sentiment=r['sentiment'],method=r['collection_method'],
        review_text=r['review_text'],scale_min=1,scale_max=5,data_label='DEMO ONLY',sentiment_verified=True) for r in reviews(conn)]
    return dict(available=True,records=records,supports_service=False,supports_year=False,reason='Simulated reviews have no verified publication dates or canonical service-specific scores.')
