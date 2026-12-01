"""All mutating checks run only inside a disposable restored database."""
import json, sys
from pathlib import Path
from snapshot_dashboard import snapshot, OUT, APP
from browser_dashboard import capture
sys.path.insert(0,str(APP))
from app import app, DB_CONFIG
phase = sys.argv[1]
with snapshot.isolated() as name:
    assert name.startswith("satisbank_rp_test_")
    original = DB_CONFIG["database"]; DB_CONFIG["database"] = name
    try:
        app.testing=True
        client=app.test_client(); client.get("/register")
        with client.session_transaction() as state: token=state["csrf_token"]
        password="A unique academic passphrase 2026!"
        r=client.post("/register",data=dict(csrf_token=token,full_name="Academic Review Account",
            address="Fictional locality, Pangasinan",email="dashboard-review@example.invalid",
            password=password,confirm_password=password,terms="on"))
        assert r.status_code==302
        client.get("/survey")
        with client.session_transaction() as state:token=state["csrf_token"]
        r=client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",
            current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=["PREF_01"],
            service_quality="4",trust_security="5",digital_banking="3",accessibility=["Mobile banking applications"]))
        assert r.status_code==302
        result=capture(app,client,OUT/"screenshots"/phase,phase)
        (OUT/"validation").mkdir(exist_ok=True)
        (OUT/"validation"/(phase+"_browser.json")).write_text(json.dumps(result,indent=2),encoding="utf-8")
        print(phase,"browser checks",result["passed"],"passed;",result["failed"],"failed")
        if phase!="before":
            from functional_tests import validate
            validate(app,client,OUT)
        if result["failed"]:raise SystemExit(1)
    finally: DB_CONFIG["database"]=original
