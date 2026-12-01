"""Integration tests execute only in an explicitly named disposable enhancement database."""
import json,os,secrets,sys,unittest
from pathlib import Path
from unittest.mock import patch
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT/"test_app"))
import test_auth
from app import app,DB_CONFIG,get_db_connection
from werkzeug.security import generate_password_hash,check_password_hash
from onboarding import load_catalog,get_user_preferences
from account_profile import password_error
if not DB_CONFIG["database"].startswith("satisbank_rp_test_"):raise RuntimeError("Disposable test database required")
app.testing=True
PASSWORD="A unique academic passphrase 2026!"
HASH=generate_password_hash(PASSWORD)

class EnhancementTests(unittest.TestCase):
    def setUp(self):
        self.created=[]
        self.user,self.email=self.create()
        self.client=app.test_client()
        self.post("/login",dict(email=self.email,password=PASSWORD))
    def create(self,address="Fictional Barangay, Asingan, Pangasinan"):
        email="rp-"+secrets.token_hex(6)+"@example.invalid"
        with get_db_connection() as db,db.cursor() as c:
            c.execute("INSERT INTO users (username,full_name,address,email,password,onboarding_completed) VALUES (%s,%s,%s,%s,%s,1)",
                ("rp-"+secrets.token_hex(6),"Academic Review Account",address,email,HASH))
            self.created.append(c.lastrowid);db.commit()
        return self.created[-1],email
    def post(self,path,values,client=None):
        client=client or self.client
        if path in ["/login","/register"]:client.get("/register")
        else:client.get("/profile?edit=1")
        with client.session_transaction() as state:token=state.get("csrf_token","")
        if not token:
            client.get("/register")
            with client.session_transaction() as state:token=state["csrf_token"]
        return client.post(path,data=dict(csrf_token=token,**values))
    def record(self,user=None):
        with get_db_connection() as db,db.cursor(dictionary=True) as c:
            c.execute("SELECT * FROM users WHERE id=%s",(user or self.user,));return c.fetchone()
    def form(self,**extra):
        return dict(profile_action="edit_profile",full_name="Academic Review Account",address="Fictional Barangay, Asingan, Pangasinan",email=self.email,**extra)
    def registration(self,**extra):
        d=dict(full_name="Juan Dele Cruz",address="Fictional Barangay, Asingan, Pangasinan",
            email="new-"+secrets.token_hex(6)+"@example.invalid",password=PASSWORD,confirm_password=PASSWORD,terms="on")
        d.update(extra);return d
    def register(self,**extra):
        client=app.test_client();values=self.registration(**extra);response=self.post("/register",values,client)
        with client.session_transaction() as state:
            if state.get("user_id"):self.created.append(state["user_id"])
        return response,client,values
    def change(self,**extra):
        d=dict(profile_action="change_password",current_password=PASSWORD,new_password="Another unique passphrase 2027!",confirm_new_password="Another unique passphrase 2027!")
        d.update(extra);return self.post("/profile",d)
    def survey(self,**extra):
        d=dict(intent="save",client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=["PREF_01"],
            service_quality="4",trust_security="5",digital_banking="3",accessibility=["Mobile banking applications"])
        d.update(extra);return self.post("/survey",d)
    def tearDown(self):
        with get_db_connection() as db,db.cursor() as c:
            for user in self.created:c.execute("DELETE FROM users WHERE id=%s",(user,))
            db.commit()
    def test_registration_address_and_onboarding_redirect(self):
        r,c,d=self.register()
        self.assertEqual(r.status_code,302);self.assertTrue(r.location.endswith("/survey"))
        with c.session_transaction() as state:user=state["user_id"];self.assertNotIn("address",state)
        account=self.record(user);self.assertEqual(account["address"],d["address"]);self.assertTrue(check_password_hash(account["password"],PASSWORD))
        self.assertTrue(c.get("/dashboard").location.endswith("/survey"))
    def test_registration_missing_address(self):
        r,_,_=self.register(address="");self.assertEqual(r.status_code,422);self.assertIn(b"Enter an address",r.data)
    def test_registration_duplicate_email_case_insensitive(self):
        r,_,_=self.register(email=self.email.upper());self.assertEqual(r.status_code,422);self.assertIn(b"already exists",r.data)
    def test_registration_invalid_email(self):
        for email in ["invalid","a..b@example.com","a@-example.com","a@b"]:
            with self.subTest(email=email):self.assertEqual(self.register(email=email)[0].status_code,422)
    def test_registration_invalid_name_and_address(self):
        for name,address in [("123","valid address"),("<script>","valid address"),("Name","abc"),("Name","a"*256),("Name","Street\nOther")]:
            with self.subTest(name=name,address=address):self.assertEqual(self.register(full_name=name,address=address)[0].status_code,422)
    def test_registration_password_strength_and_match(self):
        for password,confirmation in [("short","short"),("123456789012345","123456789012345"),("a"*15,"a"*15),(PASSWORD,"different"),("a"*257,"a"*257)]:
            with self.subTest(length=len(password)):self.assertEqual(self.register(password=password,confirm_password=confirmation)[0].status_code,422)
    def test_registration_terms_required(self):
        r,_,_=self.register(terms="");self.assertEqual(r.status_code,422);self.assertIn(b"Accept the Terms",r.data)
    def test_valid_fields_preserved_without_passwords(self):
        r,_,d=self.register(confirm_password="different")
        soup=BeautifulSoup(r.data,"html.parser")
        for key in ["full_name","address","email"]:self.assertEqual(soup.find("input",attrs={"name":key})["value"],d[key])
        for x in soup.select('input[type=password]'):self.assertFalse(x.get("value"))
    def test_private_address_retrieval(self):
        self.assertIn(b"Fictional Barangay",self.client.get("/profile").data)
        for page in ["/dashboard","/recommendations","/analytics"]:
            self.assertNotIn(b"Fictional Barangay",self.client.get(page).data)
    def test_edit_full_name_address(self):
        d=self.form();d.update(full_name="Mar\u00eda O'Neil",address="Another Fictional Barangay, Pangasinan")
        self.assertEqual(self.post("/profile",d).status_code,302)
        self.assertEqual(self.record()["full_name"],d["full_name"]);self.assertEqual(self.record()["address"],d["address"])
    def test_edit_email_requires_current_password(self):
        d=self.form();d["email"]="change-"+secrets.token_hex(4)+"@example.invalid"
        self.assertEqual(self.post("/profile",d).status_code,422)
        self.assertEqual(self.record()["email"],self.email)
    def test_edit_email_success_rotates_session(self):
        self.client.get("/profile?edit=1")
        with self.client.session_transaction() as state:before=dict(state)
        d=self.form();d.update(email="changed-"+secrets.token_hex(4)+"@example.invalid",current_password=PASSWORD)
        self.assertEqual(self.post("/profile",d).status_code,302);self.assertEqual(self.record()["email"],d["email"])
        self.client.get("/profile?edit=1")
        with self.client.session_transaction() as state:self.assertEqual(state["session_version"],before["session_version"]+1);self.assertNotEqual(state.get("csrf_token"),before.get("csrf_token"));self.assertNotIn("address",state)
    def test_edit_duplicate_email_atomic(self):
        other,email=self.create()
        d=self.form();d.update(email=email,current_password=PASSWORD,full_name="Should Not Save")
        before=self.record();self.assertEqual(self.post("/profile",d).status_code,422);self.assertEqual(self.record(),before)
    def test_edit_invalid_values(self):
        for key,value in [("full_name","1"),("address",""),("email","bad")]:
            d=self.form();d[key]=value
            with self.subTest(key=key):self.assertEqual(self.post("/profile",d).status_code,422)
    def test_existing_null_address_can_be_added(self):
        with get_db_connection() as db,db.cursor() as c:c.execute("UPDATE users SET address=NULL WHERE id=%s",(self.user,));db.commit()
        self.assertIn(b"No address saved",self.client.get("/profile").data)
        self.assertEqual(self.post("/profile",self.form()).status_code,302);self.assertTrue(self.record()["address"])
    def test_questionnaire_prefill_and_single_record(self):
        self.assertEqual(self.survey().status_code,302)
        soup=BeautifulSoup(self.client.get("/survey").data,"html.parser")
        self.assertTrue(soup.find("input",attrs={"name":"service_quality","value":"4"}).has_attr("checked"))
        self.assertEqual(self.survey(service_quality="2").status_code,302)
        with get_db_connection() as db,db.cursor() as c:
            c.execute("SELECT COUNT(*) FROM user_preferences WHERE user_id=%s",(self.user,));self.assertEqual(c.fetchone()[0],1)
    def test_dashboard_profile_and_recommendations_reuse_latest_preferences(self):
        self.survey()
        import recommendation_engine
        with patch("recommendation_engine.evaluate",wraps=recommendation_engine.evaluate) as evaluator:
            for path in ["/dashboard","/recommendations"]:self.assertEqual(self.client.get(path).status_code,200)
            self.assertTrue(all(call.args[0]["preferences"]["importance_weights"]["service_quality"]==4 for call in evaluator.call_args_list))
        self.survey(service_quality="2",client_type="prospective",current_banks=[])
        with patch("recommendation_engine.evaluate",wraps=recommendation_engine.evaluate) as evaluator:
            for path in ["/dashboard","/recommendations"]:self.client.get(path)
            self.assertTrue(all(call.args[0]["preferences"]["importance_weights"]["service_quality"]==2 for call in evaluator.call_args_list))
        self.assertIn(b"prospective client with no current bank",self.client.get("/profile").data)
    def test_onboarding_fields_cannot_be_changed_through_profile(self):
        self.survey()
        with get_db_connection() as db:before=get_user_preferences(db,self.user)["answers"]
        d=self.form();d.update(client_type="prospective",current_banks=["SB-002"],service_quality="1")
        self.assertEqual(self.post("/profile",d).status_code,302)
        with get_db_connection() as db:self.assertEqual(get_user_preferences(db,self.user)["answers"],before)
    def test_password_change_hash_and_session_version(self):
        before=self.record()
        self.assertEqual(self.change().status_code,302)
        after=self.record();self.assertNotEqual(before["password"],after["password"]);self.assertTrue(check_password_hash(after["password"],"Another unique passphrase 2027!"))
        self.assertEqual(after["session_version"],before["session_version"]+1);self.assertEqual(self.client.get("/profile").status_code,200)
    def test_password_wrong_current_rejected(self):
        before=self.record();self.assertEqual(self.change(current_password="wrong").status_code,422);self.assertEqual(self.record(),before)
    def test_password_mismatch_rejected(self):
        self.assertEqual(self.change(confirm_new_password="mismatch").status_code,422)
    def test_password_weak_rejected(self):
        self.assertEqual(self.change(new_password="short",confirm_new_password="short").status_code,422)
    def test_password_reuse_rejected(self):
        self.assertEqual(self.change(new_password=PASSWORD,confirm_new_password=PASSWORD).status_code,422)
    def test_password_change_invalidates_other_sessions(self):
        other=app.test_client();self.post("/login",dict(email=self.email,password=PASSWORD),other)
        self.assertEqual(other.get("/profile").status_code,200)
        self.change();self.assertTrue(other.get("/profile").location.endswith("/login"))
    def test_email_change_invalidates_other_sessions(self):
        other=app.test_client();self.post("/login",dict(email=self.email,password=PASSWORD),other)
        d=self.form();d.update(email="rotate-"+secrets.token_hex(4)+"@example.invalid",current_password=PASSWORD)
        self.post("/profile",d);self.assertTrue(other.get("/profile").location.endswith("/login"))
    def test_profile_guest_and_anonymous_blocked(self):
        anonymous=app.test_client()
        self.assertTrue(anonymous.get("/profile").location.endswith("/login"))
        self.assertTrue(self.post("/profile",self.form(),anonymous).location.endswith("/login"))
    def test_csrf_required_for_registration_and_profile(self):
        for path,data in [("/register",self.registration()),("/profile",self.form()),("/profile",dict(profile_action="change_password",current_password=PASSWORD))]:
            with self.subTest(path=path):self.assertEqual(self.client.post(path,data=data).status_code,400)
    def test_cross_account_isolation(self):
        other,email=self.create(address="Other Private Address")
        before=self.record(other)
        d=self.form();d.update(user_id=other,id=other,role="admin",full_name="Only Own Account")
        self.assertEqual(self.post("/profile",d).status_code,302);self.assertEqual(self.record(other),before)
        self.assertEqual(self.record()["full_name"],"Only Own Account")
        self.assertNotIn(b"Other Private Address",self.client.get("/profile?user_id="+str(other)).data)
    def test_cross_account_password_request_ignores_target_id(self):
        other,_=self.create();before=self.record(other)
        self.assertEqual(self.change(user_id=other).status_code,302);self.assertEqual(self.record(other),before)
    def test_escaped_rejected_values_and_parameterized_address(self):
        d=self.form();d["full_name"]="<script>alert(1)</script>"
        r=self.post("/profile",d);self.assertEqual(r.status_code,422);self.assertNotIn(b'<script>alert(1)</script>',r.data);self.assertIn(b"&lt;script&gt;",r.data)
        d=self.form();d["address"]="O'Reilly Street; DROP TABLE users;"
        self.assertEqual(self.post("/profile",d).status_code,302);self.assertEqual(self.record()["address"],d["address"])
    def test_profile_private_cache_and_no_password_output(self):
        r=self.client.get("/profile");self.assertIn("no-store",r.headers["Cache-Control"]);self.assertNotIn(HASH.encode(),r.data);self.assertNotIn(PASSWORD.encode(),r.data)
    def test_invalid_action_rejected(self):
        self.assertEqual(self.post("/profile",dict(profile_action="delete")).status_code,400)
    def test_passphrase_unicode_and_whitespace(self):
        self.assertIsNone(password_error("A long caf\u00e9 passphrase with spaces"))
    def test_no_operational_promotion(self):
        with get_db_connection() as db,db.cursor() as c:
            c.execute("SELECT COUNT(*) FROM sb_operational_banks");self.assertEqual(c.fetchone()[0],0)

class Recorded(unittest.TextTestResult):
    def __init__(self,*a,**k):super().__init__(*a,**k);self.records=[]
    def addSuccess(self,test):super().addSuccess(test);self.records.append(dict(test=test.id(),status="passed"))
    def addFailure(self,test,error):super().addFailure(test,error);self.records.append(dict(test=test.id(),status="failed"))
    def addError(self,test,error):super().addError(test,error);self.records.append(dict(test=test.id(),status="error"))
    def addSkip(self,test,reason):super().addSkip(test,reason);self.records.append(dict(test=test.id(),status="skipped",reason=reason))

if __name__=="__main__":
    import test_auth
    project=OUT.parents[2]
    sys.path.append(str(project/"database/phase7/scripts"))
    import engine_tests
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in [EnhancementTests,test_auth.AuthIntegration,engine_tests.EngineScenarios]])
    result=unittest.TextTestRunner(verbosity=2,resultclass=Recorded).run(suite)
    (OUT/"validation/post_deployment_test_results.json").write_text(json.dumps(dict(tests=result.testsRun,passed=sum(r["status"]=="passed" for r in result.records),failed=len(result.failures)+len(result.errors),skipped=len(result.skipped),cases=result.records),indent=2),encoding="utf-8")
    raise SystemExit(not result.wasSuccessful())
