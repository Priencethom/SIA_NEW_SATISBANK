"""Local report links, source hashes, screenshots and sanitized validation inventory."""
import csv,json,re,hashlib,subprocess
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
checks={};broken=[]
for p in OUT.glob("*.md"):
    raw=p.read_bytes();body=raw.decode("utf-8")
    checks["UTF8 no markers "+p.name]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in body and "\u00ef\u00bb\u00bf" not in body
    for link in re.findall(r"\]\(([^)]+)\)",body):
        if "://" not in link and not link.startswith("#") and not (p.parent/link.split("#")[0]).exists():broken.append((p.name,link))
checks["all local documentation links resolve"]=not broken
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8") as f:inventory=list(csv.DictReader(f))
checks["eight application files included"]=len(inventory)==8 and all((APP/r["path"]).exists() for r in inventory)
checks["actual source hashes match inventory"]=all(hashlib.sha256((APP/r["path"]).read_bytes()).hexdigest()==r["after_sha256"] for r in inventory)
with (OUT/"screenshot_inventory.csv").open(encoding="utf-8") as f:shots=list(csv.DictReader(f))
checks["93 PNG screenshots readable"]=len(shots)==93 and all((OUT/r["relative_path"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for r in shots)
checks["30 historical before screenshots retained"]=len(list((OUT/"screenshots/before").glob("*.png")))==30
checks["three actual detail screenshots included"]=all((OUT/"screenshots/after"/(name+"_1366.png")).exists() for name in ("personal","preferences","settings"))
checks["both dialogs and client types captured"]=all(any(key in r["relative_path"] for r in shots) for key in ("existing","prospective","edit","password"))
for name in ("functional_results.json","after_browser.json","browser_interactions.json","regression_cases.json","encoding_results.json","supplemental_results.json","integrity_after.json"):
    checks["actual passing result "+name]=json.loads((OUT/"validation"/name).read_text())["failed"]==0
checks["current JS syntax"]=subprocess.run(["node","--check",str(APP/"static/js/profile.js")],capture_output=True).returncode==0
checks["no actual credential hashes in validation outputs"]=all(not re.search(r"(?:scrypt|pbkdf2):\d",p.read_text(encoding="utf-8")) for p in (OUT/"validation").glob("*") if p.suffix in (".json",".txt"))
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,broken_links=broken)
(OUT/"validation/deliverables_validation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Profile deliverables",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print(broken);raise SystemExit(1)
