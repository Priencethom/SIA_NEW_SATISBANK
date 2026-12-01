"""Create fictional users only in an independently restored disposable database."""
import sys
from snapshot_recommendations import snapshot,OUT,APP
from browser_recommendations import capture
from app import app,DB_CONFIG
def post(client,path,data):
    client.get(path)
    with client.session_transaction() as state:token=state["csrf_token"]
    return client.post(path,data=dict(csrf_token=token,**data))
def accounts():
    result={}
    for kind,label in [("existing","Existing Review Client"),("prospective","Prospective Review Client")]:
        client=app.test_client()
        response=post(client,"/register",dict(full_name=label,address="Fictional academic locality, Pangasinan",
            email=kind+"-recommendations@example.invalid",password="A unique academic passphrase 2026!",confirm_password="A unique academic passphrase 2026!",terms="on"))
        assert response.status_code==302
        answers=dict(intent="save",client_type=kind,services=["SVC_SAVINGS"],preferences=["PREF_01"],
            service_quality="4",trust_security="5",digital_banking="3",accessibility=["Mobile banking applications"])
        if kind=="existing":answers["current_banks"]=["SB-001","SB-002"]
        assert post(client,"/survey",answers).status_code==302
        result[kind]=client
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as state:state["guest"]=True
    result["guest"]=guest
    return result
if __name__=="__main__":
    phase=sys.argv[1]
    with snapshot.isolated() as name:
        original=DB_CONFIG["database"];DB_CONFIG["database"]=name
        try:
            app.testing=True;clients=accounts()
            result=capture(app,clients,phase)
            if phase!="before":
                from recommendations_tests import validate
                validate(app,clients,post)
                from populated_browser import capture_populated
                capture_populated(app,clients["existing"])
            if result["failed"]:raise SystemExit(1)
        finally:DB_CONFIG["database"]=original
