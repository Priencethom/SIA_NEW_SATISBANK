"""Guest-only live HTTP checks. No live account, preference or bank writes."""
from http.cookiejar import CookieJar
import json,time
from pathlib import Path
from urllib.request import build_opener,ProxyHandler,HTTPCookieProcessor
from urllib.parse import urlencode
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parents[1]
checks={};times=[]
for port in (5000,5001):
    client=build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar()));origin=f"http://127.0.0.1:{port}"
    with client.open(origin+"/login",timeout=15) as response:page=BeautifulSoup(response.read(),"html.parser")
    token=page.select_one("input[name=csrf_token]")["value"]
    with client.open(origin+"/guest",data=urlencode(dict(csrf_token=token)).encode(),timeout=15) as response:response.read()
    for state,path in [("verified","/analytics"),("synthetic","/analytics?classification=synthetic"),("bsp","/analytics?source=bsp"),
        ("prospective","/analytics?classification=synthetic&respondent=Prospective"),
        ("service","/analytics?classification=synthetic&service=SVC_SAVINGS")]:
        start=time.perf_counter()
        with client.open(origin+path,timeout=15) as response:page=BeautifulSoup(response.read(),"html.parser");status=response.status
        times.append(dict(port=port,state=state,elapsed_ms=round((time.perf_counter()-start)*1000,2)))
        prefix=f"{port} {state} "
        checks[prefix+"HTTP 200"]=status==200
        checks[prefix+"all thirteen sections"]=len(set(n for e in page.select("[data-analytics-section]") for n in e["data-analytics-section"].split()))==13
        checks[prefix+"44 bank choices and 18 service choices"]=len(page.select("#analytics-bank option"))==44 and len(page.select("#analytics-service option"))==18
        checks[prefix+"correct demo boundary"]=bool(page.select("[data-demo-banner]"))==(state in ("synthetic","prospective","service"))
        if state=="prospective":checks[prefix+"actual satisfaction unavailable"]=all("N/A" in e.get_text() for e in page.select(".ana-rating-value")[:5])
        if state=="service":checks[prefix+"unsupported survey service explained"]="no supported service" in page.get_text()
    for path in ["/static/js/analytics.js","/static/css/3-analytics/analytics.css","/static/css/3-analytics/bootstrap-grid.scoped.css"]:
        with client.open(origin+path,timeout=15) as response:checks[f"{port} serves "+path]=response.status==200
    with client.open(origin+"/comparison",timeout=15) as response:
        page=BeautifulSoup(response.read(),"html.parser")
        checks[f"{port} Comparison search removal preserved"]=not page.select("[data-bank-search],.comp-search-icon")
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,timings=times,
    policy="Guest cookies held only in memory. Live records read, never modified. Timings are local sequential warm/cold request observations, not a load-capacity guarantee.")
(OUT/"validation/local_smoke.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Live HTTP",result["passed"],"passed;",result["failed"],"failed")
print("Analytics local response range ms",min(t["elapsed_ms"] for t in times),max(t["elapsed_ms"] for t in times))
if result["failed"]:raise SystemExit(1)
