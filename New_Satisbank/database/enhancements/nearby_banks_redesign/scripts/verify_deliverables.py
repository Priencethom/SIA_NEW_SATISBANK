"""Local documentation links, artifact inclusion, encoding and syntax validation."""
import csv,json,re,subprocess,sys,ast
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
checks={};broken=[]
for p in OUT.glob("*.md"):
    raw=p.read_bytes();body=raw.decode("utf-8")
    checks["UTF8 no BOM "+p.name]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in body and "\u00ef\u00bb\u00bf" not in body
    for target in re.findall(r"\]\(([^)]+)\)",body):
        if "://" in target or target.startswith("#"):continue
        if not (p.parent/target.split("#")[0]).exists():broken.append((p.name,target))
checks["all local report links resolve"]=not broken
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8") as f:inventory=list(csv.DictReader(f))
checks["17 application paths included"]=len(inventory)==17 and all((APP/r["path"]).exists() for r in inventory)
with (OUT/"screenshot_inventory.csv").open(encoding="utf-8") as f:shots=list(csv.DictReader(f))
checks["all 42 screenshots included readable"]=len(shots)==42 and all((OUT/r["relative_path"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for r in shots)
checks["all 207 missing coordinate inventory rows"]=sum(1 for _ in csv.DictReader((OUT/"missing_branch_coordinate_inventory.csv").open(encoding="utf-8")))==207
for name in ("nearby_data.py","modules.py","auth.py"):
    try:ast.parse((APP/name).read_text(encoding="utf-8"));checks["Python syntax "+name]=True
    except SyntaxError:checks["Python syntax "+name]=False
for name in ("static/js/nearby_core.js","static/js/nearby_banks.js"):
    checks["JS syntax "+name]=subprocess.run(["node","--check",str(APP/name)],capture_output=True).returncode==0
checks["original before evidence retained"]=len(list((OUT/"screenshots/before").glob("*.png")))==10 and json.loads((OUT/"validation/before_browser.json").read_text())["passed"]==30
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,broken_links=broken)
(OUT/"validation/deliverables_validation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Deliverable validation",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print(broken);raise SystemExit(1)
