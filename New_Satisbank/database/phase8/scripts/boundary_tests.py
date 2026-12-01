"""Boundary regressions for validated scoring and local request security."""
from decimal import Decimal
from unittest.mock import patch
import unittest
from recommendation_config import ScoringConfig
from recommendation_engine import score_candidate,evaluate,criterion_registry,evaluate_criterion,financial_matches
from module_data import safe_url,recommendation_rows
from engine_tests import fixture,TODAY,EngineScenarios,proof

class BoundaryTests(unittest.TestCase):
    def criterion(self,weight=1,value=1,kind="service"):
        return dict(weight=weight,value=Decimal(str(value)) if value is not None else None,kind=kind)

    def test_invalid_weights_rejected(self):
        for weight in [0,-1,float("nan"),float("inf"),float("-inf"),True]:
            with self.subTest(weight=str(weight)),self.assertRaises(ValueError):
                score_candidate([self.criterion(weight)])

    def test_invalid_configuration_rejected(self):
        for kwargs in [dict(minimum_match=float("nan")),dict(minimum_match=float("inf")),
                       dict(minimum_match=-1),dict(minimum_match=101),dict(minimum_assessable_criteria=2.5),
                       dict(minimum_assessable_criteria=True),dict(minimum_coverage=True),dict(version="")]:
            with self.subTest(parameters=str(kwargs)),self.assertRaises(ValueError):
                ScoringConfig(**kwargs)

    def test_exact_coverage_boundaries(self):
        def run(unknown_weight):
            return score_candidate([self.criterion(3),self.criterion(4),self.criterion(unknown_weight,None)])
        self.assertTrue(run(3)["qualified"])
        self.assertEqual(run(3)["coverage"],70)
        self.assertFalse(run(Decimal("3.00001"))["qualified"])
        self.assertTrue(run(Decimal("2.99999"))["qualified"])

    def test_relative_financial_zero_explanation(self):
        x=EngineScenarios().financial_fixture()
        row=evaluate(x,today=TODAY)["evaluated"][0]
        c=next(c for c in row["criteria"] if c["key"]=="savings_rate")
        self.assertEqual(c["value"],0)
        self.assertEqual(c["state"],"relative_low")
        self.assertIn("relative",c["reason"].lower())

    def test_duplicate_evidence_does_not_inflate_score(self):
        x=fixture();baseline=evaluate(x,today=TODAY)
        x["services"]*=2
        x["satisfaction"]*=2
        row=evaluate(x,today=TODAY)["results"][0]
        self.assertEqual(row["score"],baseline["results"][0]["score"])
        self.assertEqual(row["supported_count"],4)

    def test_duplicate_pagination_boundary_fails_closed(self):
        pages=[[dict(rate_id="R1"),dict(rate_id="R2")],[dict(rate_id="R2")]]
        with patch("module_data.rows",side_effect=pages),self.assertRaises(RuntimeError):
            recommendation_rows(None,"sb_public_rates",2)

    def test_unknown_and_conflicting_financial_terms(self):
        for field,value in [("tier_raw","Unknown"),("conditions_raw","Not Stated"),("currency","N/A")]:
            x=EngineScenarios().financial_fixture();x["rates"][0][field]=value
            result=evaluate(x,today=TODAY)
            self.assertTrue(all(next(c["value"] for c in row["criteria"] if c["key"]=="savings_rate") is None for row in result["evaluated"]))
        x=EngineScenarios().financial_fixture()
        x["rates"].append({**x["rates"][0],"annual_rate":4,"rate_id":"CONFLICT"})
        self.assertTrue(all(next(c["value"] for c in row["criteria"] if c["key"]=="savings_rate") is None
                            for row in evaluate(x,today=TODAY)["evaluated"]))

    def test_nonfinite_match_and_empty_population(self):
        for value in [Decimal("NaN"),Decimal("Infinity"),Decimal("-Infinity")]:
            with self.assertRaises(ValueError):
                score_candidate([dict(weight=1,value=value,kind="service")])
        x=fixture();x["banks"]=[]
        self.assertEqual(evaluate(x,today=TODAY)["state"],"no_eligible_banks")

    def test_unsupported_reduces_coverage(self):
        x=fixture();x["preferences"]["answers"]["legacy"]={"services":["Unsupported choice"]}
        self.assertEqual(evaluate(x,today=TODAY)["results"][0]["coverage"],80)

    def test_malformed_source_url_is_safe(self):
        self.assertIsNone(safe_url("https://[invalid"))
        self.assertIsNone(safe_url("javascript:alert(1)"))

    def test_large_fictional_candidate_population(self):
        x=fixture()
        x["banks"]=[proof("CURRENT_BANK_OPERATION",f"SB-{i:04d}",official_name=f"Fictional {i}") for i in range(1000)]
        x["services"]=[];x["satisfaction"]=[]
        result=evaluate(x,today=TODAY)
        self.assertEqual(result["eligible_banks"],1000)
        self.assertEqual(result["results"],[])

