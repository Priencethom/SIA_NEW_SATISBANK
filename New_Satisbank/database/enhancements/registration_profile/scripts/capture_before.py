"""Capture unchanged UI using only a disposable database and fictional account."""
import json,os,sys
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT/"test_app_before"))
from app import app,get_db_connection,DB_CONFIG
if not DB_CONFIG["database"].startswith("satisbank_rp_test_"):raise RuntimeError("Disposable database required")
app.testing=True
client=app.test_client()
client.get("/register")
with client.session_transaction() as state:token=state["csrf_token"]
r=client.post("/register",data=dict(csrf_token=token,full_name="Academic Review Account",email="after-ui@example.invalid",password="A unique academic passphrase 2026!",confirm_password="A unique academic passphrase 2026!",terms="on"))
client.get("/survey")
with client.session_transaction() as state:token=state["csrf_token"]
r=client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001"],
    services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="4",trust_security="5",digital_banking="3",
    accessibility=["Mobile banking applications"]))
assert r.status_code==302
from browser_rp import browser_check
result=browser_check(app,client,OUT/"screenshots/before","before")
(OUT/"validation/browser_before.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Before UI assertions",sum(v is True for v in result.values()),"failures",sum(v is False for v in result.values()))
