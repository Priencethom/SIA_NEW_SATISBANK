"""Authentication regression flow. Phase 5 runner supplies a disposable database."""
import os
import secrets
import unittest
os.environ['SATISBANK_DEMO_MODE']='1'
EMAIL='auth-test-'+secrets.token_hex(6)+'@example.invalid'
os.environ['SATISBANK_DEMO_EMAILS']=EMAIL
from app import app, get_db_connection, DB_CONFIG
from onboarding import ACCESS, load_catalog
from werkzeug.security import check_password_hash

class AuthIntegration(unittest.TestCase):
    def setUp(self):
        if not DB_CONFIG["database"].startswith(("satisbank_p5_test_", "satisbank_p4_test_", "satisbank_p6_test_", "satisbank_p7_test_", "satisbank_p8_test_", "satisbank_rp_test_")):
            self.skipTest("Use database/phase5/scripts/verify.py for an isolated database")
        self.client=app.test_client()
    def post(self,path,data=None):
        self.client.get('/login')
        with self.client.session_transaction() as state: token=state['csrf_token']
        return self.client.post(path,data={'csrf_token':token,**(data or {})})
    def test_full_flow(self):
        for page in ['/login','/register','/forgot-password','/privacy-policy','/terms-and-conditions']:
            self.assertEqual(self.client.get(page).status_code,200)
        self.assertEqual(self.client.post('/guest').status_code,400)
        self.post('/guest')
        for page in ['/dashboard','/comparison','/analytics','/bank-profile','/nearby-banks','/how-it-works']:
            self.assertEqual(self.client.get(page).status_code,200,page)
        for page in ['/profile','/save-banks','/survey']:
            self.assertEqual(self.client.get(page).status_code,302,page)
        data=dict(full_name='Temporary Auth Test',address='Fictional Barangay, Asingan, Pangasinan',email=EMAIL,password='TestPassword123!',confirm_password='TestPassword123!',terms='on')
        self.assertIn(b'Passwords must match',self.post('/register',{**data,'confirm_password':'no'}).data)
        response=self.post('/register',data)
        self.assertTrue(response.location.endswith('/survey'))
        self.assertTrue(self.client.get('/dashboard').location.endswith('/survey'))
        self.assertEqual(self.client.get('/survey').status_code,200)
        self.assertIn(b'Please complete',self.post('/survey',{}).data)
        with get_db_connection() as conn:
            catalog=load_catalog(conn)
        answers=dict(intent='save',client_type='existing',current_banks=[next(iter(catalog.banks))],services=[next(iter(catalog.services))],preferences=[next(iter(catalog.priorities))],service_quality='4',trust_security='5',digital_banking='3',accessibility=[ACCESS[0]])
        self.assertTrue(self.post('/survey',answers).location.endswith('/dashboard'))
        self.assertEqual(self.client.get('/dashboard').status_code,200)
        self.assertEqual(self.client.get('/profile').status_code,200)
        self.client.get('/logout')
        self.assertIn(b'already exists',self.post('/register',data).data)
        self.assertIn(b'Invalid email or password',self.post('/login',dict(email=EMAIL,password='wrong')).data)
        self.assertTrue(self.post('/login',dict(email=EMAIL,password=data['password'],remember='on')).location.endswith('/dashboard'))
        with self.client.session_transaction() as state:self.assertTrue(state.permanent)
        self.client.get('/logout')
        conn=get_db_connection();cursor=conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE email=%s',(EMAIL,));user=cursor.fetchone()
        self.assertTrue(check_password_hash(user['password'],data['password']))
        cursor.execute('UPDATE users SET is_demo=1 WHERE email=%s',(EMAIL,));conn.commit();cursor.close();conn.close()
        self.assertTrue(self.post('/forgot-password',dict(email=EMAIL,password='NewPassword123!',confirm_password='NewPassword123!')).location.endswith('/login'))
        self.assertTrue(self.post('/login',dict(email=EMAIL,password='NewPassword123!')).location.endswith('/dashboard'))
    def tearDown(self):
        conn=get_db_connection();cursor=conn.cursor();cursor.execute('DELETE FROM users WHERE email=%s',(EMAIL,));conn.commit();cursor.close();conn.close()
if __name__=='__main__':unittest.main()
