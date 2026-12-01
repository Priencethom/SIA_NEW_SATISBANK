"""Analytics retrieval boundaries. Genuine observation stores do not exist yet."""
from datetime import date
import json
from urllib.parse import urlsplit
import module_data as data

def survey(conn):
    # Existing satisfaction service supplies eligible bank-level aggregates only.
    # Never read onboarding accounts or quarantined observations as research.
    return dict(available=False,records=[],aggregates=data.satisfaction(conn),supports_service=False,supports_year=False,
        reason="No approved genuine survey-observation store is available.")

def reviews(conn):
    return dict(available=False,records=[],supports_service=False,supports_year=False,
        reason="No approved genuine bank app review store is available.")

def bsp(conn,year=None):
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
    records=data.rows(conn,"""SELECT r.respondent_id,r.bank_id,
        JSON_UNQUOTE(JSON_EXTRACT(r.raw_payload,'$.client_status')) AS respondent_type,
        JSON_UNQUOTE(JSON_EXTRACT(r.raw_payload,'$.overall_satisfaction')) AS overall_satisfaction,
        m.service_quality,m.trust_security,m.digital_banking,m.loyalty
        FROM sb_demo_responses r JOIN sb_demo_metrics m USING(respondent_id)
        WHERE r.data_label='DEMO ONLY' AND m.data_label='DEMO ONLY'
        AND r.data_class='SYNTHETIC' AND m.data_class='SYNTHETIC' ORDER BY r.respondent_id""")
    result=[]
    for r in records:
        result.append(dict(source_id="imported-demo-survey",respondent_id=r["respondent_id"],bank_id=r["bank_id"],
            respondent_type=r["respondent_type"],ratings={k:r[k] for k in ("overall_satisfaction","service_quality","trust_security","digital_banking","loyalty")},
            scale_min=1,scale_max=5,instrument="Existing imported synthetic questionnaire",population="Synthetic cohort",
            period="Imported demonstration cohort; collection dates unsupported",data_label="DEMO ONLY",comparable=True))
    return dict(available=True,records=result,aggregates=[],supports_service=False,supports_year=False,
        reason="The synthetic cohort has no supported service or period linkage for this filter.")

def demo_reviews(conn):
    records=data.rows(conn,"""SELECT review_id,bank_id,rating,
        JSON_UNQUOTE(JSON_EXTRACT(raw_payload,'$.platform')) AS platform,
        JSON_UNQUOTE(JSON_EXTRACT(raw_payload,'$.review_date')) AS review_date,
        JSON_UNQUOTE(JSON_EXTRACT(raw_payload,'$.sentiment')) AS sentiment,
        JSON_UNQUOTE(JSON_EXTRACT(raw_payload,'$.method')) AS method
        FROM sb_demo_reviews WHERE data_label='DEMO ONLY' AND data_class='SYNTHETIC' ORDER BY review_id""")
    return dict(available=True,supports_service=False,supports_year=True,reason="",
        records=[dict(r,source_id="imported-demo-reviews",scale_min=1,scale_max=5,data_label="DEMO ONLY",sentiment_verified=True) for r in records])
