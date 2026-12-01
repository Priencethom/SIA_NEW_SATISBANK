"""Guest-only local application rendering check; no record writes."""
import sys
from pathlib import Path
APP=Path(__file__).resolve().parents[4];sys.path.insert(0,str(APP))
from app import app
app.testing=True;client=app.test_client()
with client.session_transaction() as s:s["guest"]=True
response=client.get("/recommendations")
print("Recommendations guest status",response.status_code)
assert response.status_code==200
