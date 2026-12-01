"""Final public report/link/hash/screenshot/source syntax and result checks."""
import sys,json,csv,re,hashlib,subprocess
from PIL import Image
from snapshot_notifications import APP,OUT
V=OUT/"validation";checks={}
items=json.loads((V/"deliverable_paths.json").read_text(encoding="utf-8"))
checks["all 25 requested categories"]=len(items)==25 and {x["number"] for x in items}==set(range(1,26))
for x in items:checks["category "+str(x["number"])]=(OUT/x["path"]).is_file()
for p in OUT.glob("*.md"):
    text=p.read_text(encoding="utf-8");checks["report UTF8 no BOM "+p.name]="\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
    for link in re.findall(r"\]\(([^)]+)\)",text):
        if not link.startswith(("https://","http://","#")):checks[p.name+" link "+link]=(p.parent/link).exists()
for x in csv.DictReader((OUT/"modified_file_inventory.csv").open(encoding="utf-8")):
    checks["actual source hash "+x["path"]]=hashlib.sha256((APP/x["path"]).read_bytes()).hexdigest()==x["after_sha256"]
for x in csv.DictReader((OUT/"screenshot_inventory.csv").open(encoding="utf-8")):
    p=OUT/x["path"]
    with Image.open(p) as im:size=im.size;im.verify()
    checks["PNG readable/hash "+x["path"]]=size==(int(x["width"]),int(x["height"])) and hashlib.sha256(p.read_bytes()).hexdigest()==x["sha256"]
for n in ("functional_results","security_results","schema_results","regression_cases","engine_results","encoding_results","browser_results","integrity_after","local_results"):
    d=json.loads((V/(n+".json")).read_text(encoding="utf-8"));checks["final passing suite "+n]=d["failed"]==0
for p in [APP/"notification_service.py",APP/"notification_routes.py",APP/"app.py",APP/"auth.py",APP/"onboarding.py",APP/"account_profile.py",*list((OUT/"scripts").glob("*.py"))]:
    compile(p.read_bytes(),str(p),"exec");checks["Python valid "+p.name]=True
rjs=subprocess.run(["node","--check",str(APP/"static/js/notifications.js")],capture_output=True,text=True)
checks["JavaScript syntax valid"]=rjs.returncode==0
checks["no protected backups/env in review docs"]=not any(p.is_file() and (p.suffix==".dpapi" or p.name.startswith(".env")) for p in OUT.rglob("*"))
for p in OUT.rglob("*"):
    if p.is_file() and p.suffix in (".json",".md",".csv",".txt"):
        text=p.read_text(encoding="utf-8")
        checks["no credential contents "+p.relative_to(OUT).as_posix()]=not re.search(r"(?m)^-----BEGIN (?:RSA )?PRIVATE KEY-----|scrypt:\d+:\d+:\d+\$[A-Za-z0-9]{10,}\$|pbkdf2:sha256:\d+\$[A-Za-z0-9]{10,}\$|^(?:SESSION_SECRET|DB_PASSWORD)\s*=\s*[^\s]+",text)
report=(OUT/"NOTIFICATION_DROPDOWN_REPORT.md").read_text(encoding="utf-8")
checks["approval pending explicit"]="has not been created" in report and "pending explicit schema approval" in report
checks["dataset exception acknowledged"]=json.loads((V/"dataset_reorganization.json").read_text(encoding="utf-8"))["confirmed_by_user"]
r=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,scope="Protected backup and real private account records not exported. SQL files are proposed DDL/rollback only; not database dumps. Initial harness attempt remains disclosed.")
(V/"deliverables_validation.json").write_text(json.dumps(r,indent=2),encoding="utf-8")
print("Notification deliverables",r["passed"],"passed;",r["failed"],"failed")
if r["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
