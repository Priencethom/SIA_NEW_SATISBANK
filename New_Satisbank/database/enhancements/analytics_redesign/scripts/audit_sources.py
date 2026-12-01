"""Read-only schema/count audit. No user data, raw reviews or quarantined research read."""
import csv,json
from snapshot_analytics import snapshot,OUT,APP
from bank_profile_data import directory
import module_data as data
import analytics_sources as sources
from analytics_statistics import survey_summary,review_summary
with snapshot.connection() as conn:
    tables=[next(iter(r.values())) for r in data.rows(conn,"SHOW TABLES")]
    identities={r["bank_id"]:r for r in data.rows(conn,"SELECT bank_id,official_name FROM sb_bank_identities")}
    entries=directory(conn)
    survey=sources.survey(conn);reviews=sources.reviews(conn);bsp=sources.bsp(conn)
    demo_survey=sources.demo_survey(conn);demo_reviews=sources.demo_reviews(conn)
    s=survey_summary(demo_survey["records"],True,identities);r=review_summary(demo_reviews["records"],True,identities)
    counts={name:data.rows(conn,"SELECT COUNT(*) AS n FROM "+name)[0]["n"] for name in
        ["users","user_preferences","sb_saved_banks","sb_saved_comparisons","sb_bank_identities","sb_demo_responses",
         "sb_demo_metrics","sb_demo_reviews","sb_secondary_indicators"]}
    evidence=data.rows(conn,"SELECT evidence_scope,verification_status,COUNT(*) AS n FROM sb_source_evidence GROUP BY evidence_scope,verification_status")
    stage=data.rows(conn,"SELECT data_class,COUNT(*) AS n FROM sb_stage_records GROUP BY data_class")
checks={
    "original directory 43 all resolved":len(entries)==43 and all(e["resolved"] for e in entries),
    "canonical identities remain 49":len(identities)==49,
    "genuine survey store unavailable":not survey["available"] and not survey["records"] and not survey["aggregates"],
    "genuine app review store unavailable":not reviews["available"] and not reviews["records"],
    "secondary indicators have no eligible current records":not bsp,
    "demo respondents 150 with 130 actual clients":s["count"]==150 and s["cards"][0]["n"]==130,
    "demo prospective 20 explicitly excluded from actual ratings":s["respondents"][1]["count"]==20,
    "demo reviews 130 separately classified":r["count"]==130 and r["classified"]==130,
}
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    counts=counts,evidence_classification_counts=evidence,staging_classification_counts=stage,table_names=tables,
    genuine_raw_stores="No approved genuine survey observation, app review or sentiment observation store is available.",
    synthetic=dict(respondents=s["count"],respondent_types=s["respondents"],valid_overall_n=s["cards"][0]["n"],
        app_reviews=r["count"],sentiment=r["sentiment"],methods=r["methods"]),
    bsp_eligible=len(bsp),read_policy="Only schema, aggregates, canonical catalogs and whitelisted existing synthetic fields inspected. No account values, private preferences, review texts or quarantine files read.")
(OUT/"validation/source_audit.json").write_text(json.dumps(result,indent=2,default=str),encoding="utf-8")
with (OUT/"bank_directory_coverage.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=["canonical_bank_id","display_name","resolved","aliases"])
    writer.writeheader()
    for e in entries:writer.writerow(dict(canonical_bank_id=e["bank_id"],display_name=e["official_name"],resolved=e["resolved"],aliases="; ".join(e["aliases"])))
print("Read-only source audit",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise SystemExit(1)
