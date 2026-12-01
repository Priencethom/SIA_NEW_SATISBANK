"""Manifest-pinned, insert-only dataset loader with atomic batch recovery."""
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from environment import DATA,EVIDENCE,MANIFEST,records,require,sha,query,quote,scalar
from mapping import ROUTES,OVERLAPS,mapping_status,typed

CLASS = {"READY FOR IMPORT":"CONTROLLED","STAGING ONLY":"BANKING","NEEDS VERIFICATION":"BANKING",
         "DEMO ONLY":"SYNTHETIC","REFERENCE ONLY":"REFERENCE","QUARANTINED":"QUARANTINED"}
EXPECTED = dict(zip(CLASS,[2,4,19,3,26,3]))


def inventory(base):
    require(sha(MANIFEST)==base["manifest_sha256"],"Manifest drift")
    entries=records(MANIFEST)
    require(Counter(e["readiness_status"] for e in entries)==EXPECTED,"Readiness distribution mismatch")
    upstream={r["source_file"]:r["sha256_before"] for r in
              records(DATA/"validation/verification_logs/original_dataset_checksums.csv")}
    for rel,digest in upstream.items():
        require(sha(DATA/rel)==digest,"Original file changed: "+rel)
    inputs={}
    for e in entries:
        path=e["cleaned_file"] or e["source_file"]
        e.update(path=path,name=Path(path).stem)
        require(sha(DATA/path)==e["sha256"],"Manifest checksum mismatch: "+path)
        status=e["readiness_status"]
        if status in ("QUARANTINED","REFERENCE ONLY"):
            continue
        name=e["name"]
        require(name in ROUTES or name in OVERLAPS,"Missing dataset route: "+path)
        require(name not in inputs,"Duplicate source route")
        rows=records(DATA/path)
        require(len(rows)==int(e["records"]),"Source count mismatch: "+path)
        for i,r in enumerate(rows,2):
            require(None not in r and None not in r.values(),"Malformed CSV row "+path+" "+str(i))
            if r.get("source_sha256"):
                require(r["source_sha256"]==upstream[r["source_file"]] and int(r["source_row"])>=2,
                        "Invalid upstream lineage: "+path)
        inputs[name]=rows
    require(set(inputs)==set(ROUTES)|set(OVERLAPS),"Missing eligible datasets")
    # Compare the multiplicity as well as the count on each bank/locality pair.
    keys=lambda name,b,l,c:Counter((r[b],r[l],int(r[c])) for r in inputs[name])
    matrix=keys("branch_presence_matrix","master_bank_id","city_or_municipality","reported_branches_source")
    for args in [("pangasinan_lgu_matrix","bank_id","city_or_municipality","reported_branches_source"),
                 ("locality_evidence","bank_id","locality","reported_branches")]:
        require(matrix==keys(*args),"Overlapping geographic sources disagree")
    require(keys("pangasinan_lgu_summary","lgu_id","city_municipality","source_reported_branches")==
            keys("pangasinan_geographic_coverage","lgu_id","city_municipality","source_reported_branches"),
            "Locality totals disagree")
    for name in ("service_availability","loan_types"):
        wide={(r["source_file"],r["source_row"]) for r in inputs[name]}
        long={(r["source_file"],r["source_row"]) for r in inputs["bank_service_evidence"]
              if Path(r["source_file"]).stem==name}
        require(wide==long,"Missing normalized wide source row")
    return entries,inputs


def insert(cur,table,**values):
    cols=",".join(quote(k) for k in values)
    cur.execute("INSERT INTO "+quote("sb_"+table)+" ("+cols+") VALUES ("+
                ",".join(["%s"]*len(values))+")",tuple(values.values()))
    return cur.lastrowid


def classification(e):
    return "SECONDARY" if e["name"]=="BSP_Secondary_Data" else CLASS[e["readiness_status"]]


def govern(conn,entries):
    def source(cur,path,digest,kind):
        found=query(conn,"SELECT source_file_id FROM sb_source_files WHERE source_file=%s AND source_sha256=%s",(path,digest))
        if found:
            return found[0][0]
        return insert(cur,"source_files",source_file=path,source_sha256=digest,source_kind=kind,
                      observed_at=datetime.now(timezone.utc).replace(tzinfo=None))
    files={}
    evidence={}
    try:
        with conn.cursor() as cur:
            for e in entries:
                path=e["path"]
                data=(path,e["sha256"],e["readiness_status"],classification(e),int(e["records"]),sha(MANIFEST))
                found=query(conn,"SELECT source_path,source_sha256,readiness_status,data_class,expected_rows,manifest_sha256 FROM sb_dataset_registry WHERE dataset_id=%s",(path,))
                if found:
                    require(found[0]==data,"Conflicting registry: "+path)
                else:
                    insert(cur,"dataset_registry",**dict(zip(("source_path","source_sha256","readiness_status","data_class","expected_rows","manifest_sha256"),data)),dataset_id=path)
                files[path]=source(cur,path,e["sha256"],"CSV")
            file_id=source(cur,EVIDENCE.relative_to(DATA).as_posix(),sha(EVIDENCE),"DOCUMENT")
            for i,r in enumerate(json.loads(EVIDENCE.read_text(encoding="utf8")),1):
                key=r["evidence_id"]
                scope={"EV-003":"HISTORICAL_IDENTITY","EV-004":"LOCATOR_LISTING","EV-005":"DATED_CLOSURE",
                       "EV-007":"RATE_TERMS","EV-008":"PRODUCT_TERMS","EV-009":"PRODUCT_TERMS"}.get(key,"OTHER")
                found=query(conn,"SELECT evidence_id FROM sb_source_evidence WHERE source_file_id=%s AND source_row=%s",(file_id,i))
                bank=re.search(r"SB-\d{3}",r["subject"])
                evidence[key]=found[0][0] if found else insert(cur,"source_evidence",source_file_id=file_id,source_row=i,
                      source_url=r["source_url"],subject_bank_id=bank[0] if bank else None,evidence_scope=scope,
                      verification_status="CORROBORATED" if key in ("EV-003","EV-004","EV-005") else "UNVERIFIED",
                      evidence_summary=r["evidence_summary"],verified_on=r["verification_date"])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return files,evidence


def context(inputs,evidence):
    products={}
    for name,kind,key in [("product_catalog","CATALOG","unique_product_id"),("interest_rates","RATE","unique_rate_id"),
                          ("fees_and_balances","FEE","unique_fee_id")]:
        for r in inputs[name]:
            products[r["source_file"],r["source_row"]]=(kind,r[key],r)
    return dict(products=products,evidence=evidence,localities={r["city_municipality"]:r["lgu_id"]
                for r in inputs["pangasinan_geographic_coverage"]})


def load_row(cur,name,r,lineage,ctx):
    entity,table=ROUTES[name]
    write=lambda table,**v:insert(cur,table,**v)
    if name=="service_aliases":
        write(table,**r)
        return
    if name=="service_taxonomy":
        write(table,**{k:r[k] for k in ("service_id","service_name","service_code","taxonomy_version")})
        return
    raw=json.dumps(r,ensure_ascii=False)
    if entity=="DEMO":
        require(r["data_classification"]=="DEMO ONLY" and r["verified_research_eligible"]=="NO","Invalid synthetic classification")
        keys={"Synthetic_Responses":["respondent_id","bank_id"],"Synthetic_Metrics":["respondent_id","service_quality","digital_banking","loyalty"],
              "Synthetic_Reviews":["review_id","bank_id","rating","review_text"]}[name]
        values={k:r[k] or None for k in keys}
        if name=="Synthetic_Metrics":
            values["trust_security"]=r["trust_and_security"] or None
        write(table,**values,raw_payload=raw,**lineage)
        return
    natural=next((r[k] for k in ("candidate_id","unique_rate_id","unique_fee_id","unique_product_id","loan_id",
                   "legacy_bank_id","indicator","bank_id","lgu_id") if r.get(k)),str(lineage["source_row"]))
    ev=r.get("evidence_id") or r.get("historical_identity_evidence_id")
    stage=write("stage_records",**lineage,dataset_id=lineage["source_file"],entity_type=entity,
                data_class="SECONDARY" if entity=="OTHER" else "BANKING",source_evidence_id=ctx["evidence"].get(ev),
                record_key=natural,raw_payload=raw,mapping_status=mapping_status(name,r),
                verification_status="PARTIAL" if ev else "UNVERIFIED")
    typed(write,name,r,stage,ctx)


def load_batch(conn,e,rows,file_id,ctx,inject=None):
    name=e["name"]
    require(name in ROUTES,"Excluded file cannot be loaded")
    layer={"CONTROLLED":"CONTROLLED","DEMO":"DEMO"}.get(ROUTES[name][0],"STAGING")
    allowed={"CONTROLLED":{"READY FOR IMPORT"},"DEMO":{"DEMO ONLY"},"STAGING":{"STAGING ONLY","NEEDS VERIFICATION"}}
    require(e["readiness_status"] in allowed[layer],"Unauthorized batch route")
    key=hashlib.sha256((e["path"]+"|"+e["sha256"]).encode()).hexdigest()
    prior=query(conn,"SELECT batch_id,batch_status,records_accepted FROM sb_import_batches WHERE idempotency_key=%s",(key,))
    if prior and prior[0][1]=="SUCCEEDED":
        require(prior[0][2]==len(rows),"Completed batch count conflict")
        return "ALREADY_IMPORTED"
    with conn.cursor() as cur:
        if prior:
            batch=prior[0][0]
            cur.execute("UPDATE sb_import_batches SET batch_status='RUNNING',started_at=UTC_TIMESTAMP(),finished_at=NULL,records_rejected=0 WHERE batch_id=%s",(batch,))
        else:
            batch=insert(cur,"import_batches",dataset_id=e["path"],data_class=classification(e),target_layer=layer,
                         readiness_status=e["readiness_status"],batch_status="RUNNING",idempotency_key=key,started_at=datetime.now(timezone.utc).replace(tzinfo=None))
        conn.commit()
        line=None
        try:
            for line,r in enumerate(rows,2):
                lineage=dict(batch_id=batch,source_file_id=file_id,source_file=e["path"],source_row=line,source_sha256=e["sha256"])
                load_row(cur,name,inject(line,r) if inject else r,lineage,ctx)
            cur.execute("UPDATE sb_import_batches SET batch_status='SUCCEEDED',records_accepted=%s,finished_at=UTC_TIMESTAMP() WHERE batch_id=%s",(len(rows),batch))
            conn.commit()
        except Exception as exc:
            conn.rollback()
            code=type(exc).__name__+"_"+str(getattr(exc,"errno","VALIDATION"))
            insert(cur,"import_errors",batch_id=batch,source_row=line,error_code=code,severity="ERROR",
                   message="Dataset transaction rolled back. Inspect the source row and constraint with a local reviewer.")
            cur.execute("UPDATE sb_import_batches SET batch_status='FAILED',records_rejected=1,finished_at=UTC_TIMESTAMP() WHERE batch_id=%s",(batch,))
            conn.commit()
            raise RuntimeError(f"{name} row {line}: {code}") from exc
    return "IMPORTED"

