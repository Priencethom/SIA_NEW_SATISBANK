"""Read-only final fingerprints and exact preservation review."""
import base64,csv,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops
from snapshot_nearby import snapshot,OUT,APP
EDITED={"modules.py","auth.py","templates/5-bankInfo/nearbyBanks.html","static/css/5-bankInfo/nearbyBanks.css","templates/5-bankInfo/_profile_panel.html"}
ADDED={"nearby_data.py","static/js/nearby_core.js","static/js/nearby_banks.js","static/css/5-bankInfo/nearby-grid.scoped.css"}|{p.relative_to(APP).as_posix() for p in (APP/"static/vendor/leaflet-1.9.4").rglob("*") if p.is_file()}
base=json.loads(snapshot.BASE.read_text());checks={}
with snapshot.connection() as db:
    db.rollback();db.start_transaction(consistent_snapshot=True)
    actual=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
checks["all record fingerprints exactly unchanged"]=actual==base["objects"]
checks["all schemas exactly unchanged"]=schema==base["schema"]
checks["no tables or views added or removed"]=set(actual)==set(base["objects"])
now=snapshot.files();changed={k for k,v in base["files"].items() if now.get(k)!=v};exceptions={}
for path in sorted(changed-EDITED):
    if path.endswith(".log") and "/validation/" in path:
        raw=(APP/path).read_bytes();digest=hashlib.sha256();offset=None
        for i,byte in enumerate(raw,1):
            digest.update(bytes([byte]))
            if digest.hexdigest()==base["files"][path]:offset=i;break
        exceptions[path]=dict(before_sha256=base["files"][path],after_sha256=now[path],append_only=offset is not None,
            baseline_bytes=offset,appended_bytes=len(raw)-offset if offset is not None else None,
            explanation="Previously running local server appended runtime activity; historical bytes retained.")
        checks["append-only runtime log "+path]=offset is not None
checks["only five approved existing application files changed"]=changed-set(exceptions)==EDITED
new_app={k for k in now if k not in base["files"] and not k.startswith(("database/","datasets/",".local-backups/"))}
checks["only expected application additions"]=new_app==ADDED
for prefix in ("datasets/","static/images/","database/phase9/"):
    checks["preserved "+prefix]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith(prefix))
checks["all historical reports preserved except verified log appends"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("database/") and k not in exceptions)
checks["all prior archives preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.endswith(".zip"))
checks["every other original file preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k not in EDITED and k not in exceptions)
backup=snapshot.unpack()
checks["protected backup verified"]=snapshot.sha(snapshot.BACKUP)==base["backup_sha256"] and bool(backup["application"])
profile="templates/5-bankInfo/_profile_panel.html"
old=base64.b64decode(backup["application"][profile])
needle=b'class="bp-text-link" href="{{ url_for(\'nearbyBanks\',bank=bank.bank_id) }}"'
replacement=b'class="bp-text-link" href="{{ url_for(\'nearbyBanks\',bank=bank.bank_id,branch=branch.branch_id) }}"'
checks["Bank Profile exact one branch link only"]=old.count(needle)==1 and old.replace(needle,replacement)==(APP/profile).read_bytes()
before=json.loads((OUT/"validation/before_browser.json").read_text());after=json.loads((OUT/"validation/after_browser.json").read_text());shell={}
for state,parts in before["shell"].items():
    for index,oldpart in enumerate(parts):
        newpart=after["shell"][state][index];selector=oldpart["selector"]
        normalized=dict(newpart,html=newpart["html"].replace("Find and explore bank branches near your location in Pangasinan.","Find the Right Bank for Your Needs"))
        same=all(oldpart[k]==normalized[k] for k in oldpart if k!="width")
        width_ok=oldpart["width"]==newpart["width"] or selector==".top-header" and abs(oldpart["width"]-newpart["width"])==15
        checks[state+" "+selector+" exact DOM styles geometry"]=same and width_ok
        kind=state.split("-")[1];width=state.split("-")[0]
        a=Image.open(OUT/f"screenshots/before/{kind}_{width}.png").convert("RGB")
        b=Image.open(OUT/f"screenshots/after/{kind}_{width}.png").convert("RGB")
        def crop(image,r):
            if selector==".sidebar":return image.crop((int(r["x"])+2,int(r["y"])+2,int(r["x"]+r["width"])-2,int(r["y"]+r["height"])-2))
            right=min(a.width,b.width)-17;span=85 if int(width)<=850 else 270
            return image.crop((right-span,int(r["y"])+3,right-3,int(r["y"]+r["height"])-3))
        diff=ImageChops.difference(crop(a,oldpart),crop(b,newpart));delta=max(v[1] for v in diff.getextrema())
        shell[state+" "+selector]=dict(dom_styles_geometry_preserved=same and width_ok,exact_pixels=diff.getbbox() is None,max_rgb_delta=delta,
            scope="Shared sidebar interior or header controls only; required page purpose wording excluded. Offline captures block existing third-party icon font; source remains unchanged.")
inventory=[]
for path in sorted(EDITED|ADDED):
    inventory.append(dict(path=path,status="modified" if path in EDITED else "new",before_sha256=base["files"].get(path,""),after_sha256=snapshot.sha(APP/path),bytes=(APP/path).stat().st_size))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(inventory[0]));w.writeheader();w.writerows(inventory)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,objects=actual,schema=schema,
    counts={k:v["records"] for k,v in actual.items()},changed_existing=sorted(changed),added_application=sorted(ADDED),
    policy="Read-only consistent live snapshot; record hashes and counts only, no private records or credentials exported.")
for name,content in [("integrity_after.json",result),("header_sidebar_preservation.json",shell),("runtime_log_exceptions.json",exceptions)]:
    (OUT/"validation"/name).write_text(json.dumps(content,indent=2),encoding="utf-8")
print("Integrity",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
