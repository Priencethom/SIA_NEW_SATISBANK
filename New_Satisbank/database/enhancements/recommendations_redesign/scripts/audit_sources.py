"""Read-only Recommendations eligibility/catalog audit; no private records exported."""
import csv,json
from snapshot_recommendations import snapshot,OUT,APP
from module_data import rows,recommendation_rows,satisfaction
from bank_profile_data import directory
from recommendation_config import DEFAULT
with snapshot.connection() as conn:
    conn.start_transaction(consistent_snapshot=True)
    counts={name:rows(conn,"SELECT COUNT(*) AS n FROM "+name)[0]["n"] for name in
        ["users","user_preferences","sb_saved_banks","sb_saved_comparisons","sb_bank_identities","sb_service_categories","sb_service_aliases","sb_public_banks"]}
    measures=satisfaction(conn);entries=directory(conn)
    released=recommendation_rows(conn,"sb_public_banks")
checks=dict(original_43_directory=len(entries)==43 and all(e["resolved"] for e in entries),
    canonical_49_preserved=counts["sb_bank_identities"]==49,canonical_17_services=counts["sb_service_categories"]==17,
    existing_42_aliases=counts["sb_service_aliases"]==42,no_live_released_candidates=len(released)==0,
    genuine_satisfaction_unavailable=not measures,original_coverage_70=DEFAULT.minimum_coverage==70,
    original_configuration_7_1=DEFAULT.version=="7.1")
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,counts=counts,
    live_eligible_banks=len(released),live_recommendation_count=0,
    limitations="No released operational bank candidates or eligible satisfaction measurements; no synthetic or quarantined facts read.",
    configuration=dict(version=DEFAULT.version,minimum_coverage=DEFAULT.minimum_coverage,minimum_assessable_criteria=DEFAULT.minimum_assessable_criteria,minimum_match=DEFAULT.minimum_match))
(OUT/"validation/source_audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
with (OUT/"bank_directory_coverage.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=["bank_id","name","resolved","aliases"]);writer.writeheader()
    for e in entries:writer.writerow(dict(bank_id=e["bank_id"],name=e["official_name"],resolved=e["resolved"],aliases="; ".join(e["aliases"])))
print("Read-only source audit",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise SystemExit(1)
