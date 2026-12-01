"""Comparison tests restore a protected backup only into a disposable database."""
import sys
from snapshot_comparison import snapshot,OUT,APP
from browser_comparison import capture
from app import app,DB_CONFIG
phase=sys.argv[1]
with snapshot.isolated() as name:
    assert name.startswith("satisbank_rp_test_")
    original=DB_CONFIG["database"];DB_CONFIG["database"]=name
    try:
        if phase!="before":
            with snapshot.connection(name) as db,db.cursor() as cur:
                cur.execute((OUT/"migrations/001_saved_comparisons.proposed.sql").read_text());db.commit()
        app.testing=True
        client=app.test_client();client.get("/register")
        with client.session_transaction() as state:token=state["csrf_token"]
        password="A unique academic passphrase 2026!"
        response=client.post("/register",data=dict(csrf_token=token,full_name="Academic Review Account",address="Fictional locality, Pangasinan",
            email="comparison-review@example.invalid",password=password,confirm_password=password,terms="on"))
        assert response.status_code==302
        client.get("/survey")
        with client.session_transaction() as state:token=state["csrf_token"]
        response=client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",current_banks=["SB-001"],
            services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="4",trust_security="5",digital_banking="3",accessibility=["Mobile banking applications"]))
        assert response.status_code==302
        if phase=="debug":
            from browser_comparison import browser
            sys.path.insert(0,str(OUT/"scripts"))
            from comparison_interactions import interactions
            import json
            with browser(app,client) as (command,js,nav):
                command("Page.bringToFront")
                command("Emulation.setFocusEmulationEnabled",enabled=True)
                command("Emulation.setDeviceMetricsOverride",width=360,height=800,deviceScaleFactor=1,mobile=True)
                print(json.dumps(interactions(command,js,nav,OUT/"screenshots/after"),indent=2))
            raise SystemExit(0)
        result=capture(app,client,phase)
        if phase!="before":
            sys.path.insert(0,str(OUT/"scripts"))
            from comparison_tests import validate
            validate(app,client)
        if result["failed"]:raise SystemExit(1)
    finally:DB_CONFIG["database"]=original
