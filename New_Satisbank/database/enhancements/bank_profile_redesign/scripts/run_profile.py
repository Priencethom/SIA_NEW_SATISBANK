"""Restore the protected baseline to a disposable DB; never mutate the live DB."""
import json,sys
from snapshot_bank_profile import snapshot,OUT,APP
from browser_profile import capture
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
        response=client.post("/register",data=dict(csrf_token=token,full_name="Academic Review Account",
            address="Fictional locality, Pangasinan",email="bank-profile-review@example.invalid",
            password=password,confirm_password=password,terms="on"))
        assert response.status_code==302
        client.get("/survey")
        with client.session_transaction() as state:token=state["csrf_token"]
        response=client.post("/survey",data=dict(csrf_token=token,intent="save",client_type="existing",
            current_banks=["SB-001"],services=["SVC_SAVINGS"],preferences=["PREF_01"],service_quality="4",
            trust_security="5",digital_banking="3",accessibility=["Mobile banking applications"]))
        assert response.status_code==302
        result=capture(app,client,phase)
        if phase!="before":
            sys.path.insert(0,str(OUT/"scripts"))
            from functional_tests import validate
            validate(app,client)
        if result["failed"]:raise SystemExit(1)
    finally:DB_CONFIG["database"]=original
