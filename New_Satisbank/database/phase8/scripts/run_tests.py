"""Complete authorized isolated regression and stabilization test run."""
import json
import logging
import os
from pathlib import Path
import sys
import time
import unittest

PHASE=Path(__file__).resolve().parents[1]
APP=PHASE.parents[1]
sys.path.insert(0,str(APP))
logging.getLogger("werkzeug").setLevel(logging.ERROR)
from regressions import suites
classes=suites(os.environ["SATISBANK_PHASE8_TEST_DB"])
from boundary_tests import BoundaryTests
from stabilization_tests import StabilizationTests
from assessment_tests import AssessmentTests
from startup_tests import StartupTests
classes += [BoundaryTests,StabilizationTests,StartupTests]

class RecordedResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.records=[]
        self.started={}
    def startTest(self,test):
        self.started[test.id()]=time.perf_counter()
        super().startTest(test)
    def record(self,test,status):
        self.records.append(dict(case=test.id(),status=status,elapsed_ms=(time.perf_counter()-self.started[test.id()])*1000))
    def addSuccess(self,test):
        self.record(test,"passed");super().addSuccess(test)
    def addFailure(self,test,err):
        self.record(test,"failed");super().addFailure(test,err)
    def addError(self,test,err):
        self.record(test,"error");super().addError(test,err)
    def addSkip(self,test,reason):
        self.record(test,"skipped");super().addSkip(test,reason)

suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in classes)
for name in ["test_responsive_installed_browsers","test_measured_local_performance","test_representative_palette_contrast","test_header_notification_dialog"]:
    suite.addTest(AssessmentTests(name))
targeted=os.environ.get("SATISBANK_PHASE8_TARGETED")=="1"
if targeted:
    import test_auth
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(StabilizationTests),
                              unittest.defaultTestLoader.loadTestsFromTestCase(test_auth.AuthIntegration),
                              unittest.defaultTestLoader.loadTestsFromTestCase(StartupTests)])
dialog_only=os.environ.get("SATISBANK_PHASE8_DIALOG")=="1"
if dialog_only:
    suite=unittest.TestSuite([AssessmentTests("test_header_notification_dialog")])
result=unittest.TextTestRunner(verbosity=2,resultclass=RecordedResult).run(suite)
out=PHASE/"validation"
(out/("dialog_test_results.json" if dialog_only else "targeted_results.json" if targeted else "test_results.json")).write_text(json.dumps(dict(tests=result.testsRun,passed=sum(r["status"]=="passed" for r in result.records),
    failed=len(result.failures)+len(result.errors),skipped=len(result.skipped),cases=result.records),indent=2),encoding="utf8")
raise SystemExit(not result.wasSuccessful())

