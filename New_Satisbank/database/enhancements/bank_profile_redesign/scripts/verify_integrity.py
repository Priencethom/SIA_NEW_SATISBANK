"""Read-only live/schema/file validation and matched shell screenshot comparison."""
import csv,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops
from snapshot_bank_profile import snapshot,OUT,APP
EDITED={"modules.py","templates/5-bankInfo/bankProfile.html","static/css/5-bankInfo/bankProfile.css"}
ADDED={"bank_profile_data.py","templates/5-bankInfo/_profile_panel.html","static/js/bank_profile.js","static/css/5-bankInfo/bootstrap-grid.scoped.css"}
base=json.loads(snapshot.BASE.read_text())
checks={}
with snapshot.connection() as db:
    actual=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
checks["all database record and object fingerprints unchanged"]=actual==base["objects"]
checks["all normalized schema definitions unchanged"]=schema==base["schema"]
counts={k:actual[k]["records"] for k in ("users","user_preferences","sb_saved_banks","sb_bank_identities","sb_operational_banks","sb_public_banks","sb_confirmed_map_locations")}
now=snapshot.files()
changed={k for k,v in base["files"].items() if now.get(k)!=v}
exceptions={}
for path in sorted(changed-EDITED):
    if path.endswith(".log") and "/validation/" in path:
        raw=(APP/path).read_bytes();digest=hashlib.sha256();offset=None
        for i,byte in enumerate(raw,1):
            digest.update(bytes([byte]))
            if digest.hexdigest()==base["files"][path]:offset=i;break
        exceptions[path]=dict(before_sha256=base["files"][path],after_sha256=now[path],append_only=offset is not None,
            baseline_bytes=offset,appended_bytes=len(raw)-offset if offset is not None else None,
            explanation="Previously running local launcher appended runtime activity. Original bytes retained; no historical evidence rewritten.")
        checks["runtime log append-only "+path]=offset is not None
checks["only three existing application files changed"]=changed-set(exceptions)==EDITED
checks["all original and cleaned datasets unchanged"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("datasets/"))
checks["all historical evidence unchanged except verified append-only runtime logs"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("database/") and k not in exceptions)
checks["all bank logos and images preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("static/images/"))
checks["all prior review ZIPs preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.endswith(".zip"))
protected=["templates/components/_header.html","templates/components/_sidebar.html","static/css/components/_header.css",
    "static/css/components/_sidebar.css","templates/base.html","templates/module_base.html","static/css/base.css","static/css/system_modules.css",
    "static/js/system_modules.js","templates/1-dashboard/dashboard.html","static/css/1-dashboard/dashboard.css","static/js/dashboard.js",
    "dashboard_data.py","auth.py","account_profile.py","onboarding.py","recommendation_engine.py","recommendation_config.py","module_data.py","app.py","test_auth.py"]
for path in protected:checks["preserved "+path]=now.get(path)==base["files"][path]
checks["protected backup checksum and decryption verified"]=snapshot.sha(snapshot.BACKUP)==base["backup_sha256"] and bool(snapshot.unpack()["application"])
before=json.loads((OUT/"validation/before_browser.json").read_text())
after=json.loads((OUT/"validation/after_browser.json").read_text())
shell={}
for state,old in before["shell"].items():
    new=after["shell"][state]
    checks[state+" header/sidebar DOM styles geometry identical"]=old==new
    kind,width=state.split("-")[1],state.split("-")[0]
    a=Image.open(OUT/f"screenshots/before/{kind}_{width}.png").convert("RGB")
    b=Image.open(OUT/f"screenshots/after/{kind}_{width}.png").convert("RGB")
    for index,part in enumerate(old):
        box=(int(part["x"])+2,int(part["y"])+2,int(part["x"]+part["width"])-2,int(part["y"]+part["height"])-2)
        equal=ImageChops.difference(a.crop(box),b.crop(box)).getbbox() is None
        checks[state+" "+part["selector"]+" interior pixels identical"]=equal
        shell[state+" "+part["selector"]]=dict(dom_styles_geometry_equal=part==new[index],interior_pixels_equal=equal)
inventory=[]
for path in sorted(EDITED|ADDED):
    inventory.append(dict(path=path,status="modified" if path in EDITED else "new",before_sha256=base["files"].get(path,""),
        after_sha256=snapshot.sha(APP/path),bytes=(APP/path).stat().st_size))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(inventory[0]));writer.writeheader();writer.writerows(inventory)
for filename,content in [("integrity_after.json",dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
        counts=counts,objects=actual,schema=schema,changed_existing=sorted(changed))),
        ("header_sidebar_preservation.json",shell),("runtime_log_exceptions.json",exceptions)]:
    (OUT/"validation"/filename).write_text(json.dumps(content,indent=2),encoding="utf-8")
print("Integrity/preservation assertions",sum(checks.values()),"passed;",sum(not v for v in checks.values()),"failed")
print("Live counts",counts)
if not all(checks.values()):
    print("Failed",[k for k,v in checks.items() if not v]);raise SystemExit(1)
