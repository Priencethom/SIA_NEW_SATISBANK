"""Guest-only live HTTP check; no live account/preference/saved-comparison writes."""
from http.cookiejar import CookieJar
import json
from pathlib import Path
from urllib.request import build_opener,ProxyHandler,HTTPCookieProcessor
from urllib.parse import urlencode
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parents[1]
client=build_opener(ProxyHandler({}),HTTPCookieProcessor(CookieJar()));origin="http://127.0.0.1:5001"
with client.open(origin+"/login",timeout=15) as response:page=BeautifulSoup(response.read(),"html.parser")
token=page.select_one("input[name=csrf_token]")["value"]
with client.open(origin+"/guest",data=urlencode(dict(csrf_token=token)).encode(),timeout=15) as response:response.read()
checks={}
for name,path,count in [("initial","/comparison",0),("two","/comparison?bank=SB-007&bank=SB-009",2),
    ("three","/comparison?bank=SB-006&bank=SB-009&bank=SB-020&service=SVC_SAVINGS",3)]:
    with client.open(origin+path,timeout=15) as response:page=BeautifulSoup(response.read(),"html.parser");status=response.status
    checks[name+" response"]=status==200
    checks[name+" bank count"]=len(page.select("[data-comp-bank-card]"))==count
    checks[name+" canonical categories"]=len(page.select("#comparison-service option"))==18
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    policy="Guest cookies held in memory only; live records are read, never modified.")
(OUT/"validation/local_smoke.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Live Comparison HTTP checks",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise SystemExit(1)
