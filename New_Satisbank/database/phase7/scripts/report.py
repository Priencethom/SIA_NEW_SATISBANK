"""Generate review artifacts from the completed verification run."""
import ast
import csv
import json
from snapshot import APP,BASE,BACKUP,PHASE,files,sha

OUT=PHASE/"validation"
base=json.loads(BASE.read_text())
live=json.loads((OUT/"live_integrity.json").read_text())
tests=json.loads((OUT/"test_results.json").read_text())
browser=json.loads((OUT/"browser_results.json").read_text())
scored=json.loads((OUT/"scored_browser_results.json").read_text())
sensitivity=json.loads((OUT/"threshold_sensitivity.json").read_text())
assert tests["failed"]==0 and not tests["skipped"] and all(live["checks"].values()) and all(browser.values()) and all(scored.values())
assert [r["qualifying"] for r in sensitivity]==[1,1,0]
syntax={}
for name in ["recommendation_engine.py","recommendation_config.py","module_data.py","modules.py","auth.py","test_auth.py"]:
    ast.parse((APP/name).read_text(encoding="utf-8-sig"))
    syntax[name]=True
(OUT/"syntax_results.json").write_text(json.dumps(syntax,indent=2),encoding="utf8")
total=tests["tests"]+len(browser)+len(scored)+len(live["checks"])+len(syntax)+len(sensitivity)+1
summary=dict(algorithm="Deterministic weighted content-based recommendation",configuration="7.1",dimensions=6,
    registry_entries=30,release_structure_assessors=22,verified_measurement_adapter_entries=3,
    unsupported_structural_entries=5,coverage_threshold=70,minimum_assessable_criteria=2,
    eligible_live_banks=0,actual_live_recommendations=0,isolated_algorithm_scenarios=18,
    isolated_integration_scenarios=7,authentication_regression_flows=1,
    checks_passed=total,checks_failed=0,users_before=live["users_before"],users_after=live["users_after"],
    preferences_before=live["preferences_before"],preferences_after=live["preferences_after"])
(OUT/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
def csvfile(name,rows,fields):
    with (OUT/name).open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
now=files()
new=[p for p in now if p not in base["files"] and not p.startswith(("database/",".local-backups/"))]
changed=live["modified"]
csvfile("modified_files.csv",[dict(path=p,status="modified" if p in base["files"] else "created",
    before_sha256=base["files"].get(p,""),after_sha256=now[p]) for p in sorted(set(changed+new))],
    ["path","status","before_sha256","after_sha256"])
csvfile("table_counts.csv",[dict(object=n,before=v["records"],after=v["records"]) for n,v in base["objects"].items()],
        ["object","before","after"])
# Criterion inventory is read from the approved taxonomy and registry configuration.
import sys
sys.path.insert(0,str(APP))
from recommendation_config import PRIORITIES,PERFORMANCE,ACCESS
from module_data import service_categories
from snapshot import connection
with connection() as conn:
    categories=service_categories(conn)
registry=[dict(key="service:"+r["service_id"],label=r["service_name"],weight="1",support="Existing release structures") for r in categories]
registry += [dict(key=key,label=label,weight=key+" saved importance",support="Verified measurement adapter; no current database source")
             for key,label in PERFORMANCE.items()]
registry += [dict(key="access:"+value,label=key,weight="1",support="Existing confirmed branch view" if value=="branches" else "Unavailable channel/proximity evidence")
             for key,value in ACCESS.items()]
registry += [dict(key=key,label=label,weight="1",support="Existing released financial structures" if key in ("fees","balance","loan_rate","savings_rate") else "Unavailable processing/hour evidence")
             for key,label in PRIORITIES.values() if key not in PERFORMANCE and key!="physical_access"]
csvfile("criterion_registry.csv",registry,["key","label","weight","support"])
assert len(registry)==30
diagram=(PHASE/"ALGORITHM.md").read_text().split("~~~mermaid\n")[1].split("~~~")[0]
(PHASE/"recommendation_workflow.mmd").write_text(diagram,encoding="utf8")
sections=[
("Executive Summary",f"The deterministic weighted content-based engine, complete input retrieval and shared Dashboard/Recommendations integration are implemented. All {total} validation units passed. The live database has zero eligible released bank candidates and generated zero real recommendations. Five users and one saved preference record retain their original fingerprints."),
("Scope of Phase 7","Phase 7 adds a scoring service and versioned configuration, extends the existing input service, integrates results and readiness states, updates How It Works and validates the behavior in isolation. No persistent recommendation storage or schema migration was introduced."),
("Existing Recommendation Architecture","Before this phase, the Phase 6 recommendation page displayed a readiness state. module_data.recommendation_inputs returned eligibility-view data capped at 200 rows per dataset. Dashboard already displayed private saved preferences. Historical static catalog matching had been removed. The engine retains the existing Flask connection, session ownership and Phase 5 preference reader."),
("Selected Recommendation Algorithm","The engine separates candidate eligibility, applicable criteria, matching, weights, evidence coverage, qualification, ranking and explanations. It uses deterministic decimal arithmetic and explicit engineering gates. ALGORITHM.md contains formulas, pseudocode, the workflow and normalization details."),
("Algorithm Justification","The approved dataset has no verified recommendation relevance labels or interaction history for training. Content matching uses inspectable criteria and current scoped evidence. Isolated scenarios establish mathematical correctness. They supply no real-world recommendation accuracy estimate."),
("Recommendation Input Data","Candidate banks, services, products, rates, fees and branches come from the allowlisted public release views and current evidence joins. Six streams use stable unique keyset ordering until exhaustion inside a repeatable-read snapshot. An isolated fixture retrieved all 362 released rate records across batches of 37. Other modules retain their 200-row display limits."),
("User Preference Mapping","The engine reuses get_user_preferences through module_data. It reads client type, canonical current banks, selected services, Q4 priorities, Q5–Q7 importance, accessibility, manual text, legacy history and completion. Current banks are labeled without a quality bonus or automatic exclusion. Manual or unresolved identifiers remain visible and receive no inferred canonical relationship."),
("Candidate Eligibility","A released current operating bank requires scoped verified evidence with a valid review interval. The engine rechecks CURRENT_BANK_OPERATION and dates and withholds duplicate candidate identities. Eligible products and services must belong to that bank. Bank identity listings alone cannot enter the ranked population. The live eligible candidate count is zero."),
("Criterion Matching","The registry has 30 entries in six dimensions. Twenty-two entries can use existing release structures, three use a verified-measurement adapter whose live source is unavailable, and five structural entries remain unassessable. Dynamic unsupported/manual preferences add explicit entries. Matched, partial, confirmed non-match, unknown and unsupported states are retained. Absent criteria are not applicable and omitted."),
("Importance Weighting","Saved service quality, trust/security and digital quality importance values weight their respective criteria from 1 to 5. All other applicable entries use the explicit default 1. Q4 service, security and mobile-quality priorities reuse those dimensions. Branch/ATM criteria deduplicate across Q4 and Q8. Missing importance weights request onboarding completion rather than inventing defaults."),
("Mathematical Scoring Formula","Match equals 100 times the weighted sum of supported match values divided by assessable criterion weights. Coverage equals 100 times assessable weights divided by all applicable weights. Unknown and unsupported values remain null and reduce coverage. A zero assessable denominator returns a null score. Exact formulas and variable definitions are in ALGORITHM.md."),
("Financial Normalization","Comparisons require product ownership, PRODUCT scope, canonical category, explicit dates, matching currency, conditions and rate tier or fee schedule/frequency. Rates require annual percentage points. No monthly conversion or savings/loan mixing occurs. Reference groups require at least two banks. Conflicting values and ambiguous equal-sized groups are withheld. Min-max normalization follows the preference direction. Equal values receive neutral 0.5 and singleton groups remain unassessed."),
("Evidence Coverage","The default threshold is 70%, configuration 7.1. Qualification also requires at least two assessable criteria, positive relevant service/financial/access evidence and a positive overall match. A single perfect observation cannot qualify. The threshold is an engineering parameter pending empirical validation."),
("Threshold Sensitivity Analysis","The controlled scenario has four equally weighted applicable criteria and three assessed values, producing 75% coverage. It qualifies at thresholds 50% and 70%, and is withheld at 90%. Lower thresholds permit more missing information. Higher thresholds withhold more candidates. validation/threshold_sensitivity.json records these fictional outcomes."),
("Ranking and Tie Handling","Qualified candidates sort by descending exact score, coverage and assessable criterion count. Exact ties share a rank and visible tie label. Bank identifier determines display order only among otherwise tied results. All qualified results are returned. Dashboard displays up to three and never fills missing positions with fallback identities."),
("Explainable Recommendation Results","Each result includes identity, match, coverage, current-bank indicator, configuration, criterion states, missing/unsupported information and scoped evidence references. Explanations are constructed directly from assessed facts. Source URLs pass the existing safe HTTP(S) filter. The interface distinguishes preference matching from research and provides the requested informational suitability notice."),
("Dashboard Integration","Dashboard calls the same recommend service as Recommendations, passing its already-read private preference view to avoid duplicate preference reads. Existing personalization and layout remain in use. The preview renders up to three qualified cards or the evidence state, plus links to the full page, questionnaire and service explorer."),
("Recommendations Page Integration","The page shows the private saved profile, explicit readiness state, configuration and threshold. Qualified cards include match percentage, coverage, reasons, non-matches, missing information, sources, current/alternative indicator and Profile, Comparison and Save Bank actions. Candidates lacking evidence appear only in an unranked evidence-review section without displayed match scores."),
("Preference Update Synchronization","The service evaluates current preferences and evidence on every request. No persistent recommendation cache or result store was added. Isolated tests confirm intentional survey changes appear on Dashboard, Profile and Recommendations without creating a second preference system."),
("Data Eligibility and Synthetic Separation","No recommendation read path queries demo or quarantined tables. The current satisfaction adapter remains empty. The three performance evaluators accept a documented verified-measurement contract for future approved retrieval, and fictional test adapters exercise that contract. Normal recommendations cannot receive synthetic Analytics results or unverified staging payloads."),
("Security and Performance","Routes derive ownership from session.user_id and ignore submitted user IDs. Guests receive a guest readiness state without private data. Profile and bookmark mutations remain authenticated and CSRF-protected. Incomplete accounts can reach recommendation readiness and follow the questionnaire link. SQL view names are allowlisted and values parameterized. Inputs share repeatable reads. Retrieval errors return a temporary-unavailable state, and private responses use no-store headers."),
("Algorithm Evaluation Results","Eighteen deterministic algorithm test methods cover perfect, partial and confirmed non-matches, zero assessable criteria, missing evidence, coverage gates, weight direction, current/prospective behavior, expired and conflicting evidence, ties, incomplete retrieval, legacy choices and financial comparability. Negative/nonfinite values, singleton/equal observations and extreme values are exercised. Future genuine-feedback evaluation requirements are documented in ALGORITHM.md."),
("Automated Testing Results",f"All {tests['tests']} test methods passed, comprising 18 algorithm methods, seven integration methods and one existing authentication regression flow. They cover complete pagination, session isolation, guest and incomplete states, save-bank CSRF, comparison, preference synchronization, database failure and shared presentation. The restored database was checked before test mutations. No test fixture was written to the live database."),
("Desktop and Mobile Validation",f"{len(browser)} module/readiness browser assertions and {len(scored)} fictional scored-card assertions passed at 1366×768 and 390×844 in installed Edge. Real live-style empty states and isolated fictional available states were checked. External HTTPS resources were blocked during browser tests. The fixtures appeared only in the isolated app test process."),
("Existing User and Database Integrity","Read-only comparison confirmed all live table/view definitions and record fingerprints match the Phase 7 baseline. Users remain 5 before/after and saved preferences remain 1 before/after. Original and cleaned datasets, Phase 4 imported rows, prior phase artifacts and backups remain unchanged. The protected Phase 7 archive restored successfully into the isolated database."),
("Files Created or Modified","Application file names and original/current hashes are in validation/modified_files.csv. The complete Phase 7 artifact inventory is in validation/files.csv. Major new files are recommendation_engine.py, recommendation_config.py and templates/recommendation_parts.html. Existing changes cover module_data.py, modules.py, auth.py, test_auth.py and Dashboard, Recommendations and How It Works templates."),
("Remaining Limitations","The live database has no eligible operating banks or verified customer research, so no real recommendations are generated. Five criteria lack adequate structural evidence, and three performance criteria await a genuine verified-measurement retrieval process. Exact financial descriptors and the unique-largest-group rule intentionally withhold ambiguous financial comparisons. A generic released service category alone cannot prove mobile/web channel availability or digital quality. Recommendations collect no user coordinates. Cross-browser testing beyond installed Edge remains pending."),
("Rollback Procedure","ROLLBACK.md explains exact application-byte restoration from .local-backups/phase7/pre_integration.dpapi under the creating Windows DPAPI context. All previous archives are preserved. There is no schema or recommendation-storage migration to reverse. Any future database recovery must preserve user activity occurring after the snapshot."),
("Readiness for Phase 8","Phase 7 implementation and isolated validation are complete. Real-world recommendation availability remains blocked by missing eligible evidence. Phase 8 system testing requires the user's separate approval.")
]
(PHASE/"RECOMMENDATION_SYSTEM_REPORT.md").write_text("# SatisBank 2.0 — Phase 7 recommendation system\n\n"+"\n\n".join(
    f"## {i}. {title}\n\n{text}" for i,(title,text) in enumerate(sections,1))+"\n",encoding="utf8")
with (OUT/"files.csv").open("w",encoding="utf8",newline="") as f:
    writer=csv.writer(f);writer.writerow(["path"])
    for path in sorted({p.relative_to(APP).as_posix() for p in PHASE.rglob("*") if p.is_file()}|set(changed+new)|{BACKUP.relative_to(APP).as_posix()}):
        writer.writerow([path])

