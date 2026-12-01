"""Guest-only live HTTP check; session cookies stay in memory, no DB writes."""
from http.cookiejar import CookieJar
import json
from pathlib import Path
from urllib.request import build_opener,ProxyHandler,HTTPCookieProcessor
from urllib.parse import urlencode
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parents[1]
client=build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar()))
origin="http://127.0.0.1:5001"
with client.open(origin+"/login",timeout=15) as response:
    page=BeautifulSoup(response.read(),"html.parser")
token=page.select_one("input[name=csrf_token]")["value"]
with client.open(origin+"/guest",data=urlencode(dict(csrf_token=token)).encode(),timeout=15) as response:response.read()
results={}
for suffix in ("/bank-profile","/bank-profile?bank=SB-007"):
    with client.open(origin+suffix,timeout=15) as response:
        page=BeautifulSoup(response.read(),"html.parser")
        results[suffix]=dict(status=response.status,directory_count=len(page.select("[data-directory-entry]")),
            selected=bool(page.select_one("[data-selected-bank]")),ratings=len(page.select("[data-bp-rating]")))
checks=[results["/bank-profile"]["status"]==200,results["/bank-profile"]["directory_count"]==43,
    not results["/bank-profile"]["selected"],results["/bank-profile?bank=SB-007"]["selected"],
    results["/bank-profile?bank=SB-007"]["ratings"]==5]
(OUT/"validation/local_smoke.json").write_text(json.dumps(dict(passed=sum(checks),failed=sum(not c for c in checks),
    results=results,policy="Guest HTTP only; no live account, preference, saved-bank or operational data mutation."),indent=2),encoding="utf-8")
print("Current Bank Profile live HTTP checks",sum(checks),"passed;",sum(not c for c in checks),"failed")
if not all(checks):raise SystemExit(1)
