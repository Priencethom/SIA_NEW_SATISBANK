"""Fictional deterministic scenarios, independent of database state."""
from copy import deepcopy
from datetime import date
from decimal import Decimal
import unittest
from recommendation_config import ScoringConfig
from recommendation_engine import evaluate, financial_normalize, score_candidate, criterion_registry

TODAY=date(2026,11,27)

def proof(scope,bank="SB-001",**extra):
    return dict(bank_id=bank,evidence_scope=scope,evidence_status="VERIFIED",evidence_id=scope+"-"+bank,
                source_url="https://example.invalid/fictional",verified_on="2026-01-01",valid_until="2030-01-01",**extra)

def fixture():
    preferences=dict(completed=True,updated_at="2026-11-27",importance_weights=dict(service_quality=1,trust_security=1,digital_banking=1),
        answers=dict(client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=[],
                     accessibility=["No specific preference"],other_bank="",other_service="",legacy={}))
    return dict(complete=True,preferences=preferences,banks=[proof("CURRENT_BANK_OPERATION",official_name="Fictional Alpha")],
        taxonomy={"SVC_SAVINGS":"Savings","SVC_CHECKING":"Checking"},services=[proof("SERVICE_AVAILABILITY",service_id="SVC_SAVINGS",availability="Available")],
        products=[],rates=[],fees=[],branches=[],satisfaction=[
            proof("MEASUREMENT_"+d.upper(),dimension=d,value=5,scale_min=1,scale_max=5,
                  instrument="fictional scale",population="fictional cohort",comparable=True)
            for d in ("service_quality","trust_security","digital_banking")])

class EngineScenarios(unittest.TestCase):
    def test_perfect_supported_match(self):
        r=evaluate(fixture(),today=TODAY)
        self.assertEqual(r["state"],"available")
        self.assertEqual(r["results"][0]["score"],100)
        self.assertEqual(r["results"][0]["coverage"],100)
        self.assertTrue(r["results"][0]["current_bank"])

    def test_partial_match_and_weights(self):
        x=fixture()
        x["satisfaction"][0]["value"]=1
        a=evaluate(x,today=TODAY)["results"][0]["score"]
        self.assertEqual(a,75)
        x["preferences"]["importance_weights"]["service_quality"]=5
        b=evaluate(x,today=TODAY)["results"][0]["score"]
        self.assertEqual(b,Decimal("37.5"))

    def test_non_match_and_unknown_distinction(self):
        x=fixture();x["services"][0]["availability"]="Not Available"
        r=evaluate(x,today=TODAY)
        self.assertEqual(r["state"],"no_matching_candidates")
        self.assertEqual(r["evaluated"][0]["criteria"][0]["value"],0)
        x["services"]=[]
        r=evaluate(x,today=TODAY)
        self.assertEqual(r["evaluated"][0]["criteria"][0]["state"],"unknown")
        self.assertIsNone(r["evaluated"][0]["criteria"][0]["value"])

    def test_no_assessable_and_single_criterion(self):
        x=fixture();x["satisfaction"]=[]
        r=evaluate(x,today=TODAY)
        self.assertEqual(r["state"],"insufficient_evidence")
        self.assertEqual(r["evaluated"][0]["coverage"],25)
        x["services"]=[]
        self.assertIsNone(evaluate(x,today=TODAY)["evaluated"][0]["score"])

    def test_coverage_sensitivity(self):
        x=fixture();x["satisfaction"]=x["satisfaction"][:2]
        self.assertEqual(evaluate(x,ScoringConfig(minimum_coverage=50),TODAY)["state"],"available")
        self.assertEqual(evaluate(x,ScoringConfig(minimum_coverage=70),TODAY)["state"],"available")
        self.assertEqual(evaluate(x,ScoringConfig(minimum_coverage=90),TODAY)["state"],"insufficient_evidence")

    def test_current_and_prospective_same_quality(self):
        x=fixture();a=evaluate(x,today=TODAY)["results"][0]
        x["preferences"]["answers"].update(client_type="prospective",current_banks=[])
        b=evaluate(x,today=TODAY)["results"][0]
        self.assertEqual(a["score"],b["score"])
        self.assertFalse(b["current_bank"])

    def test_expired_and_unverified_candidates(self):
        for field,value in [("valid_until","2020-01-01"),("evidence_status","UNVERIFIED"),("evidence_scope","HISTORICAL_IDENTITY")]:
            x=fixture();x["banks"][0][field]=value
            self.assertEqual(evaluate(x,today=TODAY)["state"],"no_eligible_banks")

    def test_conflicting_service_claims(self):
        x=fixture();x["services"].append(proof("SERVICE_AVAILABILITY",service_id="SVC_SAVINGS",availability="Not Available"))
        r=evaluate(x,today=TODAY)
        self.assertEqual(r["evaluated"][0]["criteria"][0]["state"],"unknown")
        self.assertIn("Conflicting",r["evaluated"][0]["criteria"][0]["reason"])

    def test_duplicate_candidate_excluded(self):
        x=fixture();x["banks"].append(dict(x["banks"][0]))
        self.assertEqual(evaluate(x,today=TODAY)["eligible_banks"],0)

    def test_unsupported_legacy_and_manual(self):
        x=fixture();x["preferences"]["answers"].update(services=["Other"],other_service="<manual>",
                other_bank="Manual bank",legacy={"services":["ATM"],"current_banks":["family-savings-bank"]})
        r=evaluate(x,today=TODAY)
        self.assertTrue(any("family-savings-bank" in n for n in r["notes"]))
        self.assertTrue(any(c["kind"]=="unsupported" for c in r["criteria"]))
        self.assertEqual(r["state"],"unsupported_preferences")

    def test_missing_weights_and_preferences(self):
        x=fixture();x["preferences"]["importance_weights"].pop("trust_security")
        self.assertEqual(evaluate(x,today=TODAY)["state"],"incomplete_onboarding")
        x=fixture();x["preferences"]["updated_at"]=None
        self.assertEqual(evaluate(x,today=TODAY)["state"],"missing_preferences")
        x["preferences"]["completed"]=False
        self.assertEqual(evaluate(x,today=TODAY)["state"],"incomplete_onboarding")
        self.assertEqual(evaluate({})["state"],"guest")

    def test_incomplete_retrieval_blocks_results(self):
        x=fixture();x["complete"]=False
        self.assertEqual(evaluate(x,today=TODAY)["results"],[])

    def test_ties_and_reproducibility(self):
        x=fixture();x["banks"].append(proof("CURRENT_BANK_OPERATION","SB-002",official_name="Fictional Beta"))
        for key in ["services","satisfaction"]:
            x[key]+=[{**r,"bank_id":"SB-002"} for r in x[key]]
        r=evaluate(x,today=TODAY)
        self.assertEqual([v["rank"] for v in r["results"]],[1,1])
        self.assertTrue(all(v["tied"] for v in r["results"]))
        self.assertEqual(r,evaluate(deepcopy(x),today=TODAY))

    def test_no_double_counting(self):
        x=fixture();x["preferences"]["answers"].update(preferences=["PREF_06","PREF_08","PREF_10","PREF_09"],
                                     accessibility=["Physical bank branches","Nearby ATMs"])
        criteria,_=criterion_registry(x["preferences"],x["taxonomy"])
        self.assertEqual(sum(c["key"]=="service_quality" for c in criteria),1)
        self.assertEqual(sum(c["key"]=="access:branches" for c in criteria),1)

    def test_minmax_edge_cases(self):
        self.assertEqual(financial_normalize({"a":5}),{})
        self.assertEqual(financial_normalize({"a":5,"b":5}),{"a":Decimal(".5"),"b":Decimal(".5")})
        self.assertEqual(financial_normalize({"a":0,"b":10})["a"],1)
        self.assertEqual(financial_normalize({"a":-1,"b":None}),{})
        self.assertEqual(financial_normalize({"a":"NaN","b":5}),{})
        self.assertEqual(financial_normalize({"a":1,"b":1000000},True)["b"],1)

    def financial_fixture(self):
        x=fixture();x["preferences"]["answers"]["preferences"]=["PREF_03"]
        x["banks"].append(proof("CURRENT_BANK_OPERATION","SB-002",official_name="Fictional Beta"))
        for i,bank in enumerate(["SB-001","SB-002"],1):
            product="FICTIONAL-"+str(i)
            x["products"].append(proof("PRODUCT_TERMS",bank,product_id=product,service_id="SVC_SAVINGS"))
            x["rates"].append(proof("RATE_TERMS",bank,product_id=product,rate_id="F-"+str(i),service_id="SVC_SAVINGS",
                annual_rate=i,rate_period="ANNUAL",rate_unit="PERCENTAGE_POINTS",tier_raw="Same test tier",scope_type="PRODUCT",
                currency="PHP",conditions_raw="Fictional standard terms",effective_date="2026-01-01",
                expiration_date=None,disclosure_status="NUMERIC"))
        return x

    def test_financial_comparability(self):
        x=self.financial_fixture()
        r=evaluate(x,today=TODAY)
        values={v["bank_id"]:next(c["value"] for c in v["criteria"] if c["key"]=="savings_rate") for v in r["evaluated"]}
        self.assertEqual(values,{"SB-001":0,"SB-002":1})
        for field,value in [("currency","USD"),("rate_period","MONTHLY"),("scope_type","BANK"),
                            ("conditions_raw","Promotional different conditions"),("tier_raw",None),("bank_id","SB-001")]:
            y=self.financial_fixture();y["rates"][1][field]=value
            r=evaluate(y,today=TODAY)
            self.assertTrue(all(next(c["value"] for c in v["criteria"] if c["key"]=="savings_rate") is None for v in r["evaluated"]))

    def test_conflicting_measurement_scales(self):
        x=fixture();x["satisfaction"].append(proof("MEASUREMENT_SERVICE_QUALITY",dimension="service_quality",
            value=4,scale_min=0,scale_max=10,instrument="different",population="other",comparable=True))
        r=evaluate(x,today=TODAY)
        self.assertIsNone(next(c["value"] for c in r["evaluated"][0]["criteria"] if c["key"]=="service_quality"))

    def test_invalid_criterion_value(self):
        with self.assertRaises(ValueError):
            score_candidate([dict(value=2,weight=1,kind="service")])

