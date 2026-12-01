import sys
from snapshot_nearby import snapshot,APP
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from nearby_tests import validate
from nearby_fixtures import tiles
if __name__=="__main__":
    with snapshot.isolated() as name:
        original=DB_CONFIG["database"];DB_CONFIG["database"]=name
        try:
            app.testing=True;client=app.test_client();client.get("/login")
            with client.session_transaction() as state:state["guest"]=True
            with tiles(app):validate(app,client)
        finally:DB_CONFIG["database"]=original
