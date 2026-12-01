"""Read-only final live record/schema/source preservation checks."""
import ast,base64,csv,hashlib,json
from snapshot_profile import snapshot,APP,OUT
EDITED={
"account_profile.py":"Allow a historical NULL address to remain NULL; registration rules and password implementation unchanged",
"auth.py":"Profile-specific retrieval errors; safe profile questionnaire return and target-account rejection",
"modules.py":"Profile title/view/error context and strict field/target validation; existing transactions reused",
"templates/6-general/profile.html":"White Profile overview/details/preferences/settings and native dialogs",
"static/css/6-general/profile.css":"Profile-scoped white Soft UI and responsive layout",
"templates/auth/survey.html":"One conditional Cancel and Return to Profile link only"}
ADDED={"profile_data.py":"Read-only initials/preference/date presentation and honest error context","static/js/profile.js":"Scoped dialogs, visibility, pending requests and server-confirmed account data refresh"}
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
checks["only six enumerated existing application files changed"]=changed-set(exceptions)==set(EDITED)
new={p for p in now if p not in base["files"] and not p.startswith(("database/","datasets/",".local-backups/"))}
checks["only two application files added"]=new==set(ADDED)
checks["all other original files preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k not in EDITED and k not in exceptions)
for prefix in ("datasets/","static/images/","database/phase9/","database/enhancements/bookmarks_redesign/","database/enhancements/nearby_banks_redesign/"):
    checks["all original "+prefix+" preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith(prefix))
checks["all historical reports preserved"]=all(now.get(k)==v for k,v in base["files"].items() if k.startswith("database/") and k not in exceptions)
for p in ("app.py","onboarding.py","module_data.py","recommendation_engine.py","recommendation_config.py","templates/base.html","templates/module_base.html","templates/module_parts.html","templates/components/_header.html","templates/components/_sidebar.html","static/css/components/_header.css","static/css/components/_sidebar.css","static/css/base.css","static/css/system_modules.css","static/js/system_modules.js","static/js/auth.js","templates/auth/register.html","templates/auth/base_auth.html","templates/1-dashboard/dashboard.html","dashboard_data.py","static/css/1-dashboard/dashboard.css","static/js/dashboard.js","bank_profile_data.py","templates/5-bankInfo/bankProfile.html","templates/5-bankInfo/_profile_panel.html","static/css/5-bankInfo/bankProfile.css","static/js/bank_profile.js","comparison_data.py","comparison_store.py","templates/2-comparison/comparison.html","static/css/2-comparison/comparison.css","static/js/comparison.js","templates/3-analytics/analytics.html","analytics_data.py","analytics_statistics.py","static/js/analytics.js","recommendations_data.py","templates/4-recommendations/recommendations.html","static/css/4-recommendations/recommendations.css","static/js/recommendations.js","nearby_data.py","templates/5-bankInfo/nearbyBanks.html","static/js/nearby_banks.js","bookmarks_data.py","templates/6-general/saveBanks.html","static/css/6-general/bookmarks.css","static/js/bookmarks.js"):
    checks["exact source preserved "+p]=now.get(p)==base["files"][p]
def functions(source):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def original(path):return base64.b64decode(backup["application"][path]).decode("utf-8").replace("\r\n","\n")
for path,names in {
 "modules.py":("dashboard","analytics","nearbyBanks","saveBanks","bankProfile","comparison","recommendations","howItWorks","bank_filter","service_filter","catalogs"),
 "auth.py":("account_form","registration_form","token","establish","headers","login","register","forgot_password","guest"),
 "account_profile.py":("personal_values","personal_errors","password_error","password_matches","public_account","change_password","renew_session")}.items():
    old=functions(original(path));newfunc=functions((APP/path).read_text(encoding="utf-8"))
    for name in names:
        if name in old:checks["unchanged function "+path+" "+name]=old[name]==newfunc[name]
fragment="{% if session.get('survey_return_to')=='profile' %}<p class=\"helper\"><a class=\"button secondary\" href=\"{{ url_for('profile') }}\">Cancel and Return to Profile</a></p>{% endif %}\n"
survey=(APP/"templates/auth/survey.html").read_text(encoding="utf-8")
checks["survey HTML only conditional return link changed"]=survey.count(fragment)==1 and survey.replace(fragment,"")==original("templates/auth/survey.html")
before=json.loads((OUT/"validation/before_browser.json").read_text());after=json.loads((OUT/"validation/after_browser.json").read_text());shell={}
for state,parts in before["shell"].items():
    for index,old in enumerate(parts):
        new=after["shell"][state][index]
        normalized=dict(new,html=new["html"].replace("Manage your personal information, banking preferences and account settings.","Find the Right Bank for Your Needs").replace("My Profile","Profile"))
        fixed=all(old[k]==normalized[k] for k in old if k not in ("width","height"))
        width_ok=old["width"]==new["width"] or new["selector"]==".top-header" and abs(old["width"]-new["width"])==15
        height_ok=old["height"]==new["height"] or new["selector"]==".top-header" and abs(old["height"]-new["height"])<=60
        checks[state+" "+new["selector"]+" preserved"]=fixed and width_ok and height_ok
        shell[state+" "+new["selector"]]=dict(preserved=fixed and width_ok and height_ok,height_before=old["height"],height_after=new["height"],width_before=old["width"],width_after=new["width"],
            scope="Only requested route title/description normalized. Natural description wrapping and 15px scrollbar adaptation allowed; no shared component source/style edits.")
inventory=[]
for p,reason in {**EDITED,**ADDED}.items():
    raw=(APP/p).read_bytes();text=raw.decode("utf-8")
    checks["UTF8 no BOM "+p]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
    inventory.append(dict(path=p,status="modified" if p in EDITED else "new",reason=reason,before_sha256=base["files"].get(p,""),after_sha256=snapshot.sha(APP/p),bytes=len(raw)))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(inventory[0]));w.writeheader();w.writerows(inventory)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,objects=actual,schema=schema,counts={k:v["records"] for k,v in actual.items()},changed_existing=sorted(changed),added_application=sorted(ADDED),
    privacy="Aggregate counts/hashes only; no private account rows, credentials or preference contents exported.")
for file,obj in (("integrity_after.json",result),("header_sidebar_preservation.json",shell),("runtime_log_exceptions.json",exceptions)):
    (OUT/"validation"/file).write_text(json.dumps(obj,indent=2),encoding="utf-8")
print("Profile integrity",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
