"""Fictional in-memory populated profile, never inserted into live operational tables."""
from pathlib import Path
import sys
APP=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(APP/"database/enhancements/dashboard_redesign/scripts"))
from fixtures import populated

def fixture():
    source=populated()
    for row in source["satisfaction"]:
        if row["dimension"]=="overall_satisfaction":
            row["feedback_summary"]=dict(summary="Fictional aggregate feedback for layout testing.",
                positive=["Fictional positive theme"],concerns=["Fictional improvement theme"])
    dates=dict(verified_on="2026-01-01",valid_until="2030-01-01",
        source_url="https://example.invalid/fictional-review-only",bank_id="SB-007")
    source.update(
        profile=dict(identity=next(r for r in source["banks"] if r["bank_id"]=="SB-007"),
            details=dict(description="Fictional verified overview for isolated layout review.",
                         website="https://example.invalid/fictional-bank",source="https://example.invalid/fictional-profile")),
        profile_services=[dict(dates,service_id="SVC_SAVINGS",service_name="Savings Accounts",availability="Available")],
        profile_products=[dict(dates,product_id="FICTIONAL-PRODUCT",product_name="Fictional Savings Product",service_id="SVC_SAVINGS",service_name="Savings Accounts")],
        profile_rates=[dict(dates,rate_id=1,product_id="FICTIONAL-PRODUCT",service_id="SVC_SAVINGS",published_rate_raw="Fictional 2% annually, subject to tier",currency="PHP",rate_period="ANNUAL",rate_unit="PERCENT",scope_type="PRODUCT",annual_rate=2,monthly_rate=None,minimum_rate=None,maximum_rate=None,tier_raw="Fictional balance tier",conditions_raw="Fictional eligibility conditions",disclosure_status="VERIFIED",effective_date="2026-01-01",expiration_date="2030-01-01")],
        profile_fees=[dict(dates,fee_id=1,product_id="FICTIONAL-PRODUCT",service_id="SVC_SAVINGS",fee_schedule_raw="Fictional conditional schedule",currency="PHP",scope_type="PRODUCT",fee_amount=None,maintaining_balance=500,initial_deposit=1000,balance_to_earn_interest=2000,frequency_raw="Monthly under specified conditions",conditions_raw="Fictional disclosure conditions",disclosure_status="VERIFIED",effective_date="2026-01-01",expiration_date="2030-01-01")],
        profile_branches=[dict(dates,branch_id=9001,branch_name="Fictional Review Branch",street_address="Fictional address for testing",locality_name="Fictional locality",latitude=16,longitude=120)])
    return source
