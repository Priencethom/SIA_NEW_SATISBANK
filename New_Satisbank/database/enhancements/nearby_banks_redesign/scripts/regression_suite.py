"""Run preserved Registration/Profile, authentication and Phase 7 test definitions."""
import json, sys, types, unittest
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
APP=OUT.parents[2]
sys.path.insert(0,str(APP))
# Original auth test configures recovery before app initialization.
import test_auth
from app import DB_CONFIG
if not DB_CONFIG["database"].startswith("satisbank_rp_test_"):
    raise RuntimeError("Disposable restored database required")
source=APP/"database/enhancements/registration_profile/scripts/post_deployment_tests.py"
module=types.ModuleType("preserved_profile_regressions")
module.__file__=str(source)
text=source.read_text(encoding="utf-8")
text=text.replace('sys.path.insert(0,str(OUT/"test_app"))','sys.path.insert(0,str(OUT.parents[2]))')
exec(compile(text,str(source),"exec"),module.__dict__)
sys.path.insert(0,str(APP/"database/phase7/scripts"))
import engine_tests
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in
    [module.EnhancementTests,test_auth.AuthIntegration,engine_tests.EngineScenarios]])
result=unittest.TextTestRunner(verbosity=2,resultclass=module.Recorded).run(suite)
(OUT/"validation/regression_cases.json").write_text(json.dumps(dict(tests=result.testsRun,
    passed=sum(r["status"]=="passed" for r in result.records),failed=len(result.failures)+len(result.errors),
    skipped=len(result.skipped),cases=result.records),indent=2),encoding="utf-8")
raise SystemExit(not result.wasSuccessful())
