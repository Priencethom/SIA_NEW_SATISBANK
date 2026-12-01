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
text=text.replace("No address saved","Address not provided").replace("prospective client with no current bank","Not Currently a Bank Client")
exec(compile(text,str(source),"exec"),module.__dict__)
# The new approved Profile prompt explicitly requires tampered-owner rejection.
# Historical test definitions are not edited; only these two expectations are replaced in this run.
def reject_owner_edit(self):
    other,_=self.create()
    before=self.record(other);own=self.record()
    values=self.form();values.update(user_id=other,id=other,role="admin")
    self.assertEqual(self.post("/profile",values).status_code,400)
    self.assertEqual(self.record(other),before);self.assertEqual(self.record(),own)
    self.assertEqual(self.client.get("/profile?user_id="+str(other)).status_code,400)
def reject_owner_password(self):
    other,_=self.create();before=self.record(other);own=self.record()
    self.assertEqual(self.change(user_id=other).status_code,400)
    self.assertEqual(self.record(other),before);self.assertEqual(self.record(),own)
delattr(module.EnhancementTests,"test_cross_account_isolation")
delattr(module.EnhancementTests,"test_cross_account_password_request_ignores_target_id")
module.EnhancementTests.test_profile_tampered_owner_rejected=reject_owner_edit
module.EnhancementTests.test_password_tampered_owner_rejected=reject_owner_password
sys.path.insert(0,str(APP/"database/phase7/scripts"))
import engine_tests
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in
    [module.EnhancementTests,test_auth.AuthIntegration,engine_tests.EngineScenarios]])
result=unittest.TextTestRunner(verbosity=2,resultclass=module.Recorded).run(suite)
(OUT/"validation/regression_cases.json").write_text(json.dumps(dict(tests=result.testsRun,
    passed=sum(r["status"]=="passed" for r in result.records),failed=len(result.failures)+len(result.errors),
    skipped=len(result.skipped),cases=result.records),indent=2),encoding="utf-8")
raise SystemExit(not result.wasSuccessful())
