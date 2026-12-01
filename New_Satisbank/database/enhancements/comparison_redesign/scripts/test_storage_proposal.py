"""Exercise the proposed migration only in a protected disposable restored DB."""
import json
from mysql.connector import Error
from snapshot_comparison import snapshot,OUT
checks={}
with snapshot.isolated() as name:
    assert name.startswith("satisbank_rp_test_")
    with snapshot.connection(name) as db,db.cursor() as cur:
        before=snapshot.schema_hashes(db)
        sql=(OUT/"migrations/001_saved_comparisons.proposed.sql").read_text()
        cur.execute(sql)
        cur.execute("SELECT id FROM users ORDER BY id LIMIT 2");users=[r[0] for r in cur.fetchall()]
        insert="INSERT INTO sb_saved_comparisons(user_id,bank_1,bank_2,bank_3,service_id,created_at,updated_at) VALUES(%s,%s,%s,%s,%s,UTC_TIMESTAMP(),UTC_TIMESTAMP())"
        cur.execute(insert,(users[0],"SB-001","SB-002",None,None));db.commit()
        for label,args in [
            ("reordered duplicates",(users[0],"SB-002","SB-001",None,None)),
            ("duplicate selected bank",(users[0],"SB-001","SB-001",None,None)),
            ("invalid bank FK",(users[0],"SB-001","NOT-A-BANK",None,None)),
            ("invalid service FK",(users[0],"SB-001","SB-002",None,"NOT-A-SERVICE"))]:
            try:cur.execute(insert,args);db.commit();checks[label]=False
            except Error:db.rollback();checks[label]=True
        cur.execute(insert,(users[1],"SB-002","SB-001",None,None));db.commit()
        checks["same set permitted for different accounts"]=True
        cur.execute(insert,(users[0],"SB-003","SB-001","SB-002","SVC_SAVINGS"));db.commit()
        try:cur.execute(insert,(users[0],"SB-002","SB-003","SB-001","SVC_SAVINGS"));db.commit();checks["three-bank permutation duplicates"]=False
        except Error:db.rollback();checks["three-bank permutation duplicates"]=True
        cur.execute("SELECT bank_1,bank_2,bank_3 FROM sb_saved_comparisons WHERE user_id=%s AND service_id=%s",(users[0],"SVC_SAVINGS"))
        checks["display order preserved"]=cur.fetchone()==("SB-003","SB-001","SB-002")
        after=snapshot.schema_hashes(db)
        checks["all original schemas preserved"]=all(after[k]==v for k,v in before.items())
        cur.execute("DROP TABLE sb_saved_comparisons");db.commit()
        checks["isolated rollback restores original schema"]=snapshot.schema_hashes(db)==before
(OUT/"validation").mkdir(exist_ok=True)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,status="PROPOSAL TESTED IN ISOLATION ONLY; LIVE SCHEMA UNCHANGED")
(OUT/"validation/storage_proposal_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Storage proposal checks",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise SystemExit(1)
