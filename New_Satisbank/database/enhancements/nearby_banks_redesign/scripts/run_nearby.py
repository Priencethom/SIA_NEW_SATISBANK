"""Read-only UI fixtures; mutating original regressions run separately in disposable DBs."""
import sys
from snapshot_nearby import snapshot,OUT,APP
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from browser_nearby import capture
if __name__=="__main__":
    phase=sys.argv[1]
    with snapshot.isolated() as name:
        original=DB_CONFIG["database"];DB_CONFIG["database"]=name
        try:
            app.testing=True;client=app.test_client();client.get("/login")
            with client.session_transaction() as state:state["guest"]=True
            if phase=="before":result=capture(app,client,phase)
            else:
                from nearby_fixtures import tiles
                from nearby_tests import validate
                from populated_browser import capture_populated
                with tiles(app):result=capture(app,client,phase);validate(app,client);capture_populated(app,client)
            if result["failed"]:raise SystemExit(1)
        finally:DB_CONFIG["database"]=original
