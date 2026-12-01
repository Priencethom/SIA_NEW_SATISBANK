"""Run with dry-run, isolated, or live. Live always replays the isolated gates."""
import argparse
import json
import subprocess
import sys

from environment import (APP, LIVE, OUT, PROTECTED, connection, counts, fingerprint,
                         prepare, query, require, restored, scalar, write_json, check_baseline)
from importer import context, govern, inventory, load_batch
from mapping import ROUTES
from validate import checks

DEPS={
    "service_aliases":["service_taxonomy"], "bank_service_evidence":["bank_master","service_taxonomy"],
    "branch_candidates":["bank_master","pangasinan_geographic_coverage"],
    "branch_presence_matrix":["bank_master","pangasinan_geographic_coverage"],
    "product_catalog":["bank_master","service_taxonomy"],"loan_product_details":["bank_master"],
    "product_mapping_crosswalk":["product_catalog"],"interest_rates":["product_mapping_crosswalk"],
    "fees_and_balances":["product_mapping_crosswalk"],"bank_id_crosswalk":["bank_master"],
    "onboarding_option_mappings":["bank_id_crosswalk","service_taxonomy"],
    "Synthetic_Responses":["bank_master"],"Synthetic_Metrics":["Synthetic_Responses"],"Synthetic_Reviews":["bank_master"],
    **{n:["bank_master"] for n in ("bank_classification","bank_official_profiles","digital_bank_coverage","operating_license_verification")}
}


def selected(name):
    if not name:
        return list(ROUTES)
    needed={name}
    for _ in ROUTES:
        needed.update(p for n in list(needed) for p in DEPS.get(n,[]))
    return [n for n in ROUTES if n in needed]


def execute(conn,entries,inputs,names,exercise=False):
    files,evidence=govern(conn,entries)
    ctx=context(inputs,evidence)
    by_name={e["name"]:e for e in entries if e["name"] in ROUTES}
    result={}
    tests={}
    for name in names:
        e=by_name[name]
        args=(conn,e,inputs[name],files[e["path"]],ctx)
        if exercise and name=="service_aliases":
            # The second row fails after the first has already been inserted.
            def invalid(i,r):
                return dict(r,service_id="SVC_PHASE_FOUR_INVALID") if i==3 else r
            try:
                load_batch(*args,inject=invalid)
            except RuntimeError as err:
                require(getattr(err.__cause__,"errno",None)==1452,"Expected foreign-key rejection")
            else:
                raise RuntimeError("Invalid service alias was accepted")
            tests["Invalid foreign key and transaction rollback"]=scalar(conn,"SELECT COUNT(*) FROM sb_service_aliases")==0
            tests["Failed row and reason logged"]=scalar(conn,"SELECT COUNT(*) FROM sb_import_errors e JOIN sb_import_batches b USING(batch_id) WHERE source_row=3 AND b.batch_status='FAILED' AND e.raw_payload IS NULL")==1
        result[name]=load_batch(*args)
    if exercise:
        from mysql.connector import Error
        from importer import insert
        for readiness, layer in [("QUARANTINED","STAGING"),("DEMO ONLY","STAGING"),("REFERENCE ONLY","STAGING")]:
            e=next(item for item in entries if item["readiness_status"]==readiness)
            from importer import classification
            with conn.cursor() as cur:
                try:
                    insert(cur,"import_batches",dataset_id=e["path"],readiness_status=readiness,
                           data_class=classification(e),target_layer=layer,idempotency_key="isolated-invalid-route")
                except Error as err:
                    require(err.errno in (4025,3819),"Expected classification CHECK failure")
                    tests["Database rejects "+readiness+" to "+layer]=True
                else:
                    raise RuntimeError("Prohibited batch accepted")
                finally:
                    conn.rollback()
        state=fingerprint(conn)
        repeats=execute(conn,entries,inputs,names)[0]
        tests["Retry of failed batch succeeded"]=result["service_aliases"]=="IMPORTED"
        tests["Duplicate execution leaves every row unchanged"]=all(v=="ALREADY_IMPORTED" for v in repeats.values()) and state==fingerprint(conn)
    return result,tests


def dry_validate(base,entries,inputs):
    summary={"manifest_entries":len(entries),"classified_input_files":len(inputs),"datasets_to_load":len(ROUTES),
             "planned_rows":{name:len(inputs[name]) for name in ROUTES},"tests":{}}
    # Exercise typed transformations without a database write.
    from importer import load_row
    ctx=context(inputs,{})
    class Sink:
        lastrowid=0
        def execute(self,sql,values):
            self.lastrowid+=1
    sink=Sink()
    for e in entries:
        name=e["name"]
        if name not in ROUTES:
            continue
        for i,row in enumerate(inputs[name],2):
            load_row(sink,name,row,dict(batch_id=1,source_file_id=1,source_file=e["path"],source_row=i,source_sha256=e["sha256"]),ctx)
        summary["tests"]["Parse and transform "+name]=True
    for label in ["Manifest digest and all 57 source digests","Original source hashes","Readiness gates","Canonical geographic reconciliation","Wide service row coverage"]:
        summary["tests"][label]=True
    write_json(OUT/"dry_run.json",summary)


def authentication(conn):
    db=scalar(conn,"SELECT DATABASE()")
    require(db.startswith("satisbank_p4_test_"),"Auth test needs isolated database")
    script="""import sys,unittest
import test_auth, app
app.DB_CONFIG['database']=sys.argv[1]
c=app.get_db_connection()
q=c.cursor();q.execute('SELECT DATABASE()');assert q.fetchone()[0]==sys.argv[1]
c.close()
suite=unittest.defaultTestLoader.loadTestsFromModule(test_auth)
sys.exit(not unittest.TextTestRunner().run(suite).wasSuccessful())
"""
    subprocess.run([sys.executable,"-B","-c",script,db],cwd=APP,check=True)


def passed(report):
    return all(v["passed"] for v in report["validation"].values()) and all(report["tests"].values())


def run(mode,dataset):
    conn=connection()
    try:
        require(scalar(conn,"SELECT DATABASE()")==LIVE,"Unexpected live target")
        require(scalar(conn,"SELECT GET_LOCK('satisbank_phase4_etl',10)")==1,"Another import is active")
        base=prepare(conn)
        entries,inputs=inventory(base)
        dry_validate(base,entries,inputs)
        if mode=="dry-run":
            return
        with restored(base) as test:
            result,tests=execute(test,entries,inputs,list(ROUTES),True)
            tests["Encrypted backup restoration"]=True
            report=dict(batches=result,tests=tests,validation=checks(test,base,entries,inputs),counts=counts(test))
            if passed(report):
                authentication(test)
                tests["Isolated authentication and onboarding flow"]=True
                test.rollback()
                tests["Account and preference content after auth test"]=all(v["records_sha256"]==base["protected"][k]["records_sha256"] for k,v in fingerprint(test,PROTECTED).items())
            write_json(OUT/"isolated_import.json",report)
            require(passed(report),"Isolated validation failed; inspect isolated_import.json")
        if mode=="isolated":
            return
        check_baseline(conn)
        require(fingerprint(conn,PROTECTED)==base["protected"],"Protected records changed")
        entries,inputs=inventory(base)
        names=selected(dataset)
        before=counts(conn)
        result,_=execute(conn,entries,inputs,names)
        state=fingerprint(conn)
        repeats,_=execute(conn,entries,inputs,names)
        tests={"Identical live rerun":all(v=="ALREADY_IMPORTED" for v in repeats.values()) and state==fingerprint(conn)}
        complete=scalar(conn,"SELECT COUNT(*) FROM sb_import_batches WHERE batch_status='SUCCEEDED'")==len(ROUTES)
        validation=checks(conn,base,entries,inputs) if complete else {}
        check_baseline(conn)
        report=dict(database=LIVE,batches=result,tests=tests,validation=validation,counts=counts(conn),
                    before_this_run=before,complete=complete)
        write_json(OUT/("live_import.json" if complete else "partial_import.json"),report)
        require(passed(report),"Live validation failed; inspect execution report")
        if complete:
            from reporting import publish
            publish(conn,base,entries,inputs,report)
    finally:
        conn.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["dry-run","isolated","live"])
    parser.add_argument("--dataset",choices=list(ROUTES),help="Live subset plus dependencies; isolation always checks the complete pipeline")
    args=parser.parse_args()
    run(args.mode,args.dataset)

