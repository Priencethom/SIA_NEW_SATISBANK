"""Metadata-only schema inspection and source references; no account rows exported."""
import sys,json
from snapshot_profile import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from module_data import rows
checks={}
with snapshot.connection() as db:
    columns=rows(db,"SELECT TABLE_NAME,COLUMN_NAME,COLUMN_TYPE,IS_NULLABLE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('users','user_preferences') ORDER BY TABLE_NAME,ORDINAL_POSITION")
    indices=rows(db,"SELECT TABLE_NAME,INDEX_NAME,NON_UNIQUE,COLUMN_NAME FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('users','user_preferences') ORDER BY TABLE_NAME,INDEX_NAME,SEQ_IN_INDEX")
    counts={table:rows(db,"SELECT COUNT(*) AS n FROM "+table)[0]["n"] for table in ("users","user_preferences","sb_saved_banks","sb_saved_comparisons")}
checks["existing nullable address varchar255"]=any(r["TABLE_NAME"]=="users" and r["COLUMN_NAME"]=="address" and r["COLUMN_TYPE"]=="varchar(255)" and r["IS_NULLABLE"]=="YES" for r in columns)
checks["actual preference timestamp exists"]=any(r["TABLE_NAME"]=="user_preferences" and r["COLUMN_NAME"]=="updated_at" for r in columns)
checks["existing unique preference owner"]=any(r["TABLE_NAME"]=="user_preferences" and r["COLUMN_NAME"]=="user_id" and not r["NON_UNIQUE"] for r in indices)
checks["existing email uniqueness"]=any(r["TABLE_NAME"]=="users" and r["COLUMN_NAME"]=="email" and not r["NON_UNIQUE"] for r in indices)
references=["database/enhancements/registration_profile/REGISTRATION_PROFILE_ENHANCEMENT_REPORT.md","database/enhancements/registration_profile/AUTHORIZED_SCHEMA_CHANGE.md",
"app.py","onboarding.py","module_data.py","templates/auth/register.html","templates/auth/base_auth.html","templates/module_base.html","templates/module_parts.html","templates/components/_header.html","templates/components/_sidebar.html","static/js/auth.js","static/css/1-dashboard/dashboard.css","static/css/5-bankInfo/bankProfile.css","static/css/system_modules.css","static/js/system_modules.js"]
refs=[dict(path=p,exists=(APP/p).exists(),sha256=snapshot.sha(APP/p)) for p in references]
checks["all required references inspected exist"]=all(r["exists"] for r in refs)
out=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,columns=columns,indices=indices,counts=counts,references=refs,
    schema_decision="No migration needed or executed. Existing nullable address, secure credential field and unique preference owner/timestamp reused.")
(OUT/"schema_inspection.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print("Metadata/source audit",out["passed"],"passed;",out["failed"],"failed")
if out["failed"]:raise SystemExit(1)
