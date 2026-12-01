"""Phase 5 application tests run only against a restored disposable database."""
import json
import os
import sys
import unittest
from unittest.mock import patch
from pathlib import Path
from werkzeug.datastructures import MultiDict
from bs4 import BeautifulSoup

APP=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(APP))
database=os.environ.get("SATISBANK_PHASE5_TEST_DB","")
if not database.startswith("satisbank_p5_test_"):
    raise RuntimeError("Use verify.py to provide a disposable database")
import test_auth
import app as application
application.DB_CONFIG["database"]=database
from onboarding import *
from mysql.connector import Error
from browser_check import run_browser

app=application.app
app.testing=True
OUT=Path(__file__).resolve().parents[1]/"validation"


class SurveyTests(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()
        self.client.get("/register")
        with self.client.session_transaction() as state:
            self.token=state["csrf_token"]
        response=self.post("/register",dict(email="phase5-"+os.urandom(6).hex()+"@example.invalid",
            password="TestPassword123!",confirm_password="TestPassword123!",full_name="Isolated Survey Test",terms="on"))
        self.assertTrue(response.location.endswith("/survey"))
        with self.client.session_transaction() as state:
            self.user=state["user_id"]
        self.client.get("/survey")
        with self.client.session_transaction() as state:
            self.token=state["csrf_token"]
        with application.get_db_connection() as c:
            self.catalog=load_catalog(c)
        self.data=dict(intent="save",client_type="existing",current_banks=["SB-001","SB-002"],
            services=["SVC_SAVINGS","SVC_CHECKING"],preferences=["PREF_01"],service_quality="4",
            trust_security="5",digital_banking="3",accessibility=[ACCESS[0],ACCESS[1]])

    def post(self,path,data):
        return self.client.post(path,data={"csrf_token":self.token,**data})

    def raw(self):
        with application.get_db_connection() as conn:
            return fetch_preferences(conn,self.user)

    def test_catalog_and_aliases(self):
        self.assertEqual(len(self.catalog.banks),49)
        self.assertEqual(len(self.catalog.services),17)
        self.assertEqual(len(self.catalog.priorities),10)
        self.assertEqual(sum(len(v) for v in self.catalog.mappings.values()),127)
        self.assertEqual(self.catalog.resolve_service("Savings"),"SVC_SAVINGS")
        self.assertIsNone(self.catalog.resolve_bank("family-savings-bank"))
        html=self.client.get("/survey").get_data(as_text=True)
        self.assertEqual(html.count('name="current_banks"'),50)
        self.assertEqual(html.count('name="services"'),19)
        self.assertNotIn('value="Digital-only banking"',html)

    def test_existing_save_repeat_and_dashboard_reader(self):
        self.assertEqual(self.post("/survey",self.data).status_code,302)
        self.assertEqual(self.post("/survey",self.data).status_code,302)
        raw,done,_=self.raw()
        self.assertTrue(done)
        self.assertEqual(raw["onboarding"]["current_banks"],["SB-001","SB-002"])
        self.assertIsInstance(raw["onboarding"]["service_quality"],int)
        with application.get_db_connection() as c:
            result=get_user_preferences(c,self.user)
            with c.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM user_preferences WHERE user_id=%s",(self.user,))
                self.assertEqual(cur.fetchone()[0],1)
        self.assertEqual(result["importance_weights"]["trust_security"],5)
        self.assertIn("Savings Accounts",result["display"]["services"])
        self.assertEqual(self.client.get("/dashboard").status_code,200)
        self.assertEqual(self.client.get("/profile").status_code,200)

    def test_prospective_clears_stale(self):
        data={**self.data,"client_type":"prospective","current_banks":["tampered"],"other_bank":"stale"}
        self.assertEqual(self.post("/survey",data).status_code,302)
        raw,_,_=self.raw()
        self.assertEqual(raw["onboarding"]["current_banks"],[])
        self.assertEqual(raw["onboarding"]["other_bank"],"")

    def test_other_text_review_without_javascript(self):
        data={**self.data,"intent":"review","current_banks":["Other"],"other_bank":"<script>bank</script>",
              "services":["Other"],"other_service":"Manual service"}
        response=self.post("/survey",data)
        self.assertEqual(response.status_code,200)
        self.assertIn(b"&lt;script&gt;",response.data)
        self.assertNotIn(b"<script>bank",response.data)
        self.assertFalse(self.raw()[0])
        response=self.post("/survey?edit=1",{**data,"intent":"save"})
        self.assertIn(b'id="survey-form"',response.data)
        self.assertFalse(self.raw()[0])
        self.assertEqual(self.post("/survey",{**data,"intent":"save"}).status_code,302)
        self.assertEqual(self.raw()[0]["onboarding"]["other_service"],"Manual service")

    def test_validation(self):
        cases=[{"client_type":"bad"},{"current_banks":[]},{"current_banks":["SB-999"]},
               {"services":["SVC_FAKE"]},{"services":["SVC_SAVINGS","SVC_SAVINGS"]},
               {"current_banks":["SB-001","SB-001"]},{"preferences":["Low service fees"]},
               {"accessibility":["Digital-only banking"]},{"services":[UNSURE,"SVC_SAVINGS"]},
               {"accessibility":[NO_ACCESS,ACCESS[0]]},{"current_banks":["Other"],"other_bank":""},
               {"services":["Other"],"other_service":"x"*121},{"service_quality":"0"},
               {"trust_security":"6"},{"digital_banking":"1.5"},{"preferences":[]},{"services":[]},
               {"accessibility":[]}]
        for values in cases:
            with self.subTest(values=values):
                response=self.post("/survey",{**self.data,**values})
                self.assertEqual(response.status_code,422)
                self.assertFalse(self.raw()[0])
                if "current_banks" not in values:
                    self.assertTrue(BeautifulSoup(response.data,"html.parser").select_one('[name="current_banks"][value="SB-002"]').has_attr("checked"))
        self.assertEqual(self.post("/survey",{**self.data,"services":[UNSURE],"accessibility":[NO_ACCESS]}).status_code,302)

    def test_csrf_unauthorized_and_cross_account(self):
        self.assertEqual(self.client.post("/survey",data=self.data).status_code,400)
        outsider=app.test_client()
        self.assertEqual(outsider.get("/survey").status_code,302)
        self.assertEqual(outsider.post("/survey",data=self.data).status_code,400)
        with application.get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT user_id,responses FROM user_preferences LIMIT 1")
                victim=cur.fetchone()
        self.assertEqual(self.post("/survey",{**self.data,"user_id":str(victim[0])}).status_code,302)
        with application.get_db_connection() as conn,conn.cursor() as cur:
            cur.execute("SELECT responses FROM user_preferences WHERE user_id=%s",(victim[0],))
            self.assertEqual(cur.fetchone()[0],victim[1])

    def test_legacy_preserved(self):
        old=dict(client_type="existing",current_banks=["family-savings-bank","asia-united-bank"],
                 services=["ATM"],preferences=["Low service fees"],accessibility=["Digital-only banking"],
                 service_quality="3",trust_security="4",digital_banking="5")
        with application.get_db_connection() as conn,conn.cursor() as cur:
            cur.execute("INSERT INTO user_preferences(user_id,responses) VALUES(%s,%s)",(self.user,json.dumps(old)))
            conn.commit()
        page=self.client.get("/survey")
        self.assertIn(b"family-savings-bank",page.data)
        self.assertEqual(self.raw()[0],old)
        self.assertEqual(self.post("/survey",self.data).status_code,302)
        raw=self.raw()[0]
        self.assertEqual(raw["legacy_original"],old)
        self.assertEqual(raw["onboarding"]["legacy"]["services"],["ATM"])

    def test_db_failure_and_transaction_rollback(self):
        with patch("app.mysql.connector.connect",side_effect=Error("isolated connection failure")):
            self.assertEqual(self.client.get("/survey").status_code,503)
        with patch("auth.load_catalog",side_effect=CatalogUnavailable()):
            self.assertEqual(self.client.get("/survey").status_code,503)
        original=application.get_db_connection
        class FailingCommit:
            def __init__(self,conn):
                self.conn=conn
            def __getattr__(self,name):
                return getattr(self.conn,name)
            def commit(self):
                raise Error("simulated isolated commit failure")
        def fail_save(conn,user,doc):
            save_preferences(FailingCommit(conn),user,doc)
        with patch("auth.save_preferences",side_effect=fail_save):
            self.assertEqual(self.post("/survey",self.data).status_code,503)
        self.assertFalse(self.raw()[0])
        self.assertFalse(self.raw()[1])

    def test_browser_desktop_and_mobile(self):
        results={}
        for width,height in [(1366,768),(390,844)]:
            with application.get_db_connection() as conn,conn.cursor() as cur:
                cur.execute("DELETE FROM user_preferences WHERE user_id=%s",(self.user,))
                cur.execute("UPDATE users SET onboarding_completed=0 WHERE id=%s",(self.user,))
                conn.commit()
            results[str(width)]=run_browser(app,self.client,width,height)
        (OUT/"browser_results.json").write_text(json.dumps(results,indent=2),encoding="utf8")


if __name__=="__main__":
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(SurveyTests),
                             unittest.defaultTestLoader.loadTestsFromModule(test_auth)])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    report=dict(tests_run=result.testsRun,passed=result.testsRun-len(result.failures)-len(result.errors),
                failed=len(result.failures)+len(result.errors),skipped=len(result.skipped),
                failures=[str(t) for t,_ in result.failures+result.errors])
    (OUT/"test_results.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    sys.exit(not result.wasSuccessful())

