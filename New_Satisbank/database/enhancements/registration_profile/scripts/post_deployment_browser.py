"""Capture enhanced UI and interactions for a fictional isolated account."""
import json,sys
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT/"test_app"))
from app import app,DB_CONFIG
if not DB_CONFIG["database"].startswith("satisbank_rp_test_"):raise RuntimeError("Disposable DB required")
app.testing=True
client=app.test_client();client.get("/register")
with client.session_transaction() as state:token=state["csrf_token"]
password="A unique academic passphrase 2026!"
r=client.post("/register",data=dict(csrf_token=token,full_name="Academic Review Account",address="Fictional Barangay, Asingan, Pangasinan",email="after-ui@example.invalid",password=password,confirm_password=password,terms="on"))
assert r.status_code==302
client.get("/survey")
with client.session_transaction() as state:token=state["csrf_token"]
r=client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001"],
    services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="4",trust_security="5",digital_banking="3",
    accessibility=["Mobile banking applications"]))
assert r.status_code==302
from browser_rp import browser_check
result=browser_check(app,client,OUT/"screenshots/after","after")
(OUT/"validation/post_deployment_browser_results.json").write_text(json.dumps(dict(browser="Microsoft Edge, headless, temporary profile",viewports=["1366x768","768x1024","390x844","360x800"],passed=sum(v is True for v in result.values()),failed=sum(v is False for v in result.values()),checks=result),indent=2),encoding="utf-8")
print("After UI assertions",sum(v is True for v in result.values()),"failures",sum(v is False for v in result.values()))
raise SystemExit(any(v is False for v in result.values()))
