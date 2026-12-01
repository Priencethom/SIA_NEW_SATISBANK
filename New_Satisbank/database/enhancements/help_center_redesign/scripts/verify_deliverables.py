"""Check deliverable links, inventories, screenshot validity, test outcomes and public text encoding."""
import csv,hashlib,json,re
from pathlib import Path
from PIL import Image
from snapshot_help import APP,OUT
V=OUT/"validation";checks={};notes=[]
items=json.loads((V/"deliverable_paths.json").read_text(encoding="utf-8"))
checks["32 required deliverable categories"]=len(items)==32 and {x["number"] for x in items}==set(range(1,33))
for item in items:checks["deliverable "+str(item["number"])+" present"]=(OUT/item["path"]).is_file()
for p in OUT.glob("*.md"):
    raw=p.read_bytes();body=raw.decode("utf-8")
    checks["UTF8 no BOM "+p.name]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in body and "\u00ef\u00bb\u00bf" not in body
    for link in re.findall(r"\]\(([^)]+)\)",body):
        if not link.startswith(("https://","http://","#")):checks[p.name+" link "+link]=(p.parent/link.split("#")[0]).exists()
for p in OUT.rglob("*.py"):
    raw=p.read_bytes()
    checks["valid Python "+p.name]=bool(compile(raw,str(p),"exec"))
for entry in csv.DictReader((OUT/"modified_file_inventory.csv").open(encoding="utf-8")):
    checks["current source hash "+entry["path"]]=hashlib.sha256((APP/entry["path"]).read_bytes()).hexdigest()==entry["after_sha256"]
screens=list(csv.DictReader((OUT/"screenshot_inventory.csv").open(encoding="utf-8")))
checks["28 screenshot files"]=len(screens)==len(list((OUT/"screenshots").rglob("*.png")))==28
for entry in screens:
    p=OUT/entry["path"]
    with Image.open(p) as im:
        size=im.size;im.verify()
    checks["readable matching screenshot "+entry["path"]]=size==(int(entry["width"]),int(entry["height"])) and hashlib.sha256(p.read_bytes()).hexdigest()==entry["sha256"]
for name in ("functional_results","navigation_results","guide_navigation_results","search_results","category_results","accordion_results","support_results","after_browser","before_browser","engine_results","encoding_results","integrity_after","local_startup_results"):
    d=json.loads((V/(name+".json")).read_text(encoding="utf-8"));checks[name+" successful"]=d["failed"]==0
checks["no protected backups env dumps in report folder"]=not any(p.is_file() and (p.suffix in (".dpapi",".sql",".env") or p.name.startswith(".env") or ".local-backups" in p.parts) for p in OUT.rglob("*"))
for p in OUT.rglob("*"):
    if p.is_file() and p.suffix in (".md",".json",".txt",".csv",".py"):
        body=p.read_text(encoding="utf-8")
        checks["no credential dump "+p.relative_to(OUT).as_posix()]=not re.search(r"(?m)^-----BEGIN (?:RSA )?PRIVATE KEY-----|scrypt:\d+:\d+:\d+\$[A-Za-z0-9]{10,}\$|pbkdf2:sha256:\d+\$[A-Za-z0-9]{10,}\$|^(?:SESSION_SECRET|DB_PASSWORD)\s*=\s*[^\s]+",body)
notes.append("Initial incomplete CDP Enter input is retained and disclosed; final suites pass. Existing icon cache tests do not certify remote CDN delivery. SHA digests/throwaway fixture labels are not private account records.")

faqrows=list(csv.DictReader((OUT/"faq_content_inventory.csv").open(encoding="utf-8")))
checks["52 FAQ inventory records unique IDs"]=len(faqrows)==len({r["id"] for r in faqrows})==52
checks["six FAQ categories in inventory"]=len({r["category"] for r in faqrows})==6
for entry in json.loads((V/"icon_asset_manifest.json").read_text(encoding="utf-8")):
    checks["same existing pinned icon asset "+entry["file"]]=hashlib.sha256((OUT/"test_assets"/entry["file"]).read_bytes()).hexdigest()==entry["sha256"]
import subprocess
rjs=subprocess.run(["node","--check",str(APP/"static/js/help_center.js")],capture_output=True,text=True)
checks["actual JavaScript syntax check"]=rjs.returncode==0
(V/"javascript_syntax_results.json").write_text(json.dumps(dict(passed=int(rjs.returncode==0),failed=int(rjs.returncode!=0)),indent=2),encoding="utf-8")

r=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,notes=notes)
(V/"deliverables_validation.json").write_text(json.dumps(r,indent=2),encoding="utf-8")
print("Deliverables",r["passed"],"passed;",r["failed"],"failed")
if r["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
