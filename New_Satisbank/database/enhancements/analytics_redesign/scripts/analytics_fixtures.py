"""Fictional in-memory research contracts. Never inserted into any database."""
from copy import deepcopy
from unittest.mock import patch
from contextlib import contextmanager
import analytics_sources

def evidence(kind):
    return dict(record_type=kind,data_class="VERIFIED_RESEARCH",research_release="APPROVED",
        consent_status="CONSENTED",evidence_status="VERIFIED",evidence_scope="OTHER",
        evidence_id="fictional-evidence",verified_on="2020-01-01",valid_until="2099-12-31",
        source_url="https://example.invalid/fictional-research",source_id="fictional-source")

def survey_rows():
    result=[]
    for i in range(1,10):
        respondent="Prospective" if i==6 else "Unknown" if i==7 else "Existing"
        ratings=dict(overall_satisfaction=i if i<=5 else 5 if i<8 else None if i==8 else 6,
            service_quality=4 if i<=5 else None,trust_security=5 if i<=5 else None,
            digital_banking=2 if i<=5 else None,loyalty=3 if i<=5 else None)
        result.append(dict(evidence("SURVEY_OBSERVATION"),respondent_id=f"fictional-{i}",
            bank_id="SB-001" if i%2 else "SB-002",respondent_type=respondent,ratings=ratings,
            scale_min=1,scale_max=5,instrument="FICTIONAL TEST INSTRUMENT",population="Fictional test cohort",
            period="Fictional 2025 exercise",observed_on="2025-06-01",comparable=True,
            used_services=["SVC_SAVINGS"]+ (["SVC_CHECKING"] if i<=2 else []) if i<=5 else None,
            preferred_services=["SVC_SAVINGS"] if i<=5 else ["SVC_CHECKING"] if i==6 else [],
            service_ratings={"SVC_SAVINGS":i,"SVC_CHECKING":4} if i<=5 else None))
    return result

def review_rows():
    ratings=[1,2,3,4,5,None,9,5]
    labels=["Positive","Positive","Positive","Neutral","Neutral","Negative",None,"Not classified"]
    return [dict(evidence("APP_REVIEW"),review_id=f"fictional-review-{i}",bank_id="SB-001" if i<4 else "SB-002",
        app_name="Fictional App A" if i<4 else "Fictional App B",rating=rating,scale_min=1,scale_max=5,
        sentiment=labels[i],sentiment_verified=True,method="Fictional pre-approved test labels",
        review_date=f"2025-06-{i+1:02d}",service_ids=["SVC_SAVINGS"]) for i,rating in enumerate(ratings)]

def bsp_rows():
    return [dict(publication="FICTIONAL BSP TEST FIXTURE - not a real statistic",
        indicator="Fictional sector indicator",observation_year=year,value_numeric=value,
        value_raw=str(value),unit="Fictional units",geography="National test scope",
        source_url="https://www.bsp.gov.ph/") for year,value in [(2021,10),(2023,15),(2025,12)]]

@contextmanager
def populated():
    with patch.object(analytics_sources,"survey",side_effect=lambda conn:dict(available=True,records=deepcopy(survey_rows()),
            aggregates=[],supports_service=True,supports_year=True)),\
         patch.object(analytics_sources,"reviews",side_effect=lambda conn:dict(available=True,records=deepcopy(review_rows()),
            supports_service=True,supports_year=True)),\
         patch.object(analytics_sources,"bsp",side_effect=lambda conn,year=None:[r for r in deepcopy(bsp_rows()) if not year or str(r["observation_year"])==year]):
        yield
