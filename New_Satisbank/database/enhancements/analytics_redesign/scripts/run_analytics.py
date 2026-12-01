"""All account setup and mutating regressions use a disposable restored database."""
import sys
from snapshot_analytics import snapshot,OUT,APP
from analytics_browser import capture
from app import app,DB_CONFIG
phase=sys.argv[1]
with snapshot.isolated() as name:
    assert name.startswith("satisbank_rp_test_")
    original=DB_CONFIG["database"];DB_CONFIG["database"]=name
    try:
        app.testing=True
        client=app.test_client();client.get("/register")
        with client.session_transaction() as state:token=state["csrf_token"]
        password="A unique academic passphrase 2026!"
        assert client.post("/register",data=dict(csrf_token=token,full_name="Academic Review Account",address="Fictional locality, Pangasinan",email="analytics-review@example.invalid",password=password,confirm_password=password,terms="on")).status_code==302
        client.get("/survey")
        with client.session_transaction() as state:token=state["csrf_token"]
        assert client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="4",trust_security="5",digital_banking="3",accessibility=["Mobile banking applications"])).status_code==302
        result=capture(app,client,phase)
        if phase!="before":
            sys.path.insert(0,str(OUT/"scripts"))
            from analytics_tests import validate
            validate(app,client)
            from populated_browser import capture_populated
            capture_populated(app,client)
            from structural_checks import validate_structure
            validate_structure(app,client)
        if result["failed"]:raise SystemExit(1)
    finally:DB_CONFIG["database"]=original
