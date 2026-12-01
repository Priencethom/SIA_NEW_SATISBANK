"""Guest-only HTTP read checks on the live checkout; no live data mutation."""
from http.cookiejar import CookieJar
import json,time
from pathlib import Path
from urllib.request import build_opener,ProxyHandler,HTTPCookieProcessor
from urllib.parse import urlencode
from urllib.error import HTTPError
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parents[1];checks={};timings=[]
for port in (5000,5001):
    opener=build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar()));origin=f"http://127.0.0.1:{port}"
    with opener.open(origin+"/login",timeout=15) as response:page=BeautifulSoup(response.read(),"html.parser")
    token=page.select_one("input[name=csrf_token]")["value"]
    with opener.open(origin+"/guest",data=urlencode(dict(csrf_token=token)).encode(),timeout=15) as response:response.read()
    for name,path in [("default","/recommendations"),("search","/recommendations?q=ASENSO"),
        ("service","/recommendations?service=SVC_SAVINGS"),("sort","/recommendations?sort=za"),("rating","/recommendations?rating=4.5")]:
        start=time.perf_counter()
        with opener.open(origin+path,timeout=15) as response:raw=response.read();page=BeautifulSoup(raw,"html.parser");status=response.status
        timings.append(dict(port=port,state=name,elapsed_ms=round((time.perf_counter()-start)*1000,2)))
        key=f"{port} {name} "
        checks[key+"HTTP 200"]=status==200
        checks[key+"original 43 bank and 17 service choices"]=len(page.select("#rec-bank option"))==44 and len(page.select("#rec-service option"))==18
        checks[key+"guest has no private preference summary"]=not page.select(".rec-preferences-grid")
        checks[key+"all thirteen requirements"]=len(set(n for e in page.select("[data-rec-section]") for n in e["data-rec-section"].split()))==13
        checks[key+"no synthetic or invented recommended banks"]=not page.select("[data-rec-bank]")
        checks[key+"no BOM or literal marker"]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in raw.decode("utf-8") and "\u00ef\u00bb\u00bf" not in raw.decode("utf-8")
    for path in ["/static/js/recommendations.js","/static/css/4-recommendations/recommendations.css","/static/css/4-recommendations/bootstrap-grid.scoped.css"]:
        with opener.open(origin+path,timeout=15) as response:checks[f"{port} asset "+path]=response.status==200
    for path in ["/dashboard","/comparison","/analytics","/bank-profile","/nearby-banks","/how-it-works"]:
        with opener.open(origin+path,timeout=15) as response:checks[f"{port} preserved module "+path]=response.status==200
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,timings=timings,
    policy="Guest activation sets only a client-side signed cookie; remaining checks are GET. No live account, preference, bookmark or schema changes.")
(OUT/"validation/local_smoke.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Live HTTP Recommendations",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise SystemExit(1)
