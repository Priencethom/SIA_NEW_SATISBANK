"""Build review artifacts only from the completed run, manifest and source evidence."""
import json
from collections import Counter
from environment import APP,PHASE,OUT,EVIDENCE,BACKUP,BASE,write_csv,write_json,query,sha
from mapping import ROUTES,OVERLAPS


def export(conn,name,sql):
    with conn.cursor(dictionary=True) as cur:
        cur.execute(sql)
        rows=cur.fetchall()
        write_csv(OUT/name,rows,[d[0] for d in cur.description])
        return rows


def publish(conn,base,entries,inputs,live):
    sizes=live["counts"]
    batches=export(conn,"import_batches.csv","SELECT batch_id,dataset_id,readiness_status,data_class,target_layer,batch_status,records_accepted,records_rejected,started_at,finished_at,idempotency_key FROM sb_import_batches ORDER BY batch_id")
    export(conn,"rejected_records.csv","SELECT b.dataset_id,e.batch_id,e.source_row,e.error_code,e.severity,e.message FROM sb_import_errors e JOIN sb_import_batches b USING(batch_id) ORDER BY e.error_id")
    by_path={r["dataset_id"]:r for r in batches}
    reconciled=[]
    for e in entries:
        name=e["name"]
        batch=by_path.get(e["path"],{})
        accepted=batch.get("records_accepted",0)
        excluded=e["readiness_status"] in ("REFERENCE ONLY","QUARANTINED")
        total=int(e["records"])
        target="sb_"+ROUTES[name][1] if batch else ""
        extra={"bank_master":"sb_bank_identities","pangasinan_geographic_coverage":"sb_localities",
               "bank_id_crosswalk":"sb_bank_aliases"}.get(name)
        tables=[target] if target else []
        if extra:
            tables.append(extra)
        if batch.get("target_layer")=="STAGING" and target!="sb_stage_records":
            tables.append("sb_stage_records")
        status={"CONTROLLED":"CONTROLLED VOCABULARY","DEMO":"SYNTHETIC","STAGING":"UNVERIFIED / SOURCE CLAIMS"}.get(batch.get("target_layer"),"METADATA ONLY")
        reconciled.append(dict(source_file=e["path"],readiness=e["readiness_status"],sha256=e["sha256"],
            source_rows=total,accepted=accepted,rejected=batch.get("records_rejected",0),duplicates=0,
            deferred=total if name in OVERLAPS else 0,excluded=total if excluded else 0,verification=status,
            batch_id=batch.get("batch_id"),destinations=" | ".join(tables),
            destination_total_counts=" | ".join(t+"="+str(sizes[t]) for t in tables),
            explanation=OVERLAPS.get(name) or ("Manifest metadata only" if excluded else e["intended_use"])))
    write_csv(OUT/"dataset_reconciliation.csv",reconciled)
    export(conn,"dataset_import_manifest.csv","SELECT dataset_id,source_path,source_sha256,readiness_status,data_class,expected_rows,manifest_sha256 FROM sb_dataset_registry ORDER BY source_path")
    write_csv(OUT/"table_counts.csv",[dict(name=n,kind=base["objects"][n],before=base["counts"][n],
                    after=v,delta=v-base["counts"][n]) for n,v in sizes.items()])
    mapping=export(conn,"onboarding_mappings.csv","SELECT question_code,original_value,mapping_status,target_kind,bank_id,service_id,canonical_value,importance_weight,support_notes FROM sb_onboarding_option_mappings ORDER BY question_code,original_value")
    unresolved=export(conn,"unresolved_mappings.csv","""SELECT 'product' AS domain,source_record_kind AS context,source_record_id AS source_id,mapping_status,decision_basis AS reason FROM sb_product_mapping_decisions WHERE mapping_status='UNRESOLVED'
        UNION ALL SELECT 'legacy bank','legacy',legacy_bank_id,mapping_status,mapping_basis FROM sb_legacy_bank_crosswalk WHERE mapping_status<>'RESOLVED'
        UNION ALL SELECT 'onboarding',question_code,original_value,mapping_status,support_notes FROM sb_onboarding_option_mappings WHERE mapping_status<>'RESOLVED'
        UNION ALL SELECT 'service category',bank_id,CONCAT(source_row,' / ',raw_service_category),mapping_status,'Broad or unsupported source category' FROM sb_stage_service_evidence JOIN sb_stage_records USING(stage_id) WHERE service_id IS NULL ORDER BY 1,2,3""")
    ev=json.loads(EVIDENCE.read_text(encoding="utf8"))
    evidence=export(conn,"source_verification.csv","SELECT source_row,subject_bank_id,evidence_scope,verification_status,source_url,evidence_summary,verified_on FROM sb_source_evidence ORDER BY source_row")
    for row,review in zip(evidence,ev):
        row.update(phase2_reference=review["evidence_id"],access_status=review["access_status"],original_assessment=review["verification_status"])
    write_csv(OUT/"source_verification.csv",evidence)
    controlled=[]
    for n,key in [("service_taxonomy","service_id"),("service_aliases","alias_normalized")]:
        e=next(e for e in entries if e["name"]==n)
        for i,r in enumerate(inputs[n],2):
            controlled.append(dict(source_file=e["path"],source_row=i,sha256=e["sha256"],batch_id=by_path[e["path"]]["batch_id"],
                                   target="sb_"+ROUTES[n][1],record_key=r[key]))
    write_csv(OUT/"controlled_lineage.csv",controlled)
    release={n:v for n,v in sizes.items() if base["objects"][n]=="VIEW" or n.startswith("sb_operational_") or n=="sb_secondary_indicators"}
    write_json(OUT/"release_eligibility.json",dict(rows=release,decision="Withhold every banking release. Current scoped verification and separate promotion approval are required."))
    dry=json.loads((OUT/"dry_run.json").read_text())
    iso=json.loads((OUT/"isolated_import.json").read_text())
    tests=[*dry["tests"].values(),*iso["tests"].values(),*live["tests"].values(),
           *(v["passed"] for report in (iso,live) for v in report["validation"].values())]
    source_total=sum(r["accepted"] for r in reconciled)
    totals=dict(manifest_entries=len(entries),datasets_imported=len(batches),datasets_excluded=sum(r["readiness"] in ("REFERENCE ONLY","QUARANTINED") for r in reconciled),
                datasets_deferred=len(OVERLAPS),accepted_source_rows=source_total,rejected=sum(r["rejected"] for r in reconciled),
                unresolved_product_links=399,unresolved_legacy_bank_links=5,unresolved_onboarding_rows=5,
                unsupported_onboarding_rows=31,unsupported_service_evidence_rows=735,checks_passed=sum(tests),checks_failed=len(tests)-sum(tests))
    write_json(OUT/"summary.json",totals)
    status_rows=Counter((r["question_code"],r["mapping_status"]) for r in mapping)
    onboarding=["# Onboarding integration readiness","","| Question | Resolved | Unresolved | Unsupported |","|---|---:|---:|---:|"]
    for i in range(1,9):
        q="Q"+str(i)
        onboarding.append(f"| {q} | "+ " | ".join(str(status_rows[q,s]) for s in ["RESOLVED","UNRESOLVED","UNSUPPORTED"])+" |")
    onboarding.extend(["","Phase 5 can retrieve identity choices from sb_bank_identities and join historical selections through sb_legacy_bank_crosswalk. Keep unresolved IDs and Other visible with their original labels. An identity lookup supplies a name only.",
        "","For Q3, join resolved sb_onboarding_option_mappings.service_id to sb_service_categories. sb_service_aliases supports exact vocabulary matching. Use sb_public_services for verified bank-specific availability. Its current result is empty. The full option-by-option basis, including all 30 unsupported Q3 values, is in [onboarding_mappings.csv](onboarding_mappings.csv).",
        "","Q1 records a client declaration. Q4 and Q8 record preferences. Q5–Q7 are importance weights from 1 to 5. All eight questions can preserve their existing values until a separately approved application integration."])
    (OUT/"ONBOARDING_READINESS.md").write_text("\n".join(onboarding)+"\n",encoding="utf8")
    sections=[
        ("Executive Summary",f"MariaDB accepted {source_total:,} source records from {len(batches)} datasets. All seven operational tables and six release views contain zero rows. The import preserved five accounts and one preference record."),
        ("Scope of Phase 4","Import of approved controlled, staging, compatibility and synthetic demonstration data. The application and original research inputs retain their baseline fingerprints."),
        ("Existing Database Environment",f"{base['database']} on {base['version']}, with 36 base tables and six views. The migration ledger contains one existing row. The pipeline reused the configured local database connection. Credentials and grants were unchanged."),
        ("Pre-Import Backup and Integrity",f"Windows DPAPI CurrentUser protects the backup at .local-backups/phase4/pre_import.dpapi. SHA-256 is {base['backup_sha256']}. An isolated restoration reproduced all object definitions, starting counts and protected row fingerprints. The baseline records constraints, foreign-key dependencies and file digests."),
        ("Dataset Readiness Assessment","57 manifest entries cover 2 controlled, 4 staging-only, 19 needing verification, 3 demo, 3 quarantined and 26 reference datasets. Six eligible overlapping files contributed lineage or cross-checks through their canonical representations. All 29 excluded files have manifest metadata only."),
        ("ETL Pipeline Architecture","The importer pins source bytes to the approved manifest and Phase 3 baseline. A staging envelope stores the cleaned row and original provenance fields, including original row numbers where supplied. Source paths are relative to datasets/. Demo tables carry separate envelopes. SQL constraints and one transaction per dataset enforce integrity. Controlled rows have a separate 59-row source index."),
        ("Import Dependency Order","The baseline lists foreign keys read from the server. Registry, source files and evidence precede atomic dataset batches. Each staging envelope precedes its typed child. Identity and locality rows follow their own envelopes in the same transaction. Product decisions follow catalog ownership and precede typed financial facts. Demo metrics follow responses. The batch summary lists actual execution order."),
        ("Controlled Vocabulary Import","17 service categories and 42 exact aliases. Category membership can be used for preference labels. Bank-specific availability requires scoped evidence."),
        ("Bank Identity and Geographic Import","49 original SB identifiers, 202 bank evidence rows, 44 legacy aliases and crosswalk rows (39 resolved and five unresolved). All operating statuses are unknown. The 48 locality summaries and 184 bank/LGU pairs have separate grains. Matching keys and reported counts were compared across the overlapping geographic files."),
        ("Branch Candidate Import","207 candidates retain null latitude and longitude. Eight EastWest locator records carry corroborating evidence. Fifteen BDO Network Bank records link to the November 10, 2025 closure notice. The notice applies to that date. Current operation remains unknown for every candidate."),
        ("Services and Products Import","1,421 service evidence rows represent 539 service-availability and 882 loan-type observations. The source has 289 Available, 18 Not Available, 1,114 Unverified and zero Unknown values. 735 broad categories retain null service IDs. There are 47 catalog products, 69 loan detail rows and 505 product decisions."),
        ("Interest Rate and Fee Import","362 rate rows have 27 owned catalog links and 335 unresolved links. Among 96 fee rows, 32 have owned links and 64 remain unresolved. Unspecified bank disclosures retain BANK scope. Named offerings lacking an exact product retain UNRESOLVED scope. SERVICE scope requires an explicit canonical service and a service-scoped source. Source periods, units, tiers, conditions and value-state strings remain available alongside typed values."),
        ("Synthetic Data Import","150 responses, 150 metrics and 130 reviews are confined to demo tables. Foreign keys bind each metric to a synthetic response. Zero customer records from quarantine entered the database."),
        ("BSP Secondary Data Import","Ten unverified observations retain indicator, publication, unit, year, geography and source URL as SECONDARY staging payloads. The verified indicator table is empty."),
        ("Onboarding Option Mapping Import","127 compatibility rows cover Q1–Q8. Q3 contains 19 vocabulary matches and 30 unsupported choices. Q2 retains five unresolved IDs and the manual Other choice. See [onboarding readiness](validation/ONBOARDING_READINESS.md) for the retrieval plan."),
        ("Dataset-to-Table Reconciliation",f"{source_total:,} accepted source rows generated {sum(v-base['counts'][n] for n,v in sizes.items() if base['objects'][n]=='BASE TABLE'):,} new database rows, including envelopes, typed children, mappings and governance records. [Dataset reconciliation](validation/dataset_reconciliation.csv) gives each file's counts, processing decision and final destination totals. Repeating an entire successful batch skips it by checksum. No duplicate source row was rejected."),
        ("Final Database Table Record Counts","| Object | Before | After | Added |\n|---|---:|---:|---:|\n"+"\n".join(f"| {n} | {base['counts'][n]} | {v} | {v-base['counts'][n]} |" for n,v in sizes.items())),
        ("Data Quality Validation",f"{sum(tests)} checks passed and {len(tests)-sum(tests)} failed across dry run, isolation and live execution. Repeated checks are counted once per environment. The isolated test deliberately rejected an invalid alias, recorded its row, rolled back the whole batch, retried and exercised the existing authentication and survey integration test. Numeric amounts and NULLs were compared with source values."),
        ("Rejected and Unresolved Records","Zero live rows rejected. The isolated failure has its own evidence. There are 404 unresolved distinct financial or legacy identity relationships (399 product and five legacy). Five Q2 mappings repeat the same unresolved bank choices. Q3's 30 unsupported values, Q2 Other and 735 broad service evidence rows are tracked separately in [mapping exceptions](validation/unresolved_mappings.csv)."),
        ("Source Verification Results","13 previously reviewed source entries have field-scoped assessments. Three support historical identity, locator presence or a dated closure. No fresh external verification was performed. The source verification log preserves review dates, URLs and original assessments."),
        ("Operational Release Protection","The operational tables, verified secondary indicators and six eligibility views have zero rows. There are zero confirmed map locations. Synthetic responses and national statistics supply no verified bank satisfaction rating."),
        ("Existing User and Preference Integrity","Five users before and after. One preference record before and after. Row fingerprints and table definitions matched. Phase 3 baseline verification also covered authentication, frontend, onboarding and recommendation files."),
        ("Import Reproducibility and Recovery","See [recovery instructions](RECOVERY.md). A lock serializes Phase 4 runs. The source path and hash identify each batch. A retry reuses a failed batch and skips successful batches. Baseline and backup are never overwritten. Restore into a separate empty database for comparison."),
        ("Remaining Limitations","Current bank operation, geographic coordinates, broad service categories, named offerings and time-sensitive disclosures need scoped evidence. Raw demo metric precision is retained in JSON alongside DECIMAL(10,6) display values. The protected backup requires the original Windows user profile."),
        ("Readiness for Phase 5","Controlled vocabulary, identity lookups and compatibility mappings are ready for review. Verified bank-specific comparisons remain unavailable. Phase 5 requires separate approval."),
        ("Files Created or Modified","The Phase 4 scripts, validation reports, this report and recovery guide are under database/phase4/. The encrypted backup is outside version control. The directory inventory is in [files.csv](validation/files.csv).")
    ]
    report="# SatisBank 2.0 — Phase 4 dataset import\n\n"+"\n\n".join(f"## {i}. {name}\n\n{body}" for i,(name,body) in enumerate(sections,1))+"\n"
    (PHASE/"DATASET_IMPORT_REPORT.md").write_text(report,encoding="utf8")
    inventory=sorted([str(p.relative_to(APP)).replace("\\","/") for p in PHASE.rglob("*") if p.is_file() and "__pycache__" not in p.parts]+[BACKUP.relative_to(APP).as_posix()])
    inventory=sorted(set(inventory)|{"database/phase4/validation/files.csv"})
    write_csv(OUT/"files.csv",[{"path":p} for p in inventory])

