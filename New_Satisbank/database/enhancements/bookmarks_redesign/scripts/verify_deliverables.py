"""Verify actual report files, source inventory and screenshot inclusion."""
import re,csv,json,hashlib
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
checks={};broken=[]
for p in OUT.glob("*.md"):
    raw=p.read_bytes();text=raw.decode("utf-8")
    checks["UTF8 no BOM "+p.name]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
    for link in re.findall(r"\]\(([^)]+)\)",text):
        if "://" not in link and not link.startswith("#") and not (p.parent/link.split("#")[0]).exists():broken.append((p.name,link))
checks["all local documentation links resolve"]=not broken
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8") as f:inventory=list(csv.DictReader(f))
checks["19 actual source files included"]=len(inventory)==19 and all((APP/r["path"]).exists() for r in inventory)
checks["source hashes match final inventory"]=all(hashlib.sha256((APP/r["path"]).read_bytes()).hexdigest()==r["after_sha256"] for r in inventory)
with (OUT/"screenshot_inventory.csv").open(encoding="utf-8") as f:shots=list(csv.DictReader(f))
checks["80 actual PNG screenshots readable"]=len(shots)==80 and all((OUT/r["relative_path"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for r in shots)
checks["historical before evidence retained"]=len(list((OUT/"screenshots/before").glob("*.png")))==20
checks["both confirmation types captured"]=all(any(kind+"-dialog.png" in r["relative_path"] for r in shots) for kind in ("banks","comparisons"))
for name in ("functional_results.json","after_browser.json","browser_interactions.json","concurrency_results.json","regression_cases.json","encoding_results.json","supplemental_results.json","integrity_after.json","revisit_results.json"):
    checks["actual passing validation "+name]=json.loads((OUT/"validation"/name).read_text())["failed"]==0
schema=json.loads((OUT/"schema_inspection.json").read_text())
checks["existing schema includes timestamps and uniqueness"]="created_at" in schema["sb_saved_banks"] and "uq_saved_comparison" in schema["sb_saved_comparisons"]
result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,broken_links=broken)
(OUT/"validation/deliverables_validation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Deliverables",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print(broken);raise SystemExit(1)
