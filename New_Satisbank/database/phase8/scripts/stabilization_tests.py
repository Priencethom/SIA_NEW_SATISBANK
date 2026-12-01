"""End-to-end, security, integrity and calculation checks on disposable accounts."""
from datetime import timedelta
import json
from unittest.mock import patch
import unittest
from werkzeug.datastructures import MultiDict
from werkzeug.security import check_password_hash
from mysql.connector import Error
import app as application
import module_data as data
from onboarding import fetch_preferences
import engine_tests

app=application.app

class StabilizationTests(unittest.TestCase):
    def setUp(self):
        import os
        self.client=app.test_client()
        self.client.get("/register")
        with self.client.session_transaction() as state:
            self.pre_token=state["csrf_token"]
        self.email="phase8-"+os.urandom(7).hex()+"@example.invalid"
        self.password="LocalFixturePassword123!"
        self.post("/register",dict(email=self.email,full_name="Isolated Stability Test",
             password=self.password,confirm_password=self.password,terms="on"),self.pre_token)
        self.client.get("/survey")
        with self.client.session_transaction() as state:
            self.token=state["csrf_token"]
            self.user=state["user_id"]
        self.answers=dict(intent="save",client_type="existing",current_banks=["SB-001","SB-002"],
            services=["SVC_SAVINGS","SVC_CHECKING"],preferences=["PREF_01","PREF_10"],
            service_quality="4",trust_security="5",digital_banking="3",accessibility=["Online banking websites"])

    def post(self,path,data,token=None):
        return self.client.post(path,data={"csrf_token":token or getattr(self,"token",self.pre_token),**data})

    def complete(self):
        self.assertEqual(self.post("/survey",self.answers).status_code,302)

    def test_existing_and_prospective_complete_workflow(self):
        for client in ["existing","prospective"]:
            self.assertEqual(self.post("/survey",{**self.answers,"client_type":client}).status_code,302)
            for path in ["/dashboard","/comparison?bank=SB-001&bank=SB-002","/analytics","/recommendations",
                         "/bank-profile?bank=SB-001","/nearby-banks","/save-banks","/profile","/help-support"]:
                self.assertEqual(self.client.get(path).status_code,200,path)
            self.assertIn(client.capitalize().encode(),self.client.get("/profile").data)
        self.client.get("/logout")
        self.assertEqual(self.client.get("/profile").status_code,302)

    def test_unicode_csrf_and_duplicate_rating(self):
        self.assertEqual(self.client.post("/survey",data={"csrf_token":"\u2603"}).status_code,400)
        values=MultiDict({"csrf_token":self.token,**self.answers})
        values.add("service_quality","5")
        self.assertEqual(self.client.post("/survey",data=values).status_code,422)

    def test_session_fixation_revocation_and_expiry(self):
        self.assertNotEqual(self.pre_token,self.token)
        self.complete()
        with application.get_db_connection() as c,c.cursor() as q:
            q.execute("UPDATE users SET session_version=session_version+1 WHERE id=%s",(self.user,));c.commit()
        self.assertTrue(self.client.get("/dashboard").location.endswith("/login"))
        self.client.get("/login")
        with self.client.session_transaction() as state:
            token=state["csrf_token"]
        self.assertEqual(self.post("/login",dict(email=self.email,password=self.password,remember="on"),token).status_code,302)
        import time
        serializer=app.session_interface.get_signing_serializer(app)
        payload=dict(user_id=self.user,user="Fictional expired session",session_version=1,_permanent=True)
        with patch("itsdangerous.timed.TimestampSigner.get_timestamp",return_value=int(time.time())-8*24*3600):
            expired=serializer.dumps(payload)
        self.client.set_cookie("session",expired)
        self.assertEqual(self.client.get("/profile").status_code,302)

    def test_password_hash_and_invalid_registration(self):
        with application.get_db_connection() as c,c.cursor() as q:
            q.execute("SELECT password FROM users WHERE id=%s",(self.user,))
            hashed=q.fetchone()[0]
            self.assertNotEqual(hashed,self.password)
            self.assertTrue(check_password_hash(hashed,self.password))
        self.client.get("/logout");self.client.get("/register")
        with self.client.session_transaction() as s:
            token=s["csrf_token"]
        for details in [dict(email="invalid"),dict(password="short"),dict(full_name=""),dict(confirm_password="different"),dict(terms="")]:
            form=dict(email="second@example.invalid",password=self.password,confirm_password=self.password,full_name="Test",terms="on")
            response=self.post("/register",{**form,**details},token)
            self.assertEqual(response.status_code,200)
            with self.client.session_transaction() as state:
                self.assertNotIn("user_id",state)

    def test_sql_injection_xss_and_cache(self):
        self.complete()
        for path in ["/comparison?bank=SB-001&bank=%27%20OR%201=1--","/bank-profile?bank=%27%20OR%201=1--",
                     "/analytics?bank=%27%20OR%201=1--","/nearby-banks?locality=%27%20OR%201=1--"]:
            self.assertEqual(self.client.get(path).status_code,400)
        self.assertEqual(self.post("/survey",{**self.answers,"services":["Other"],"other_service":"<img src=x onerror=alert(1)>"}).status_code,302)
        for path in ["/dashboard","/profile","/recommendations","/analytics?classification=preferences","/save-banks","/comparison","/bank-profile","/nearby-banks","/how-it-works","/help-support"]:
            response=self.client.get(path)
            self.assertNotIn(b"<img src=x onerror",response.data)
            self.assertEqual(response.headers.get("Cache-Control"),"no-store")
            self.assertEqual(response.headers.get("X-Content-Type-Options"),"nosniff")

    def test_analytics_calculations(self):
        self.complete()
        with application.get_db_connection() as c,c.cursor() as q:
            q.execute("SELECT AVG(service_quality),AVG(trust_security),AVG(digital_banking),AVG(loyalty) FROM sb_demo_metrics")
            expected=q.fetchone()
            actual=data.demo_analytics(c)["metrics"][0]
            self.assertEqual([actual[k] for k in ["service_quality","trust_security","digital_banking","loyalty"]],list(expected))
            self.assertEqual(sum(r["respondents"] for r in data.demo_analytics(c)["distribution"]),150)
            self.assertEqual(sum(r["reviews"] for r in data.demo_analytics(c)["sentiment"]),130)
            self.assertEqual(data.satisfaction(c),[])

    def test_preference_transaction_failure(self):
        self.complete()
        with application.get_db_connection() as c:
            before=fetch_preferences(c,self.user)[0]
        from onboarding import save_preferences
        class CommitFailure:
            def __init__(self,conn): self.conn=conn
            def __getattr__(self,name): return getattr(self.conn,name)
            def commit(self): raise Error("isolated commit failure")
        with patch("auth.save_preferences",side_effect=lambda conn,user,document:save_preferences(CommitFailure(conn),user,document)):
            self.assertEqual(self.post("/survey",{**self.answers,"service_quality":"1"}).status_code,503)
        with application.get_db_connection() as c:
            self.assertEqual(fetch_preferences(c,self.user)[0],before)

    def test_foreign_keys_and_primary_keys(self):
        self.complete()
        with application.get_db_connection() as c,c.cursor() as q:
            for sql,args in [("INSERT INTO sb_saved_banks(user_id,bank_id) VALUES(%s,'SB-999')",(self.user,)),
                             ("INSERT INTO user_preferences(user_id,responses) VALUES(%s,'{}')",(-999,)),
                             ("INSERT INTO user_preferences(user_id,responses) VALUES(%s,'{}')",(self.user,))]:
                with self.assertRaises(Error):
                    q.execute(sql,args)
                c.rollback()

    def test_demo_reset_disabled_for_ordinary_account(self):
        self.client.get("/logout")
        self.client.get("/forgot-password")
        with self.client.session_transaction() as s:
            token=s["csrf_token"]
        response=self.post("/forgot-password",dict(email=self.email,password="DifferentFixture123!",confirm_password="DifferentFixture123!"),token)
        self.assertEqual(response.status_code,200)
        with application.get_db_connection() as c,c.cursor() as q:
            q.execute("SELECT password FROM users WHERE id=%s",(self.user,))
            self.assertTrue(check_password_hash(q.fetchone()[0],self.password))

    def test_financial_fee_conditions_and_missing_values(self):
        x=engine_tests.EngineScenarios().financial_fixture()
        x["preferences"]["answers"]["preferences"]=["PREF_01","PREF_04"]
        for i,product in enumerate(x["products"]):
            x["fees"].append(engine_tests.proof("FEE_TERMS",product["bank_id"],product_id=product["product_id"],
                fee_id="FICTION-"+str(i),scope_type="PRODUCT",currency="PHP",effective_date="2026-01-01",
                expiration_date=None,conditions_raw="Same fictional terms",frequency_raw="Monthly",
                fee_schedule_raw="Same fictional service charge definition",fee_amount=i*10,maintaining_balance=i*100,
                disclosure_status="NUMERIC"))
        result=engine_tests.evaluate(x,today=engine_tests.TODAY)
        self.assertEqual(next(c["value"] for c in result["evaluated"][0]["criteria"] if c["key"]=="fees"),1)
        x["fees"][1]["conditions_raw"]="Different conditions"
        self.assertTrue(all(next(c["value"] for c in r["criteria"] if c["key"]=="fees") is None
                            for r in engine_tests.evaluate(x,today=engine_tests.TODAY)["evaluated"]))

