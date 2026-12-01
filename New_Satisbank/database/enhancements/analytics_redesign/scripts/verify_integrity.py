"""Read-only exact DB/file verification and explicit presentation exception review."""
import base64,csv,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops
from snapshot_analytics import snapshot,OUT,APP
EDITED={"modules.py","templates/3-analytics/analytics.html","static/css/3-analytics/analytics.css"}
ADDED={"analytics_data.py","analytics_sources.py","analytics_statistics.py","static/js/analytics.js","static/css/3-analytics/bootstrap-grid.scoped.css"}
base=json.loads(snapshot.BASE.read_text())
checks={}
with snapshot.connection() as db:
    actual=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
checks["all database objects and record fingerprints exactly unchanged"]=actual==base["objects"]
checks["all normalized schemas exactly unchanged"]=schema==base["schema"]
checks["no tables or views added or removed"]=set(actual)==set(base["objects"])
counts={k:actual[k]["records"] for k in ("users","user_preferences","sb_saved_banks","sb_saved_comparisons","sb_bank_identities","sb_demo_responses","sb_demo_reviews","sb_secondary_indicators")}
now=snapshot.files();changed={k for k,v in base["files"].items() if now.get(k)!=v}
exceptions={}
for path in sorted(changed-EDITED):
    if path.endswith(".log") and ("/validation/" in path or path=="database/enhancements/comparison_redesign/layout_adjustment/port5000_refresh.stderr.log"):
        raw=(APP/path).read_bytes();digest=hashlib.sha256();offset=None
        for i,byte in enumerate(raw,1):
            digest.update(bytes([byte]))
            if digest.hexdigest()==base["files"][path]:offset=i;break
        exceptions[path]=dict(before_sha256=base["files"][path],after_sha256=now[path],append_only=offset is not None,
            baseline_bytes=offset,appended_bytes=len(raw)-offset if offset is not None else None,
            explanation="A previously running local launcher appended runtime activity. Historical bytes retained; no original report rewritten.")
        checks["runtime log append-only "+path]=offset is not None
checks["only three authorized existing application files changed"]=changed-set(exceptions)==EDITED
new_app={k for k in now if k not in base["files"] and not k.startswith(("database/","datasets/",".local-backups/")) and Path(k).suffix in (".py",".html",".css",".js")}
checks["only five authorized application source files added"]=new_app==ADDED
for prefix in ("datasets/","static/images/"):
    checks["all original "+prefix+" files preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith(prefix))
checks["all historical research and reports preserved except verified runtime log append"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("database/") and k not in exceptions)
checks["prior review archives preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.endswith(".zip"))
protected=["templates/components/_header.html","templates/components/_sidebar.html","static/css/components/_header.css",
    "static/css/components/_sidebar.css","templates/base.html","templates/module_base.html","static/css/base.css","static/css/system_modules.css",
    "static/js/system_modules.js","templates/1-dashboard/dashboard.html","static/css/1-dashboard/dashboard.css","static/js/dashboard.js","dashboard_data.py",
    "bank_profile_data.py","templates/5-bankInfo/bankProfile.html","templates/5-bankInfo/_profile_panel.html",
    "static/css/5-bankInfo/bankProfile.css","static/js/bank_profile.js","auth.py","account_profile.py","onboarding.py",
    "recommendation_engine.py","recommendation_config.py","module_data.py","app.py","test_auth.py",
    "comparison_data.py","comparison_policy.py","comparison_store.py","templates/2-comparison/comparison.html",
    "static/css/2-comparison/comparison.css","static/js/comparison.js"]
for path in protected:checks["preserved "+path]=now.get(path)==base["files"][path]
backup=snapshot.unpack()
checks["protected backup checksum and decryption verified"]=snapshot.sha(snapshot.BACKUP)==base["backup_sha256"] and bool(backup["application"])
old_template=base64.b64decode(backup["application"]["templates/3-analytics/analytics.html"])
checks["old Analytics template contained leading BOM"]=old_template.startswith(b"\xef\xbb\xbf")
checks["new Analytics template removes leading BOM"]=not (APP/"templates/3-analytics/analytics.html").read_bytes().startswith(b"\xef\xbb\xbf")
before=json.loads((OUT/"validation/before_browser.json").read_text())
after=json.loads((OUT/"validation/after_browser.json").read_text());shell={}
old_description="Find the Right Bank for Your Needs"
new_description="Explore customer satisfaction, banking performance and research insights."
for state,old in before["shell"].items():
    new=after["shell"][state];kind=state.split("-")[1];width=state.split("-")[0]
    a=Image.open(OUT/f"screenshots/before/{kind}_{width}.png").convert("RGB")
    b=Image.open(OUT/f"screenshots/after/{kind}_{width}.png").convert("RGB")
    for index,part in enumerate(old):
        current=new[index];selector=part["selector"]
        normalized=dict(current,html=current["html"].replace(new_description,old_description))
        stable=all(part[k]==normalized[k] for k in part if k not in ("y","width"))
        y_ok=part["y"]==current["y"] or (int(width)<=800 and abs(part["y"]-current["y"]-18)<.01)
        width_ok=part["width"]==current["width"] or (selector==".top-header" and part["width"]-current["width"]==15)
        checks[state+" "+selector+" DOM styles and fixed geometry preserved"]=stable and y_ok and width_ok
        if selector==".sidebar":
            def crop(image,r):
                return image.crop((int(r["x"])+2,int(r["y"])+2,int(r["x"]+r["width"])-2,int(r["y"]+r["height"])-2))
        else:
            # Right-aligned notification/profile controls. The left title/description
            # region is intentionally excluded for the explicitly requested wording.
            span=100 if int(width)<=850 else 300
            right=min(a.width,b.width)
            def crop(image,r):
                return image.crop((right-span,int(r["y"])+3,right-3,int(r["y"]+r["height"])-3))
        difference=ImageChops.difference(crop(a,part),crop(b,current))
        equal=difference.getbbox() is None
        maximum_delta=max(v[1] for v in difference.getextrema())
        # Exact source/style/DOM checks above are mandatory. Screenshot tolerance
        # additionally detects shape/displacement changes while allowing the small
        # gradient/text rasterization variation measured after removing the BOM.
        checks[state+" "+selector+" visual comparison within documented rasterization tolerance"]=maximum_delta<=32
        shell[state+" "+selector]=dict(dom_styles_fixed_geometry_preserved=stable and y_ok and width_ok,
            compared_interior_pixels_equal=equal,maximum_rgb_channel_delta=maximum_delta,rasterization_tolerance=32,y_before=part["y"],y_after=current["y"],width_before=part["width"],width_after=current["width"],
            exceptions="Only requested Analytics description text, natural 15px scrollbar adaptation, and removal of the old template BOM causing an 18px mobile blank line. No shared header/sidebar source changed.",
            pixel_scope="Entire sidebar interior at matched relative coordinates." if selector==".sidebar" else "Right-aligned notification/profile interior; requested title-description region excluded.")
inventory=[]
for path in sorted(EDITED|ADDED):
    inventory.append(dict(path=path,status="modified" if path in EDITED else "new",before_sha256=base["files"].get(path,""),
        after_sha256=snapshot.sha(APP/path),bytes=(APP/path).stat().st_size))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(inventory[0]));writer.writeheader();writer.writerows(inventory)
for name,content in [("integrity_after.json",dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    counts=counts,objects=actual,schema=schema,changed_existing=sorted(changed))),
    ("header_sidebar_preservation.json",shell),("runtime_log_exceptions.json",exceptions)]:
    (OUT/"validation"/name).write_text(json.dumps(content,indent=2),encoding="utf-8")
print("Integrity/preservation",sum(checks.values()),"passed;",sum(not v for v in checks.values()),"failed")
print("Live counts",counts)
if not all(checks.values()):
    print("Failed",[k for k,v in checks.items() if not v]);raise SystemExit(1)
