"""Integration tests execute only inside the Phase 7 disposable database."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

APP=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(APP))
name=os.environ.get("SATISBANK_PHASE7_TEST_DB","")
if not name.startswith("satisbank_p7_test_"):
    raise RuntimeError("Disposable database required")
import test_auth
import app as application
application.DB_CONFIG["database"]=name
from mysql.connector import Error
import module_data as data
from recommendation_engine import recommend
from engine_tests import fixture,evaluate,TODAY
from browser_check import check_pages

app=application.app
app.testing=True

class IntegrationScenarios(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()
        self.client.get("/register")
        with self.client.session_transaction() as state:
            self.token=state["csrf_token"]
        self.post("/register",dict(email="p7-"+os.urandom(6).hex()+"@example.invalid",full_name="Fictional Test Account",
             password="TestPassword123!",confirm_password="TestPassword123!",terms="on"))
        self.client.get("/survey")
        with self.client.session_transaction() as state:
            self.token=state["csrf_token"]
            self.user=state["user_id"]
        self.answers=dict(intent="save",client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],
             preferences=["PREF_01"],service_quality="5",trust_security="4",digital_banking="3",
             accessibility=["No specific preference"])
        self.assertEqual(self.post("/survey",self.answers).status_code,302)

    def post(self,path,values):
        return self.client.post(path,data=dict(csrf_token=self.token,**values))

    def test_live_style_empty_readiness_and_preference_sync(self):
        for path in ["/dashboard","/recommendations"]:
            response=self.client.get(path)
            self.assertEqual(response.status_code,200)
            self.assertIn(b"when sufficient verified",response.data)
            self.assertNotIn(b"Preference match \xe2\x80\x94",response.data)
        self.assertIn(b"Savings Accounts",self.client.get("/recommendations").data)
        self.assertEqual(self.post("/survey",{**self.answers,"services":["Other"],"other_service":"<custom service>",
              "client_type":"prospective","current_banks":[]}).status_code,302)
        for path in ["/dashboard","/profile","/recommendations"]:
            self.assertIn(b"&lt;custom service&gt;",self.client.get(path).data)
            self.assertIn(b"Prospective bank client",self.client.get(path).data)

    def test_guest_incomplete_and_isolation(self):
        guest=app.test_client()
        guest.get("/login")
        with guest.session_transaction() as state:
            token=state["csrf_token"]
        guest.post("/guest",data={"csrf_token":token})
        page=guest.get("/recommendations")
        self.assertEqual(page.status_code,200)
        self.assertIn(b'data-readiness="guest"',page.data)
        self.assertNotIn(b"ASENSO",page.data)
        self.assertEqual(guest.get("/save-banks").status_code,302)
        self.assertEqual(guest.post("/save-banks",data={"csrf_token":token,"bank":"SB-001","action":"save"}).status_code,400)
        outsider=app.test_client()
        self.assertEqual(outsider.get("/recommendations").status_code,302)
        self.assertIn(b"Savings Accounts",self.client.get("/recommendations?user_id=1").data)
        with application.get_db_connection() as c,c.cursor() as q:
            q.execute("UPDATE users SET onboarding_completed=0 WHERE id=%s",(self.user,));c.commit()
        self.assertIn(b'data-readiness="incomplete_onboarding"',self.client.get("/recommendations").data)

    def test_shared_service_and_scored_interface(self):
        result=evaluate(fixture(),today=TODAY)
        with application.get_db_connection() as conn:
            result["preferences"]=data.user_preferences(conn,self.user)
        with patch("modules.recommend",return_value=result) as service:
            for path in ["/dashboard","/recommendations"]:
                response=self.client.get(path)
                self.assertIn(b"100.00%",response.data)
                self.assertIn(b"Fictional Alpha",response.data)
            self.assertEqual(service.call_count,2)
            checks=check_pages(app,self.client,scored=True)
            (Path(__file__).resolve().parents[1]/"validation/scored_browser_results.json").write_text(json.dumps(checks,indent=2),encoding="utf8")
        page=self.client.get("/recommendations")
        self.assertNotIn(b"Fictional Alpha",page.data)

    def test_database_errors_and_mutation_csrf(self):
        with patch("app.mysql.connector.connect",side_effect=Error("isolated failure")):
            self.assertEqual(self.client.get("/recommendations").status_code,503)
        with patch("module_data.recommendation_inputs",side_effect=RuntimeError("incomplete read")):
            response=self.client.get("/recommendations")
            self.assertEqual(response.status_code,503)
            self.assertIn(b'data-readiness="database_unavailable"',response.data)
        self.assertEqual(self.client.post("/save-banks",data=dict(bank="SB-001",action="save")).status_code,400)
        self.assertEqual(self.post("/save-banks",dict(bank="SB-001",action="save")).status_code,302)
        self.assertIn(b"ASENSO",self.client.get("/save-banks").data)
        self.assertEqual(self.post("/save-banks",dict(bank="bad",action="save")).status_code,400)
        self.assertEqual(self.client.get("/comparison?bank=SB-001&bank=SB-002").status_code,200)

    def test_synthetic_exclusion_and_legacy_read_only(self):
        from snapshot import fingerprint
        with application.get_db_connection() as conn:
            before=fingerprint(conn)
            with patch("module_data.demo_analytics",side_effect=AssertionError("Demo accessed")):
                result=recommend(conn,self.user)
            conn.rollback()
            self.assertEqual(result["eligible_banks"],0)
            self.assertEqual(before,fingerprint(conn))
        with application.get_db_connection() as conn,conn.cursor() as q:
            q.execute("SELECT responses FROM user_preferences WHERE user_id=%s",(self.user,))
            legacy=json.loads(q.fetchone()[0])
            legacy.pop("version",None);legacy.pop("onboarding",None)
            legacy.update(current_banks=["family-savings-bank"],services=["ATM"])
            q.execute("UPDATE user_preferences SET responses=%s WHERE user_id=%s",(json.dumps(legacy),self.user));conn.commit()
        response=self.client.get("/recommendations")
        self.assertIn(b"family-savings-bank",response.data)
        self.assertIn(b"ATM",response.data)

    def test_complete_pagination_more_than_200(self):
        with application.get_db_connection() as conn,conn.cursor(dictionary=True) as cur:
            operation=[]
            terms=[]
            def proof(bank,scope):
                cur.execute("""INSERT INTO sb_source_evidence(source_url,subject_bank_id,evidence_scope,verification_status,
                    evidence_summary,reviewed_by,verified_on,valid_until)
                    VALUES('https://example.invalid/phase7-fixture',%s,%s,'VERIFIED','Fictional isolated pagination test',
                    'isolated fixture','2026-01-01','2030-01-01')""",(bank,scope))
                return cur.lastrowid
            banks=data.bank_identities(conn)
            for bank in banks:
                key=bank["bank_id"]
                operation.append(proof(key,"CURRENT_BANK_OPERATION"))
                terms.append((key,proof(key,"RATE_TERMS")))
                cur.execute("UPDATE sb_bank_identities SET current_operating_status='CONFIRMED_ACTIVE' WHERE bank_id=%s",(key,))
                cur.execute("""INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id)
                    VALUES(%s,'2026-01-01','2030-01-01',%s)""",(key,operation[-1]))
            proof_by_bank=dict(terms)
            cur.execute("SELECT stage_id,bank_id,rate_id FROM sb_stage_rates ORDER BY rate_id")
            rates=cur.fetchall()
            for rate in rates:
                cur.execute("""INSERT INTO sb_operational_rates(rate_id,bank_id,stage_id,scope_type,disclosure_status,
                    published_rate_raw,rate_period,rate_unit,annual_rate,verified_on,valid_until,evidence_id)
                    VALUES(%s,%s,%s,'BANK','NUMERIC','Fictional rate','ANNUAL','PERCENTAGE_POINTS',1,
                    '2026-01-01','2030-01-01',%s)""",(rate["rate_id"],rate["bank_id"],rate["stage_id"],proof_by_bank[rate["bank_id"]]))
            conn.commit()
            try:
                complete=data.recommendation_rows(conn,"sb_public_rates",37)
                self.assertEqual(len(complete),362)
                self.assertEqual(len({r["rate_id"] for r in complete}),362)
                self.assertEqual([r["rate_id"] for r in complete],sorted(r["rate_id"] for r in complete))
                self.assertEqual(len(data.interest_rates(conn)),200)
                with self.assertRaises(ValueError):
                    data.recommendation_rows(conn,"sb_demo_metrics")
                cur.execute("UPDATE sb_source_evidence SET verified_on='2020-01-01',valid_until='2020-02-01' WHERE evidence_id=%s",(terms[0][1],))
                conn.commit()
                self.assertLess(len(data.recommendation_rows(conn,"sb_public_rates")),362)
            finally:
                conn.rollback()
                cur.execute("DELETE FROM sb_operational_rates")
                cur.execute("DELETE FROM sb_operational_banks")
                cur.execute("UPDATE sb_bank_identities SET current_operating_status='UNKNOWN'")
                for key in operation+[key for _,key in terms]:
                    cur.execute("DELETE FROM sb_source_evidence WHERE evidence_id=%s",(key,))
                conn.commit()

    def test_browser_desktop_mobile(self):
        result=check_pages(app,self.client)
        (Path(__file__).resolve().parents[1]/"validation/browser_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")

