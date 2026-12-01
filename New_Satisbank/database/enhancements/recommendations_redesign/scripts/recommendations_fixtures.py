"""Fictional eligible source contracts, evaluated by the unchanged real engine in memory."""
from contextlib import contextmanager,ExitStack
from copy import deepcopy
from unittest.mock import patch
from datetime import date
import module_data as data
from recommendation_engine import evaluate

def proof(scope,bank,**extra):
    return dict(bank_id=bank,evidence_scope=scope,evidence_status="VERIFIED",evidence_id=scope+"-"+bank,
        source_url="https://example.invalid/fictional-evidence",verified_on="2020-01-01",valid_until="2099-12-31",**extra)

def inputs(preferences,count=8,financial=False,incompatible_currency=False):
    banks=[];services=[];measurements=[]
    for i in range(count):
        bank=f"SB-{i+1:03d}"
        banks.append(proof("CURRENT_BANK_OPERATION",bank,official_name=f"Fictional Test Bank {i+1}",bank_classification="Fictional fixture classification"))
        services.append(proof("SERVICE_AVAILABILITY",bank,service_id="SVC_SAVINGS",availability="Available"))
        if i%2==0:services.append(proof("SERVICE_AVAILABILITY",bank,service_id="SVC_CHECKING",availability="Available"))
        for key,value in [("overall_satisfaction",4.8-i*.2),("service_quality",5 if i<2 else 4),("trust_security",5),("digital_banking",5 if i<2 else 3),("loyalty",4)]:
            measurements.append(proof("MEASUREMENT_"+key.upper(),bank,dimension=key,value=value,scale_min=1,scale_max=5,
                comparable=True,instrument="FICTIONAL TEST RESEARCH",population="Fictional cohort",period="Fictional test period",sample_count=20))
    products=[];fees=[]
    if financial:
        for i in range(2):
            bank=f"SB-{i+1:03d}";product="FICTIONAL-PRODUCT-"+bank
            products.append(proof("PRODUCT_TERMS",bank,product_id=product,product_name="Fictional savings product",service_id="SVC_SAVINGS"))
            fees.append(proof("FEE_TERMS",bank,product_id=product,scope_type="PRODUCT",fee_amount=10+i*10,maintaining_balance=500,
                currency="USD" if incompatible_currency and i else "PHP",conditions_raw="Fictional comparable standard terms",
                disclosure_status="NUMERIC",frequency_raw="Monthly",fee_schedule_raw="Fictional monthly schedule",effective_date="2020-01-01",expiration_date=None))
    return dict(complete=True,preferences=preferences,banks=banks,services=services,products=products,rates=[],fees=fees,
        branches=[],satisfaction=measurements,taxonomy={"SVC_SAVINGS":"Savings Accounts","SVC_CHECKING":"Checking Accounts"})

@contextmanager
def populated(count=8,missing_ratings=False,financial=False,incompatible_currency=False):
    """The fixture bank IDs are canonical; all their displayed research is explicitly fictional."""
    source=inputs(None,count,financial,incompatible_currency)
    original=data.recommendation_rows
    mapping={"sb_public_banks":"banks","sb_public_services":"services","sb_public_products":"products","sb_public_rates":"rates","sb_public_fees":"fees"}
    def recommendation_inputs(conn,user,preferences=None):
        return inputs(preferences if preferences is not None else data.user_preferences(conn,user),count,financial,incompatible_currency)
    def rows(conn,view,batch_size=200):
        return deepcopy(source[mapping[view]]) if view in mapping else original(conn,view,batch_size)
    with ExitStack() as stack:
        stack.enter_context(patch.object(data,"recommendation_inputs",side_effect=recommendation_inputs))
        stack.enter_context(patch.object(data,"recommendation_rows",side_effect=rows))
        stack.enter_context(patch.object(data,"satisfaction",return_value=[] if missing_ratings else deepcopy(source["satisfaction"])))
        yield source
