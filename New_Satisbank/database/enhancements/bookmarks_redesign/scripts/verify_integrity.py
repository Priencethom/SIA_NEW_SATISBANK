"""Read-only record/schema/source preservation, with enumerated integration exceptions."""
import sys,json,csv,ast,base64,hashlib
from pathlib import Path
from snapshot_bookmarks import snapshot,APP,OUT
EDITED={
"auth.py":"Bookmarks-specific early database failure page only",
"modules.py":"Bookmarks route, owner/input validation and save feedback; other routes preserved",
"module_data.py":"Reuse saved-bank read with creation timestamp/epoch and recent-first ordering",
"comparison_store.py":"Idempotent duplicate preserving original order/date/name, creation-date ordering",
"comparison_data.py":"Current configuration saved-state detection",
"dashboard_data.py":"Existing Dashboard action reads the same saved-bank IDs",
"templates/1-dashboard/dashboard.html":"Existing bookmark action saved icon/manage link only",
"templates/2-comparison/comparison.html":"Existing Save Comparison confirmed state and View Bookmarks link",
"templates/4-recommendations/recommendations.html":"Bookmark tooltip labels only",
"templates/5-bankInfo/_profile_panel.html":"Bookmark labels and action-feedback target only; branch map link preserved",
"templates/6-general/saveBanks.html":"Main Bookmarks content redesign",
"static/js/bank_profile.js":"Pending bookmark lock, confirmed feedback and revisit refresh",
"static/js/comparison.js":"Pending comparison lock and revisit refresh",
"static/js/dashboard.js":"Existing save-form duplicate guard and revisit refresh",
"static/js/recommendations.js":"Pending bookmark lock, requested feedback and revisit refresh"}
ADDED={"bookmarks_data.py":"Private view model, timestamps and evidence-gated metadata",
"templates/6-general/bookmark_unavailable.html":"Clear retained unavailable configuration state",
"static/js/bookmarks.js":"Tabs, own-record search, white native dialog and protected removal",
"static/css/6-general/bookmarks.css":"Page-scoped white Soft UI"}
base=json.loads(snapshot.BASE.read_text());checks={};backup=snapshot.unpack()
with snapshot.connection() as db:
    db.rollback();db.start_transaction(consistent_snapshot=True)
    actual=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
checks["all live record fingerprints unchanged"]=actual==base["objects"]
checks["all live schema fingerprints unchanged"]=schema==base["schema"]
checks["no table or view added or removed"]=set(actual)==set(base["objects"])
checks["protected backup checksum and decryption"]=snapshot.sha(snapshot.BACKUP)==base["backup_sha256"] and bool(backup["application"])
now=snapshot.files();changed={p for p,h in base["files"].items() if now.get(p)!=h}
exceptions={}
for path in sorted(changed-set(EDITED)):
    if path.endswith(".log") and "/validation/" in path:
        raw=(APP/path).read_bytes();digest=hashlib.sha256();offset=None
        for n,byte in enumerate(raw,1):
            digest.update(bytes([byte]))
            if digest.hexdigest()==base["files"][path]:offset=n;break
        checks["append only preexisting log "+path]=offset is not None
        exceptions[path]=dict(append_only=offset is not None,baseline_bytes=offset,appended_bytes=len(raw)-offset if offset is not None else None)
checks["only 15 enumerated existing source changes"]=changed-set(exceptions)==set(EDITED)
new={p for p in now if p not in base["files"] and not p.startswith(("database/","datasets/",".local-backups/"))}
checks["only four new application paths"]=new==set(ADDED)
for prefix in ("datasets/","static/images/","database/phase9/","database/enhancements/nearby_banks_redesign/"):
    checks["preserved all "+prefix]=all(now.get(p)==h for p,h in base["files"].items() if p.startswith(prefix))
checks["all historical documents and artifacts preserved"]=all(now.get(p)==h for p,h in base["files"].items() if p.startswith("database/") and p not in exceptions)
checks["all other original files preserved"]=all(now.get(p)==h for p,h in base["files"].items() if p not in EDITED and p not in exceptions)
for p in ("app.py","onboarding.py","recommendation_engine.py","recommendation_config.py","templates/base.html","templates/module_base.html","templates/module_parts.html","templates/components/_header.html","templates/components/_sidebar.html","static/css/base.css","static/css/system_modules.css","static/js/system_modules.js","static/css/1-dashboard/dashboard.css","static/css/5-bankInfo/bankProfile.css","static/css/2-comparison/comparison.css","static/css/4-recommendations/recommendations.css","nearby_data.py","static/js/nearby_banks.js"):
    checks["exact source preserved "+p]=now.get(p)==base["files"][p]
# Prove unrelated nested route handlers are structurally unchanged.
def functions(source):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
old=functions(base64.b64decode(backup["application"]["modules.py"]).decode())
newfunc=functions((APP/"modules.py").read_text(encoding="utf-8"))
for name in ("dashboard","analytics","nearbyBanks","profile","howItWorks","catalogs","bank_filter","service_filter"):
    checks["unrelated route function unchanged "+name]=old[name]==newfunc[name]
oldauth=functions(base64.b64decode(backup["application"]["auth.py"]).decode())
newauth=functions((APP/"auth.py").read_text(encoding="utf-8"))
for name in ("account_form","establish","registration_form","survey","login","register","guest","forgot_password"):
    if name in oldauth:checks["auth logic unchanged "+name]=oldauth[name]==newauth[name]
# Existing Nearby branch-aware profile link is untouched.
checks["Nearby exact per-branch integration preserved"]='url_for(\'nearbyBanks\',bank=bank.bank_id,branch=branch.branch_id)' in (APP/"templates/5-bankInfo/_profile_panel.html").read_text(encoding="utf-8")
before=json.loads((OUT/"validation/before_browser.json").read_text());after=json.loads((OUT/"validation/after_browser.json").read_text());shell={}
for state,parts in before["shell"].items():
    for index,oldpart in enumerate(parts):
        part=after["shell"][state][index]
        normalized=dict(part,html=part["html"].replace("Access your favorite banks and saved bank comparisons.","Find the Right Bank for Your Needs").replace("Bookmarks","Saved Banks"))
        fixed=all(oldpart[k]==normalized[k] for k in oldpart if k not in ("width","height"))
        width_ok=oldpart["width"]==part["width"] or part["selector"]==".top-header" and abs(oldpart["width"]-part["width"])==15
        # Required description naturally wraps on narrow screens; no source/style change.
        height_ok=oldpart["height"]==part["height"] or part["selector"]==".top-header" and abs(oldpart["height"]-part["height"])<=24
        checks[state+" "+part["selector"]+" preserved DOM/styles geometry"]=fixed and width_ok and height_ok
        shell[state+" "+part["selector"]]=dict(preserved=fixed and width_ok and height_ok,height_before=oldpart["height"],height_after=part["height"],width_before=oldpart["width"],width_after=part["width"],scope="Only route-supplied title/description normalized. Natural wrapping/15px scrollbar adaptation allowed; all shared source hashes mandatory.")
inventory=[]
for path,reason in {**EDITED,**ADDED}.items():
    raw=(APP/path).read_bytes();body=raw.decode("utf-8")
    checks["UTF8 no BOM "+path]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in body and "\u00ef\u00bb\u00bf" not in body
    inventory.append(dict(path=path,status="modified" if path in EDITED else "new",reason=reason,before_sha256=base["files"].get(path,""),after_sha256=snapshot.sha(APP/path),bytes=len(raw)))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(inventory[0]));w.writeheader();w.writerows(inventory)
out=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,counts={k:v["records"] for k,v in actual.items()},objects=actual,schema=schema,changed_existing=sorted(changed),added_application=sorted(ADDED),
    policy="Sanitized record aggregates and hashes only. No private user rows, passwords, sessions or dump exported.")
for name,result in [("integrity_after.json",out),("header_sidebar_preservation.json",shell),("runtime_log_exceptions.json",exceptions)]:
    (OUT/"validation"/name).write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Integrity",out["passed"],"passed;",out["failed"],"failed")
if out["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
