import sys
from snapshot_nearby import snapshot,APP
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from nearby_fixtures import tiles
from populated_browser import capture_populated
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;app.testing=True
    client=app.test_client();client.get("/login")
    with client.session_transaction() as state:state["guest"]=True
    with tiles(app):capture_populated(app,client)
