"""GET-only guest verification on both existing local app ports."""
from http.cookiejar import CookieJar
import json
from pathlib import Path
from urllib.request import build_opener,ProxyHandler,HTTPCookieProcessor
from urllib.parse import urlencode
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parent
checks={}
for port in (5000,5001):
    client=build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar()));origin=f"http://127.0.0.1:{port}"
    with client.open(origin+"/login",timeout=15) as response:soup=BeautifulSoup(response.read(),"html.parser")
    # Existing guest activation sets only a signed client-side session cookie.
    token=soup.select_one("input[name=csrf_token]")["value"]
    with client.open(origin+"/guest",data=urlencode(dict(csrf_token=token)).encode(),timeout=15) as response:response.read()
    for path in ["/dashboard","/comparison","/analytics","/recommendations","/bank-profile","/nearby-banks","/how-it-works","/help-support"]:
        with client.open(origin+path,timeout=15) as response:raw=response.read();status=response.status
        text=raw.decode("utf-8");key=f"{port} {path}"
        checks[key+" HTTP 200"]=status==200
        checks[key+" no byte BOM Unicode BOM or literal mojibake"]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
        checks[key+" DOCTYPE first"]=text.lstrip().lower().startswith("<!doctype html>")
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    policy="Existing guest POST sets client-only session; all application page checks are GET. No account, preference, research, schema or dataset writes.")
(OUT/"live_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Live encoding checks",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise SystemExit(1)
