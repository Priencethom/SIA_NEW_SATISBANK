"""Check deliverable links, inventories, screenshot validity, test outcomes and public text encoding."""
import csv,hashlib,json,re
from pathlib import Path
from PIL import Image
from snapshot_how import APP,OUT
V=OUT/"validation";checks={};notes=[]
items=json.loads((V/"deliverable_paths.json").read_text(encoding="utf-8"))
checks["27 required deliverable categories"]=len(items)==27 and {x["number"] for x in items}==set(range(1,28))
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
checks["27 screenshot files"]=len(screens)==len(list((OUT/"screenshots").rglob("*.png")))==27
for entry in screens:
    p=OUT/entry["path"]
    with Image.open(p) as im:
        size=im.size;im.verify()
    checks["readable matching screenshot "+entry["path"]]=size==(int(entry["width"]),int(entry["height"])) and hashlib.sha256(p.read_bytes()).hexdigest()==entry["sha256"]
for name in ("functional_results","navigation_results","after_browser","before_browser","engine_results","encoding_results","integrity_after","local_startup_results"):
    d=json.loads((V/(name+".json")).read_text(encoding="utf-8"));checks[name+" successful"]=d["failed"]==0
checks["no protected backups env dumps in report folder"]=not any(p.is_file() and (p.suffix in (".dpapi",".sql",".env") or p.name.startswith(".env") or ".local-backups" in p.parts) for p in OUT.rglob("*"))
for p in OUT.rglob("*"):
    if p.is_file() and p.suffix in (".md",".json",".txt",".csv",".py"):
        body=p.read_text(encoding="utf-8")
        checks["no credential dump "+p.relative_to(OUT).as_posix()]=not re.search(r"(?m)^-----BEGIN (?:RSA )?PRIVATE KEY-----|scrypt:\d+:\d+:\d+\$[A-Za-z0-9]{10,}\$|pbkdf2:sha256:\d+\$[A-Za-z0-9]{10,}\$|^(?:SESSION_SECRET|DB_PASSWORD)\s*=\s*[^\s]+",body)
notes.append("Initial CDN and navigation harness attempts are retained and disclosed; final suites pass. SHA digests/throwaway fixture labels are not private account records.")
r=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,notes=notes)
(V/"deliverables_validation.json").write_text(json.dumps(r,indent=2),encoding="utf-8")
print("Deliverables",r["passed"],"passed;",r["failed"],"failed")
if r["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
