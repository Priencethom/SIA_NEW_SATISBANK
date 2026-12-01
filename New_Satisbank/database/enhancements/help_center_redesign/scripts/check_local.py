"""Check current loopback checkout through existing guest session; no account write."""
import json,requests
from bs4 import BeautifulSoup
from snapshot_help import OUT
checks={}
for port in (5000,5001):
    url=f"http://127.0.0.1:{port}";client=requests.Session()
    r=client.get(url+"/help-support",allow_redirects=False,timeout=10)
    checks[f"{port} anonymous guard"]=r.status_code==302 and "/login" in r.headers.get("Location","")
    r=client.get(url+"/login",timeout=10);page=BeautifulSoup(r.content,"html.parser")
    token=page.select_one('input[name="csrf_token"]')["value"]
    r=client.post(url+"/guest",data={"csrf_token":token},allow_redirects=False,timeout=10)
    checks[f"{port} existing guest route"]=r.status_code==302
    r=client.get(url+"/help-support",timeout=10)
    page=BeautifulSoup(r.content,"html.parser")
    checks[f"{port} current redesigned content"]=r.status_code==200 and bool(page.select("[data-help-root]"))
    checks[f"{port} current config rendered"]=page.select_one("[data-help-coverage]").get_text()=="70%"
    checks[f"{port} scoped stylesheet served"]=client.get(url+"/static/css/support/help_center.css",timeout=10).status_code==200
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,scope="Existing local session-only guest action, no account/DB mutation. No secrets or cookies exported.")
(OUT/"validation/local_startup_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Local checkout",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
