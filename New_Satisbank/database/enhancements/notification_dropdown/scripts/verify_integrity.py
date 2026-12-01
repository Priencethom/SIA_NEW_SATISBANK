"""Read-only live schema/record/source preservation and exact unaffected header checks."""
import sys,ast,base64,json,csv
from snapshot_notifications import snapshot,APP,OUT
EDITED={
"app.py":"Disabled-by-default notification activation flag and JSON endpoint installation",
"auth.py":"Queue one welcome in the existing registration transaction",
"onboarding.py":"Detect actual saved changes/first completion and queue before commit; save UTF8 without BOM",
"account_profile.py":"Queue actual personal/password changes in their existing transactions",
"templates/components/_header.html":"Only notification markup and scoped external handler replacement",
"static/css/components/_header.css":"Replace only old notification styles; preserve other header/profile rules"}
ADDED={"notification_service.py":"Bounded owner-scoped persistence, event dedup/read operations and destination allowlist",
"notification_routes.py":"Existing-app authenticated JSON GET and CSRF-protected POST actions",
"static/js/notifications.js":"Safe DOM dropdown, counts, filters, pagination, states and read actions"}
b=json.loads(snapshot.BASE.read_text(encoding="utf-8"));backup=snapshot.unpack();now=snapshot.files();checks={}
with snapshot.connection() as db:
    db.rollback();db.start_transaction(consistent_snapshot=True);objects=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
checks["all live record fingerprints unchanged"]=objects==b["objects"]
checks["all live schemas unchanged"]=schema==b["schema"]
checks["no live table added"]=set(objects)==set(b["objects"]) and "notifications" not in objects
checks["backup checksum and decryption verified"]=snapshot.sha(snapshot.BACKUP)==b["backup_sha256"] and bool(backup["application"])
changed=sorted(k for k,v in b["files"].items() if now.get(k)!=v)
reorg=json.loads((OUT/"validation/dataset_reorganization.json").read_text(encoding="utf-8"))
user_moves={k for k in changed if k.startswith("datasets/") or k=="datasets.zip"}
checks["only six planned existing application files changed"]=set(changed)-user_moves==set(EDITED)
checks["user-confirmed original dataset contents preserved at new paths"]=reorg["confirmed_by_user"] and reorg["matched_files"]==reorg["original_dataset_files"] and all(any((APP/p).is_file() and snapshot.sha(APP/p)==record["sha256"] for p in record["matches"]) for record in reorg["records"])
new={k for k in now if k not in b["files"] and (APP/k).suffix in (".py",".html",".css",".js") and not k.startswith(("database/",".local-backups/","1-datasets/","datasets_Updated/","datasets/"))}
checks["only three planned new application files"]=new==set(ADDED)
for k,v in b["files"].items():
    if k not in EDITED and k not in user_moves:checks["unchanged "+k]=now.get(k)==v
checks["approved Task1 sidebar exact"]=snapshot.sha(APP/"static/css/components/_sidebar.css")=="2e0ecb5fa5f2fdd718db35d3c854e349c5f7d07ca01011aa9330040de6c0f8e3"
def original(path):return base64.b64decode(backup["application"][path]).decode("utf-8-sig").replace("\r\n","\n")
def funcs(source):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source)) if isinstance(n,ast.FunctionDef)}
for path,excluded in {"app.py":set(),"auth.py":{"install_auth","registration_form"},"onboarding.py":{"save_preferences"},"account_profile.py":{"save_personal","change_password"}}.items():
    old=funcs(original(path));newfunc=funcs((APP/path).read_text(encoding="utf-8"))
    for name,value in old.items():
        if name not in excluded:checks[path+" unchanged function "+name]=newfunc.get(name)==value
oldhtml=original("templates/components/_header.html");html=(APP/"templates/components/_header.html").read_text(encoding="utf-8")
checks["header title block exact"]=oldhtml[:oldhtml.index("        <!-- Notifications -->")]==html[:html.index("        <!-- Notifications:")]
checks["existing profile shortcut exact"]=oldhtml[oldhtml.index("        <!-- Profile shortcut -->"):oldhtml.index("<script>")]==html[html.index("        <!-- Profile shortcut -->"):html.index("<script defer")]
oldcss=original("static/css/components/_header.css").split("/* ---------- Notification Dropdown ---------- */")[0]
a=oldcss.index("/* Notification */");end=oldcss.index("/* Profile */",a);oldcss=oldcss[:a]+oldcss[end:]
oldcss=oldcss.replace(".notification-btn:hover,\n","").replace(".notification-btn:active,\n","")
a=oldcss.find("    .notification-btn {");end=oldcss.find("    }",a)
if a>=0:oldcss=oldcss[:a]+oldcss[end+6:]
currentcss=(APP/"static/css/components/_header.css").read_text(encoding="utf-8").split("/* Persistent notification component")[0]
checks["all non-notification header/profile CSS exact"]=oldcss.strip()==currentcss.strip()
before=json.loads((OUT/"validation/before_browser.json").read_text(encoding="utf-8"))
after=json.loads((OUT/"validation/browser_results.json").read_text(encoding="utf-8"))
preservation={}
for width,old in before["states"].items():
    current=after["states"]["edge-"+width]
    same=all(current[key]==old[key] for key in old)
    checks["guest header/sidebar geometry and non-notification DOM "+width]=same
    preservation[width]=dict(preserved=same,before=old,after=current)
inventory=[]
for path,reason in {**EDITED,**ADDED}.items():
    raw=(APP/path).read_bytes();text=raw.decode("utf-8")
    checks["UTF8 without BOM "+path]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
    inventory.append(dict(path=path,status="modified" if path in EDITED else "new",reason=reason,before_sha256=b["files"].get(path,""),after_sha256=snapshot.sha(APP/path),bytes=len(raw)))
with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(inventory[0]));w.writeheader();w.writerows(inventory)
r=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,objects=objects,schema=schema,counts={k:v["records"] for k,v in objects.items()},changed_existing=changed,new_application=sorted(new),original_files=len(b["files"]),user_confirmed_dataset_reorganization=reorg, schema_approval="None applied. Proposed notifications table tested only in disposable restore.")
for filename,data in (("integrity_after.json",r),("header_sidebar_preservation.json",preservation)):
    (OUT/"validation"/filename).write_text(json.dumps(data,indent=2),encoding="utf-8")
print("Notification integrity",r["passed"],"passed;",r["failed"],"failed")
if r["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
