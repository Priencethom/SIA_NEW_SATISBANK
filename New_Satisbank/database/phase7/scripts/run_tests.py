"""Test entry point called by verify.py inside its disposable database."""
import json
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import engine_tests
import integration_tests
import test_auth
from recommendation_config import ScoringConfig
from recommendation_engine import evaluate

suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(module)
                         for module in [engine_tests,integration_tests,test_auth])
result=unittest.TextTestRunner(verbosity=2).run(suite)
out=Path(__file__).resolve().parents[1]/"validation"
(out/"test_results.json").write_text(json.dumps(dict(tests=result.testsRun,failed=len(result.failures)+len(result.errors),
    skipped=len(result.skipped),failures=[str(t) for t,_ in result.failures+result.errors]),indent=2),encoding="utf8")
scenario=engine_tests.fixture()
scenario["satisfaction"]=scenario["satisfaction"][:2]
sensitivity=[]
for threshold in [50,70,90]:
    run=evaluate(scenario,ScoringConfig(minimum_coverage=threshold),engine_tests.TODAY)
    sensitivity.append(dict(threshold=threshold,evidence_coverage=75,qualifying=len(run["results"]),
                            population="Fictional isolated scenario; four applicable criteria, three assessable"))
(out/"threshold_sensitivity.json").write_text(json.dumps(sensitivity,indent=2),encoding="utf8")
raise SystemExit(not result.wasSuccessful())

