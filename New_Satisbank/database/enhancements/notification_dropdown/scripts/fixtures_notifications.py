"""Only fictional accounts/events in a protected-backup disposable restore."""
import sys,secrets
from werkzeug.datastructures import MultiDict
from bs4 import BeautifulSoup
from snapshot_notifications import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG,get_db_connection
PASSWORD="isolated-"+secrets.token_urlsafe(24)

def migrate(name):
    assert name.startswith("satisbank_rp_test_")
    with snapshot.connection(name) as db,db.cursor() as cur:
        cur.execute((OUT/"migrations/001_notifications.proposed.sql").read_text(encoding="utf-8"));db.commit()

def csrf(client,path="/dashboard"):
    client.get(path)
    with client.session_transaction() as s:return s.get("csrf_token","")

def post(client,path,values):
    token=csrf(client,"/survey" if path=="/survey" else "/login" if path=="/register" else "/profile")
    data=MultiDict(values);data["csrf_token"]=token
    return client.post(path,data=data)

def register():
    c=app.test_client();email="notif-"+secrets.token_hex(6)+"@example.invalid"
    values=dict(full_name="Notification Test",address="Isolated Fixture Address",email=email,password=PASSWORD,confirm_password=PASSWORD,terms="on")
    r=post(c,"/register",values)
    assert r.status_code==302
    with c.session_transaction() as s:uid=s["user_id"]
    return c,uid,email

def answers(**changes):
    values=dict(client_type="prospective",services=["Not sure yet"],preferences=["PREF_01"],service_quality="4",trust_security="5",digital_banking="3",accessibility=["No specific preference"],intent="save")
    values.update(changes);return values

def complete(c):
    r=post(c,"/survey",answers());assert r.status_code==302

def profile_change(uid,index):
    from account_profile import save_personal
    with app.app_context(),get_db_connection() as db,db.cursor(dictionary=True) as cur:
        cur.execute("SELECT session_version,email,full_name FROM users WHERE id=%s",(uid,));row=cur.fetchone()
        result=save_personal(db,uid,row["session_version"],dict(full_name=row["full_name"],email=row["email"],address="Isolated Fixture Address "+str(index)))
        assert not result[1]
