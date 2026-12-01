"""Final read-only records/schema/source/backup and rendered shell preservation audit."""
import ast,base64,csv,hashlib,json
from snapshot_help import snapshot,APP,OUT
EDITED={
"app.py":"Existing Help route supplies read-only content, exact title/description and optional support env config",
"templates/support/help_center.html":"Searchable FAQ, categories, native accordion controls, guides, troubleshooting and legal/support",
"static/css/support/help_center.css":"Help Center scoped white Soft UI and responsive grids"}
ADDED={"help_center_data.py":"Single local FAQ/guide collection, unchanged recommendation config and validated optional mailto","static/js/help_center.js":"Scoped client-side FAQ search, filters, counting and accessible accordion"}
base=json.loads(snapshot.BASE.read_text());backup=snapshot.unpack();checks={}
with snapshot.connection() as db:
    db.rollback();db.start_transaction(consistent_snapshot=True)
    actual=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
checks["all live record fingerprints unchanged"]=actual==base["objects"]
checks["all live schemas unchanged"]=schema==base["schema"]
checks["no database object added or removed"]=set(actual)==set(base["objects"])
checks["protected pre-change backup checksum and decryption"]=snapshot.sha(snapshot.BACKUP)==base["backup_sha256"] and bool(backup["application"])
now=snapshot.files();changed={k for k,v in base["files"].items() if now.get(k)!=v};exceptions={}
for path in sorted(changed-set(EDITED)):
    if path.endswith(".log") and "/validation/" in path:
        raw=(APP/path).read_bytes();digest=hashlib.sha256();offset=None
        for i,byte in enumerate(raw,1):
            digest.update(bytes([byte]))
            if digest.hexdigest()==base["files"][path]:offset=i;break
        exceptions[path]=dict(append_only=offset is not None,baseline_bytes=offset,appended_bytes=len(raw)-offset if offset is not None else None)
        checks["runtime append-only "+path]=offset is not None
checks["only three enumerated existing application files changed"]=changed-set(exceptions)==set(EDITED)
new={p for p in now if p not in base["files"] and not p.startswith(("database/","datasets/",".local-backups/"))}
checks["only two planned application files added"]=new==set(ADDED)
checks["all other original files preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k not in EDITED and k not in exceptions)
for prefix in ("datasets/","static/images/","database/phase9/","database/enhancements/profile_redesign/","database/enhancements/bookmarks_redesign/","database/enhancements/nearby_banks_redesign/","templates/auth/"):
    checks["all original "+prefix+" preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith(prefix) and k not in exceptions)
checks["all historical reports preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("database/") and k not in exceptions)
for p in ("modules.py","auth.py","account_profile.py","profile_data.py","onboarding.py","module_data.py","recommendation_engine.py","recommendation_config.py","templates/base.html","templates/module_base.html","templates/module_parts.html","templates/components/_header.html","templates/components/_sidebar.html","static/css/components/_header.css","static/css/components/_sidebar.css","static/css/base.css","static/css/system_modules.css","static/js/system_modules.js","static/js/auth.js","templates/1-dashboard/dashboard.html","dashboard_data.py","static/css/1-dashboard/dashboard.css","static/js/dashboard.js","bank_profile_data.py","templates/5-bankInfo/bankProfile.html","templates/5-bankInfo/_profile_panel.html","static/css/5-bankInfo/bankProfile.css","static/js/bank_profile.js","comparison_data.py","comparison_store.py","templates/2-comparison/comparison.html","static/css/2-comparison/comparison.css","static/js/comparison.js","templates/3-analytics/analytics.html","analytics_data.py","analytics_statistics.py","static/js/analytics.js","recommendations_data.py","templates/4-recommendations/recommendations.html","static/css/4-recommendations/recommendations.css","static/js/recommendations.js","nearby_data.py","templates/5-bankInfo/nearbyBanks.html","static/js/nearby_banks.js","bookmarks_data.py","templates/6-general/saveBanks.html","static/css/6-general/bookmarks.css","static/js/bookmarks.js","templates/6-general/profile.html","static/css/6-general/profile.css","static/js/profile.js"):
    checks["exact source preserved "+p]=now.get(p)==base["files"][p]
def functions(source):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
oldtext=base64.b64decode(backup["application"]["app.py"]).decode("utf-8")
newtext=(APP/"app.py").read_text(encoding="utf-8")
old=functions(oldtext);newfunc=functions(newtext)
for name,value in old.items():
    if name!="helpSupport":checks["unchanged app.py function "+name]=value==newfunc.get(name)
oldfn=next(n for n in ast.walk(ast.parse(oldtext)) if isinstance(n,ast.FunctionDef) and n.name=="helpSupport")
newfn=next(n for n in ast.walk(ast.parse(newtext)) if isinstance(n,ast.FunctionDef) and n.name=="helpSupport")
checks["existing Help route decorators preserved"]=[ast.dump(n) for n in oldfn.decorator_list]==[ast.dump(n) for n in newfn.decorator_list]
checks["existing Help access condition preserved"]=ast.dump(oldfn.body[0])==ast.dump(newfn.body[0])
before=json.loads((OUT/"validation/before_browser.json").read_text());after=json.loads((OUT/"validation/after_browser.json").read_text());shell={}
description="Find answers, explore helpful guides and learn how to make the most of SatisBank."
for state,parts in before["shell"].items():
    for index,oldpart in enumerate(parts):
        newpart=after["shell"][state][index];normalized=dict(newpart,html=newpart["html"].replace(description,"").replace("<h1>Help Center</h1>","<h1></h1>"))
        fixed=all(oldpart[k]==normalized[k] for k in oldpart if k not in ("width","height"))
        width_ok=oldpart["width"]==newpart["width"] or newpart["selector"]==".top-header" and abs(oldpart["width"]-newpart["width"])==15
        height_ok=oldpart["height"]==newpart["height"] or newpart["selector"]==".top-header" and abs(oldpart["height"]-newpart["height"])<=60
        ok=fixed and width_ok and height_ok;checks[state+" "+newpart["selector"]+" preserved"]=ok
        shell[state+" "+newpart["selector"]]=dict(preserved=ok,height_before=oldpart["height"],height_after=newpart["height"],width_before=oldpart["width"],width_after=newpart["width"],scope="Only requested page title/description normalized. Natural text wrapping and 15px scrollbar adaptation allowed. Shared source, styles, logo, nav and all other DOM preserved.")
inventory=[]
for p,reason in {**EDITED,**ADDED}.items():
    raw=(APP/p).read_bytes();text=raw.decode("utf-8")
    checks["UTF8 no BOM "+p]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
    inventory.append(dict(path=p,status="modified" if p in EDITED else "new",reason=reason,before_sha256=base["files"].get(p,""),after_sha256=snapshot.sha(APP/p),bytes=len(raw)))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(inventory[0]));w.writeheader();w.writerows(inventory)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,objects=actual,schema=schema,counts={k:v["records"] for k,v in actual.items()},changed_existing=sorted(changed),added_application=sorted(new),original_file_count=len(base["files"]),privacy="Aggregate counts and fingerprints only. No private account rows, credentials or preference contents exported.")
for file,obj in (("integrity_after.json",result),("header_sidebar_preservation.json",shell),("runtime_log_exceptions.json",exceptions)):
    (OUT/"validation"/file).write_text(json.dumps(obj,indent=2),encoding="utf-8")
print("Help integrity",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
