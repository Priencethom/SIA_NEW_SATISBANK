"""Read-only live integrity, scoped file inventory and shell preservation checks."""
import csv,json,hashlib
from pathlib import Path
from PIL import Image,ImageChops
from snapshot_dashboard import snapshot,OUT,APP

EDITED={"modules.py","templates/1-dashboard/dashboard.html","static/css/1-dashboard/dashboard.css"}
ADDED={"dashboard_data.py","static/js/dashboard.js"}
base=json.loads(snapshot.BASE.read_text())
checks={}
with snapshot.connection() as db:
    actual=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
    checks["all database objects and record hashes unchanged"]=actual==base["objects"]
    checks["all normalized schema definitions unchanged"]=schema==base["schema"]
    counts={k:actual[k]["records"] for k in ("users","user_preferences","sb_saved_banks","sb_bank_identities","sb_operational_banks","sb_public_banks")}
    live=dict(objects=actual,schema=schema,counts=counts)
now=snapshot.files()
changed={k for k,v in base["files"].items() if now.get(k)!=v}
runtime="database/enhancements/registration_profile/validation/local_server.stderr.log"
runtime_change={}
if runtime in changed:
    raw=(APP/runtime).read_bytes();digest=hashlib.sha256();matched=None
    for index,byte in enumerate(raw,1):
        digest.update(bytes([byte]))
        if digest.hexdigest()==base["files"][runtime]:matched=index;break
    runtime_change=dict(path=runtime,before_sha256=base["files"][runtime],after_sha256=now[runtime],
        baseline_prefix_bytes=matched,append_only=matched is not None,appended_bytes=len(raw)-matched if matched else None,
        explanation="Previous running local server appended request/error activity. Original log retained; current server logs go to dashboard_redesign. No historical evidence rewritten.")
    checks["previous runtime log change is append-only"]=matched is not None
checks["only three existing application files changed"]=changed-{runtime}==EDITED
checks["all original and cleaned datasets unchanged"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("datasets/"))
checks["all historical phase and enhancement evidence unchanged except append-only runtime log"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("database/") and k!=runtime)
checks["all images and bank logos unchanged"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("static/images/"))
checks["prior review ZIP archives unchanged"]=all(now.get(k)==v for k,v in base["files"].items() if k.endswith(".zip"))
protected=["templates/components/_header.html","templates/components/_sidebar.html","static/css/components/_header.css",
    "static/css/components/_sidebar.css","templates/base.html","templates/module_base.html","static/css/base.css",
    "static/css/system_modules.css","static/js/system_modules.js","auth.py","account_profile.py","onboarding.py",
    "recommendation_engine.py","recommendation_config.py","module_data.py","app.py","test_auth.py"]
for path in protected:checks["preserved "+path]=now[path]==base["files"][path]
checks["protected backup checksum matches and decrypts"]=snapshot.sha(snapshot.BACKUP)==base["backup_sha256"] and bool(snapshot.unpack()["application"])
before=json.loads((OUT/"validation/before_browser.json").read_text())
after=json.loads((OUT/"validation/after_browser.json").read_text())
shell={}
for width,old in before["chrome"].items():
    new=after["chrome"][width]
    checks[width+" shell structure styles and geometry identical"]=old==new
    a=Image.open(OUT/f"screenshots/before/dashboard_{width}.png").convert("RGB")
    b=Image.open(OUT/f"screenshots/after/dashboard_{width}.png").convert("RGB")
    for i,part in enumerate(old):
        # Compare interior pixels, leaving two boundary pixels for content shadows.
        box=(int(part["x"])+2,int(part["y"])+2,int(part["x"]+part["width"])-2,int(part["y"]+part["height"])-2)
        diff=ImageChops.difference(a.crop(box),b.crop(box))
        identical=diff.getbbox() is None
        name=width+" "+part["selector"]
        checks[name+" interior screenshot pixels identical"]=identical
        shell[name]=dict(html_and_geometry_equal=part==new[i],interior_pixels_equal=identical,crop=box)
inventory=[]
for path in sorted(EDITED|ADDED):
    inventory.append(dict(path=path,status="modified" if path in EDITED else "new",
        before_sha256=base["files"].get(path,""),after_sha256=snapshot.sha(APP/path),bytes=(APP/path).stat().st_size))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(inventory[0]));writer.writeheader();writer.writerows(inventory)
for name,value in [("integrity_after.json",dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,live=live,changed_existing=sorted(changed))),
    ("header_sidebar_preservation.json",shell),("runtime_log_exception.json",runtime_change)]:
    (OUT/"validation"/name).write_text(json.dumps(value,indent=2),encoding="utf-8")
print("Integrity/preservation checks",sum(checks.values()),"passed;",sum(not v for v in checks.values()),"failed")
print("Live aggregate counts",counts)
if not all(checks.values()):
    print("Failed checks",[k for k,v in checks.items() if not v]);raise SystemExit(1)
