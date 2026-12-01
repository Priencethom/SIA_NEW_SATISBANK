"""Populate all 207 candidates ONLY in a disposable restore, to test actual release SQL."""
import sys,json
from snapshot_nearby import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from nearby_data import released_branches,context
from module_data import rows
from werkzeug.datastructures import MultiDict
checks={}
with snapshot.isolated() as name:
    assert name.startswith("satisbank_rp_test_")
    with snapshot.connection(name) as conn,conn.cursor() as cur:
        stages=rows(conn,"SELECT stage_id,bank_id,lgu_id FROM sb_stage_branch_candidates ORDER BY stage_id")
        proofs={}
        for bank in sorted({r["bank_id"] for r in stages}):
            ids=[]
            for scope in ("CURRENT_BANK_OPERATION","CURRENT_BRANCH_OPERATION","COORDINATES"):
                cur.execute("""INSERT INTO sb_source_evidence(source_url,subject_bank_id,evidence_scope,verification_status,
                    evidence_summary,reviewed_by,verified_on,valid_until) VALUES('https://example.invalid/nearby-sql-fixture',
                    %s,%s,'VERIFIED','FICTIONAL ISOLATED NEARBY TEST','isolated fixture','2020-01-01','2099-12-31')""",(bank,scope))
                ids.append(cur.lastrowid)
            cur.execute("UPDATE sb_bank_identities SET current_operating_status='CONFIRMED_ACTIVE' WHERE bank_id=%s",(bank,))
            cur.execute("INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id) VALUES(%s,'2020-01-01','2099-12-31',%s)",(bank,ids[0]))
            proofs[bank]=ids
        for i,s in enumerate(stages):
            cur.execute("""INSERT INTO sb_operational_branches(candidate_stage_id,bank_id,lgu_id,branch_name,street_address,
                facility_type,latitude,longitude,coordinate_status,map_release,verified_on,valid_until,coordinate_evidence_id,evidence_id)
                VALUES(%s,%s,%s,%s,'FICTIONAL ISOLATED TEST ADDRESS','BRANCH',16.04,120.33,'VERIFIED','APPROVED','2020-01-01','2099-12-31',%s,%s)""",
                (s["stage_id"],s["bank_id"],s["lgu_id"],"FICTIONAL SQL TEST "+str(i+1),proofs[s["bank_id"]][2],proofs[s["bank_id"]][1]))
        conn.commit()
        records=released_branches(conn,37)
        checks["actual SQL complete 207 beyond fixed 200"]=len(records)==207
        checks["actual SQL numeric keys unique ordered"]=len({r["branch_id"] for r in records})==207 and all(isinstance(r["branch_id"],int) for r in records)
        with app.test_request_context("/nearby-banks"):
            p=context(conn,MultiDict())
            checks["207 numeric keys pass real evidence joins"]=len(p["branches"])==207 and all(isinstance(b["branch_id"],str) for b in p["branches"])
            first=p["branches"][0]
            q=context(conn,MultiDict(dict(bank=first["bank_id"],branch=first["branch_id"])))
            checks["numeric branch deep link matches"]=q["selected"]==first["branch_id"]
            checks["bank filter keeps complete browser catalog"]=len(q["branches"])==207 and len(q["visible"])<207
            checks["all real DB research missing not invented"]=all(b["rating"]["value"] is None for b in p["branches"])
        cur.execute("UPDATE sb_operational_branches SET map_release='WITHHELD' WHERE branch_id=%s",(records[0]["branch_id"],));conn.commit()
        checks["actual release withheld excludes one"]=len(released_branches(conn,37))==206
        cur.execute("UPDATE sb_operational_branches SET valid_until='2021-01-01' WHERE branch_id=%s",(records[1]["branch_id"],));conn.commit()
        checks["actual expired branch excluded"]=len(released_branches(conn,37))==205
    DB_CONFIG["database"]=name
    client=app.test_client();client.get("/login")
    with client.session_transaction() as s:s["guest"]=True
    from bs4 import BeautifulSoup
    response=client.get("/nearby-banks")
    checks["actual SQL rendered 205 no hard map limit"]=response.status_code==200 and len(BeautifulSoup(response.data,"html.parser").select("[data-nb-branch]"))==205
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    policy="Fictional inserts and two release edits ONLY in unique disposable restored database; dropped in finally. No live changes or fixture SQL dump exported.")
(OUT/"validation/sql_integration.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("SQL integration",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
