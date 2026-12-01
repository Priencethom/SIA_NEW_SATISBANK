"""Behavior tests use a restored local database and leave the live database read-only."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

PHASE=Path(__file__).resolve().parents[1]
APP=PHASE.parents[1]
sys.path.insert(0,str(APP))
database=os.environ["SATISBANK_PHASE6_TEST_DB"]
if not database.startswith("satisbank_p6_test_"):
    raise RuntimeError("Disposable database required")
import test_auth
import app as application
application.DB_CONFIG["database"]=database
from mysql.connector import Error
import module_data as data
from onboarding import get_user_preferences

app=application.app
app.testing=True

class Modules(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()
        self.client.get("/register")
        with self.client.session_transaction() as state:
            self.token=state["csrf_token"]
        self.email="modules-"+os.urandom(6).hex()+"@example.invalid"
        self.post("/register",dict(full_name="Module Test",email=self.email,password="TestPassword123!",
             confirm_password="TestPassword123!",terms="on"))
        self.client.get("/survey")
        with self.client.session_transaction() as state:
            self.token=state["csrf_token"]
            self.user=state["user_id"]
        self.answers=dict(intent="save",client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],
            preferences=["PREF_01"],service_quality="2",trust_security="5",digital_banking="4",
            accessibility=["Mobile banking applications"])
        self.assertEqual(self.post("/survey",self.answers).status_code,302)

    def post(self,path,payload):
        return self.client.post(path,data={"csrf_token":self.token,**payload})

    def test_dashboard_all_answers_update_and_profile(self):
        page=self.client.get("/dashboard").get_data(as_text=True)
        for value in ["Existing bank client","ASENSO","Savings Accounts","Low service fees","2 / 5","5 / 5","4 / 5","Mobile banking applications"]:
            self.assertIn(value,page)
        self.assertIn("Verified customer research is unavailable",page)
        self.assertEqual(self.post("/survey",{**self.answers,"client_type":"prospective","services":["Other"],
              "other_service":"<new service>","service_quality":"3"}).status_code,302)
        for path in ["/dashboard","/profile"]:
            page=self.client.get(path).get_data(as_text=True)
            self.assertIn("Prospective bank client",page)
            self.assertIn("&lt;new service&gt;",page)
        with application.get_db_connection() as c:
            self.assertEqual(get_user_preferences(c,self.user)["importance_weights"]["service_quality"],3)

    def test_comparison_and_filters(self):
        for query in ["bank=SB-001&bank=SB-002","bank=SB-001&bank=SB-002&bank=SB-003"]:
            response=self.client.get("/comparison?"+query)
            self.assertEqual(response.status_code,200)
            self.assertIn(b"Information pending verification",response.data)
        for query in ["bank=SB-001","bank=SB-001&bank=SB-001","bank=SB-001&bank=bad"]:
            self.assertEqual(self.client.get("/comparison?"+query).status_code,400)
        self.assertEqual(self.client.get("/comparison?candidate=SB-001").status_code,200)
        self.assertEqual(self.client.get("/comparison?service=bad").status_code,400)
        self.assertEqual(self.client.get("/comparison?service=SVC_SAVINGS").status_code,200)

    def test_analytics_modes_and_filters(self):
        page=self.client.get("/analytics")
        self.assertEqual(page.status_code,200)
        self.assertNotIn(b"150 synthetic respondents",page.data)
        page=self.client.get("/analytics?classification=synthetic")
        self.assertIn("SYNTHETIC DATA — DEMONSTRATION ONLY",page.get_data(as_text=True))
        self.assertIn(b"150 synthetic respondents",page.data)
        self.assertNotIn(b"150 synthetic respondents",self.client.get("/analytics?classification=synthetic&bank=SB-001").data)
        self.assertIn(b"no supported service or period linkage",self.client.get("/analytics?classification=synthetic&service=SVC_SAVINGS").data)
        self.assertIn(b"no supported service or period linkage",self.client.get("/analytics?classification=synthetic&year=2026").data)
        self.assertEqual(self.client.get("/analytics?classification=synthetic&respondent=Existing").status_code,200)
        self.assertIn(b"No verified secondary",self.client.get("/analytics?classification=secondary").data)
        self.assertIn(b"national",self.client.get("/analytics?classification=secondary&bank=SB-001").data.lower())
        self.assertIn(b"Savings Accounts",self.client.get("/analytics?classification=preferences").data)
        self.assertEqual(self.client.get("/analytics?year=garbage").status_code,400)

    def test_bank_profile_identity_and_actions(self):
        response=self.client.get("/bank-profile?bank=SB-001")
        self.assertEqual(response.status_code,200)
        for text in [b"Unknown; pending verification",b"Save Bank",b"Add to Comparison",b"Verified official website unavailable"]:
            self.assertIn(text,response.data)
        self.assertEqual(self.client.get("/bank-profile?bank=bad").status_code,400)
        self.assertIn(b"Select a bank identity",self.client.get("/bank-profile").data)

    def test_bookmarks_duplicates_removal_and_isolation(self):
        for _ in range(2):
            self.assertEqual(self.post("/save-banks",dict(bank="SB-001",action="save",user_id="1")).status_code,302)
        with application.get_db_connection() as c:
            self.assertEqual(len(data.saved_banks(c,self.user)),1)
            self.assertEqual(len(data.saved_banks(c,1)),0)
        self.assertIn(b"ASENSO",self.client.get("/save-banks").data)
        self.assertEqual(self.post("/save-banks",dict(bank="bad",action="save")).status_code,400)
        self.assertEqual(self.client.post("/save-banks",data=dict(bank="SB-001",action="save")).status_code,400)
        self.assertEqual(self.post("/save-banks",dict(bank="SB-001",action="remove")).status_code,302)
        with application.get_db_connection() as c:
            self.assertEqual(data.saved_banks(c,self.user),[])

    def test_empty_locations_and_navigation(self):
        response=self.client.get("/nearby-banks")
        self.assertIn(b"No confirmed branch",response.data)
        self.assertNotIn(b"data-lat=",response.data)
        for path in ["/dashboard","/comparison","/analytics","/bank-profile","/nearby-banks","/save-banks","/profile","/how-it-works","/recommendations"]:
            self.assertEqual(self.client.get(path).status_code,200,path)
        self.assertNotIn(b"Matching services:",self.client.get("/recommendations").data)

    def test_legacy_missing_preferences_and_privacy(self):
        with application.get_db_connection() as c,c.cursor() as cur:
            old={**self.answers,"current_banks":["family-savings-bank"],"services":["ATM"]}
            cur.execute("UPDATE user_preferences SET responses=%s WHERE user_id=%s",(json.dumps(old),self.user))
            c.commit()
        self.assertIn(b"family-savings-bank",self.client.get("/dashboard").data)
        self.assertIn(b"ATM",self.client.get("/profile").data)
        with application.get_db_connection() as c,c.cursor() as cur:
            cur.execute("DELETE FROM user_preferences WHERE user_id=%s",(self.user,))
            c.commit()
        self.assertIn(b"ready to complete",self.client.get("/dashboard").data)
        guest=app.test_client()
        self.assertEqual(guest.get("/profile").status_code,302)
        self.assertEqual(guest.get("/save-banks").status_code,302)

    def test_database_failure(self):
        with patch("app.mysql.connector.connect",side_effect=Error("isolated connection failure")):
            self.assertEqual(self.client.get("/dashboard").status_code,503)
        with patch("module_data.bank_identities",side_effect=Error("isolated query failure")):
            response=self.client.get("/comparison")
            self.assertEqual(response.status_code,503)
            self.assertIn(b"Retry page",response.data)

    def test_eligible_coordinate_fixture(self):
        with application.get_db_connection() as c,c.cursor() as cur:
            def evidence(scope):
                cur.execute("""INSERT INTO sb_source_evidence(source_url,subject_bank_id,evidence_scope,verification_status,
                    evidence_summary,reviewed_by,verified_on,valid_until) VALUES('https://example.invalid/isolated','SB-003',%s,
                    'VERIFIED','Isolated test fixture','isolated test','2026-01-01','2030-01-01')""",(scope,))
                return cur.lastrowid
            bankproof=evidence("CURRENT_BANK_OPERATION")
            cur.execute("UPDATE sb_bank_identities SET current_operating_status='CONFIRMED_ACTIVE' WHERE bank_id='SB-003'")
            cur.execute("""INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id)
                VALUES('SB-003','2026-01-01','2030-01-01',%s)""",(bankproof,))
            cur.execute("SELECT stage_id,lgu_id FROM sb_stage_branch_candidates WHERE bank_id='SB-003' LIMIT 1")
            stage,lgu=cur.fetchone()
            proof=evidence("CURRENT_BRANCH_OPERATION")
            coordinate=evidence("COORDINATES")
            cur.execute("""INSERT INTO sb_operational_branches(candidate_stage_id,bank_id,lgu_id,branch_name,street_address,
                facility_type,latitude,longitude,coordinate_status,map_release,verified_on,valid_until,
                coordinate_evidence_id,evidence_id) VALUES(%s,'SB-003',%s,'Isolated Fixture','Isolated address',
                'BRANCH',16.1,120.2,'VERIFIED','APPROVED','2026-01-01','2030-01-01',%s,%s)""",(stage,lgu,coordinate,proof))
            branch=cur.lastrowid
            c.commit()
            try:
                locations=data.confirmed_locations(c,"SB-003")
                self.assertEqual(len(locations),1)
                self.assertEqual(float(locations[0]["latitude"]),16.1)
                serviceproof=evidence("SERVICE_AVAILABILITY")
                cur.execute("SELECT stage_id,service_id FROM sb_stage_service_evidence WHERE bank_id='SB-003' AND service_id IS NOT NULL LIMIT 1")
                service_stage,service_id=cur.fetchone()
                cur.execute("""INSERT INTO sb_operational_services(bank_id,service_id,stage_id,availability,verified_on,valid_until,evidence_id)
                    VALUES('SB-003',%s,%s,'Available','2026-01-01','2030-01-01',%s)""",(service_id,service_stage,serviceproof))
                c.commit()
                self.assertEqual(data.eligible_services(c,"SB-003")[0]["availability"],"Available")
                self.assertIn(b"Verified eligible records",self.client.get("/bank-profile?bank=SB-003").data)
                cur.execute("DELETE FROM sb_operational_services WHERE bank_id='SB-003'")
                cur.execute("DELETE FROM sb_source_evidence WHERE evidence_id=%s",(serviceproof,))
                c.commit()
                page=self.client.get("/nearby-banks?bank=SB-003")
                self.assertIn(b"Isolated Fixture",page.data)
                self.assertNotIn(b"BC-000",page.data)
                from browser_check import check_modules
                result=check_modules(app,self.client,nearby=True)
                (PHASE/"validation/location_browser_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")
                with self.assertRaises(Error):
                    cur.execute("UPDATE sb_operational_branches SET latitude=100 WHERE branch_id=%s",(branch,))
                c.rollback()
                cur.execute("UPDATE sb_source_evidence SET verified_on='2020-01-01',valid_until='2020-02-01' WHERE evidence_id=%s",(coordinate,))
                c.commit()
                self.assertEqual(data.confirmed_locations(c,"SB-003"),[])
            finally:
                cur.execute("DELETE FROM sb_operational_branches WHERE branch_id=%s",(branch,))
                cur.execute("DELETE FROM sb_operational_banks WHERE bank_id='SB-003'")
                cur.execute("UPDATE sb_bank_identities SET current_operating_status='UNKNOWN' WHERE bank_id='SB-003'")
                for key in [coordinate,proof,bankproof]:
                    cur.execute("DELETE FROM sb_source_evidence WHERE evidence_id=%s",(key,))
                c.commit()

    def test_browser_desktop_mobile(self):
        from browser_check import check_modules
        result=check_modules(app,self.client)
        (PHASE/"validation/browser_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")


if __name__=="__main__":
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(Modules),
                             unittest.defaultTestLoader.loadTestsFromModule(test_auth)])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    (PHASE/"validation/test_results.json").write_text(json.dumps(dict(tests=result.testsRun,
        failed=len(result.failures)+len(result.errors),skipped=len(result.skipped),
        failures=[str(t) for t,_ in result.failures+result.errors]),indent=2),encoding="utf8")
    sys.exit(not result.wasSuccessful())

