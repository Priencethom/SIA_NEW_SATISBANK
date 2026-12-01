"""Temporary accounts and records, exclusively inside a disposable restore."""
import secrets
from werkzeug.security import generate_password_hash
from snapshot_bookmarks import snapshot
PASSWORD="Fictional academic bookmark passphrase 2026!"
def create(dbname,populated=False):
    assert dbname.startswith("satisbank_rp_test_")
    with snapshot.connection(dbname) as db,db.cursor() as cur:
        email="bookmark-"+secrets.token_hex(5)+"@example.invalid"
        cur.execute("INSERT INTO users(username,full_name,email,password,onboarding_completed,session_version) VALUES(%s,'Bookmark Test Account',%s,%s,1,1)",("bookmark-"+secrets.token_hex(5),email,generate_password_hash(PASSWORD)))
        user=cur.lastrowid
        if populated:
            for bank in ("SB-001","SB-002","SB-006"):
                cur.execute("INSERT INTO sb_saved_banks(user_id,bank_id) VALUES(%s,%s)",(user,bank))
            for banks,service,name in [(("SB-002","SB-001"),None,"Fictional two-bank review"),(("SB-006","SB-001","SB-002"),"SVC_SAVINGS","Fictional three-bank review")]:
                cur.execute("INSERT INTO sb_saved_comparisons(user_id,bank_1,bank_2,bank_3,service_id,comparison_name,created_at,updated_at) VALUES(%s,%s,%s,%s,%s,%s,UTC_TIMESTAMP(),UTC_TIMESTAMP())",(user,banks[0],banks[1],banks[2] if len(banks)==3 else None,service,name))
        db.commit()
    return user,email
def client_for(app,user):
    c=app.test_client();c.get("/login")
    with c.session_transaction() as s:s.update(user_id=user,user="Bookmark Test Account",session_version=1)
    return c
