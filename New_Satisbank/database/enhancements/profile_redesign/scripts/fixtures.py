"""Isolated fictional account/preference fixtures, never inserted into the live database."""
import sys,secrets
from werkzeug.security import generate_password_hash
from werkzeug.datastructures import MultiDict
from snapshot_profile import snapshot,APP
sys.path.insert(0,str(APP))
from onboarding import load_catalog,read_form,validate,saved_document,save_preferences
PASSWORD="isolated-"+secrets.token_urlsafe(24)
def create(name,kind="existing",address="Fictional Barangay, Asingan, Pangasinan",full_name="Profile Test Account",email=None):
    assert name.startswith("satisbank_rp_test_")
    email=email or "profile-"+secrets.token_hex(5)+"@example.invalid"
    with snapshot.connection(name) as db,db.cursor() as cur:
        cur.execute("INSERT INTO users(username,full_name,address,email,password,onboarding_completed,session_version) VALUES(%s,%s,%s,%s,%s,1,1)",
            ("profile-"+secrets.token_hex(5),full_name,address,email,generate_password_hash(PASSWORD)))
        user=cur.lastrowid;db.commit()
        if kind in ("existing","prospective"):
            catalog=load_catalog(db)
            f=MultiDict(dict(client_type=kind,current_banks=["SB-001","SB-002","Other"],other_bank="Fictional Community Bank",
                services=["SVC_SAVINGS","SVC_CHECKING","Other"],other_service="Fictional Remittance Service",preferences=list(catalog.priorities)[:2],
                service_quality="4",trust_security="5",digital_banking="3",accessibility=["Physical bank branches","Mobile banking applications"]))
            if kind=="prospective":
                f=MultiDict(dict(client_type="prospective",services=["Not sure yet"],preferences=list(catalog.priorities)[:1],service_quality="1",trust_security="2",digital_banking="5",accessibility=["No specific preference"]))
            answer=read_form(f,dict(current_banks=[],services=[],preferences=[],accessibility=[]))
            assert not validate(answer,catalog,f)
            save_preferences(db,user,saved_document(answer,{},catalog))
    return user,email
def client_for(app,user,version=1):
    client=app.test_client();client.get("/login")
    with client.session_transaction() as s:s.update(user_id=user,user="Profile Test Account",session_version=version)
    return client
