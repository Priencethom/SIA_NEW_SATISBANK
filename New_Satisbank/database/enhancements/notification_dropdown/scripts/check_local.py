"""Current local checkout: guest header and JSON guards only, no live account mutation."""
import json
from urllib.request import urlopen,Request,build_opener,HTTPCookieProcessor
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from bs4 import BeautifulSoup
from snapshot_notifications import OUT,APP
checks={}
for port in (5000,5001):
    base=f"http://127.0.0.1:{port}";opener=build_opener(HTTPCookieProcessor(CookieJar()))
    with opener.open(base+"/login",timeout=10) as r:page=BeautifulSoup(r.read(),"html.parser")
    token=page.select_one('input[name="csrf_token"]')["value"]
    body=__import__("urllib.parse",fromlist=["urlencode"]).urlencode(dict(csrf_token=token)).encode()
    with opener.open(Request(base+"/guest",data=body),timeout=10) as r:
        page=BeautifulSoup(r.read(),"html.parser");checks[f"{port} header renders current component"]=bool(page.select("[data-notifications-list]"))
    for file in ("static/js/notifications.js","static/css/components/_header.css","static/css/components/_sidebar.css"):
        with opener.open(base+"/"+file,timeout=10) as r:checks[f"{port} exact asset {file}"]=r.read()==(APP/file).read_bytes()
    try:opener.open(base+"/notifications",timeout=10);guard=False
    except HTTPError as e:guard=e.code==401
    checks[f"{port} guest JSON ownership guard"]=guard
r=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,scope="Existing session-only guest action, no live account or notification creation. Persistence remains gated off.")
(OUT/"validation/local_results.json").write_text(json.dumps(r,indent=2),encoding="utf-8")
print("Current local checkout",r["passed"],"passed;",r["failed"],"failed")
if r["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
