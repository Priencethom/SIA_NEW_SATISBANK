"""Guest-only live HTTP smoke check: cookies in memory, no account or DB writes."""
from http.cookiejar import CookieJar
import json
from pathlib import Path
from urllib.request import build_opener,HTTPCookieProcessor,ProxyHandler
from urllib.parse import urlencode
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parents[1]
client=build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar()))
origin="http://127.0.0.1:5001"
with client.open(origin+"/login",timeout=15) as response:
    page=BeautifulSoup(response.read(),"html.parser")
token=page.select_one("input[name=csrf_token]")["value"]
with client.open(origin+"/guest",data=urlencode({"csrf_token":token}).encode(),timeout=15) as response:
    status=response.status
    html=response.read()
result=dict(status=status,guest_dashboard_current=status==200 and b"js/dashboard.js" in html,
    all_sections=all(f'data-section="{i}"'.encode() in html for i in range(1,12)),
    policy="Guest cookie only; no live user, preference or banking records created or modified.")
(OUT/"validation/local_smoke.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Current local Dashboard HTTP status",status,"all sections",result["all_sections"])
if not result["guest_dashboard_current"] or not result["all_sections"]:raise SystemExit(1)
