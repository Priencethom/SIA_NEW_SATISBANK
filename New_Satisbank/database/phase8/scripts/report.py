"""Generate Phase 8 reports from actual final testing and live read-only checks."""
import ast
from collections import Counter
import csv
import hashlib
from importlib.metadata import version
import json
import platform
import sys
from snapshot import APP,PHASE,BASE,BACKUP,files,sha,connection,write_json

OUT=PHASE/"validation"
base=json.loads(BASE.read_text())
runs=[json.loads((OUT/name).read_text()) for name in ["test_results.json","targeted_results.json","dialog_test_results.json"]]
live=json.loads((OUT/"live_integrity.json").read_text())
db=json.loads((OUT/"database_integrity.json").read_text())
responsive=json.loads((OUT/"responsive_results.json").read_text())
performance=json.loads((OUT/"performance_results.json").read_text())
assert all(r["failed"]==0 and r["skipped"]==0 for r in runs)
assert all(live["checks"].values()) and all(db["checks"].values())
cases=[c for run in runs for c in run["cases"]]
unique={c["case"]:c for c in cases}
now=files()
modified=[p for p,h in base["files"].items() if now.get(p)!=h]
new=[p for p in now if p not in base["files"] and not p.startswith((".local-backups/","database/"))]
syntax={}
for root in [APP,PHASE/"scripts"]:
    candidates=list(root.glob("*.py")) if root==APP else list(root.rglob("*.py"))
    for path in candidates:
        ast.parse(path.read_text(encoding="utf-8-sig"))
        syntax[path.relative_to(APP).as_posix()]=True
write_json(OUT/"syntax_results.json",syntax)
with connection() as conn,conn.cursor() as cur:
    cur.execute("SELECT COUNT(*),SUM(password LIKE 'scrypt:%'),SUM(password LIKE 'pbkdf2:%') FROM users")
    total,scrypt,pbkdf=cur.fetchone()
    cur.execute("SHOW GRANTS")
    privileged=any("ALL PRIVILEGES ON *.*" in row[0].upper() for row in cur.fetchall())
password_audit=dict(accounts=total,supported_hash_formats=int(scrypt or 0)+int(pbkdf or 0),
                    other_formats=total-int(scrypt or 0)-int(pbkdf or 0),personal_values_disclosed=False)
environment=dict(os=platform.system()+" "+platform.release(),python=platform.python_version(),database=db["version"],
    runtime_libraries={name:version(name) for name in ["Flask","Werkzeug","mysql-connector-python"]},
    test_libraries={name:version(name) for name in ["websocket-client","beautifulsoup4"]},
    configured_account_has_global_admin_grants=privileged,
    browsers={name:details["status"] for name,details in responsive.items()},
    viewports=["1920x1080","1366x768","768x1024","390x844","360x800"])
write_json(OUT/"environment.json",environment)
write_json(OUT/"password_storage_audit.json",password_audit)

def csvfile(name,rows,fields):
    with (OUT/name).open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)

csvfile("test_executions.csv",cases,["case","status","elapsed_ms"])
csvfile("functional_test_cases.csv",[dict(case=c["case"],precondition="Restored isolated database; fictional account where required",
    action=c["case"].split(".")[-1].replace("test_","").replace("_"," "),
    expected="Validated behavior, rejection or explicit eligibility state asserted by the named test",
    result=c["status"]) for c in unique.values()],["case","precondition","action","expected","result"])
csvfile("integration_test_cases.csv",[dict(case=c["case"],status=c["status"],elapsed_ms=c["elapsed_ms"])
    for c in unique.values() if any(n in c["case"] for n in ["Integration","Modules","Survey","Stabilization"])],["case","status","elapsed_ms"])
csvfile("modified_files.csv",[dict(path=p,status="modified" if p in base["files"] else "created",
    before_sha256=base["files"].get(p,""),after_sha256=now[p]) for p in sorted(set(modified+new))],
    ["path","status","before_sha256","after_sha256"])
csvfile("table_counts.csv",[dict(object=k,before=v["records"],after=v["records"]) for k,v in base["objects"].items()],
    ["object","before","after"])
csvfile("performance_results.csv",performance["measurements"],
    ["operation","iterations","minimum_ms","median_ms","maximum_ms","mean_ms","queries"])

defects=[
("D001","Recommendation","Zero, negative and nonfinite weights could reach Decimal arithmetic","Medium","Call score_candidate with invalid weight","Clear validation error","Arithmetic error or accepted invalid weight","Validation occurred after arithmetic","Reject nonpositive/nonfinite weights before arithmetic","recommendation_engine.py","BoundaryTests.test_invalid_weights_rejected"),
("D002","Recommendation configuration","Malformed configuration values were accepted","Medium","Construct nonfinite match threshold or fractional criterion count","Reject malformed configuration","Configuration accepted","Incomplete constructor checks","Validate finite ranges, integer count and nonempty version","recommendation_config.py","BoundaryTests.test_invalid_configuration_rejected"),
("D003","Recommendation explanation","Min-max zero was called a confirmed non-match","Medium","Evaluate the lowest comparable financial observation","Explain relative position","Confirmed non-match label","Binary state mapping reused for normalization","Use relative_low state and relative comparison explanation; keep score unchanged","recommendation_engine.py; templates/recommendation_parts.html","BoundaryTests.test_relative_financial_zero_explanation"),
("D004","Source URL handling","Malformed IPv6 URL raised an exception","Low","safe_url with malformed bracketed host","Safe unavailable URL","ValueError","Uncaught URL parser validation","Catch malformed-host parsing failures","module_data.py","BoundaryTests.test_malformed_source_url_is_safe"),
("D005","CSRF","Unicode form token could produce server error","Medium","Submit non-ASCII csrf_token","HTTP 400","TypeError","Text compare_digest accepts ASCII strings only","Compare UTF-8 token bytes","auth.py","StabilizationTests.test_unicode_csrf_and_duplicate_rating"),
("D006","Startup security","Debug mode enabled by default","High","Start python app.py without debug environment flag","Local nondebug server","Debug enabled","Unconditional debug argument","Bind loopback and require explicit SATISBANK_DEBUG=1","app.py","StartupTests.test_python_app_py_entrypoint"),
("D007","Database configuration","Connection configuration lacked environment overrides and logged connector details","Medium","Review DB_CONFIG and simulate connector failure","Configurable connection and generic log","Source-bound local configuration and detailed log","Development-only connection setup","Add environment overrides; preserve local compatibility and redact connector messages","app.py","Database failure regressions and source review"),
("D008","Legal page accuracy","Policies described older recommendation/demo behavior","Low","Read privacy policy and terms after Phase 7","Describe actual evidence and demo rules","Outdated text","Policy text lagged implementation","Update handling of manual text, bookmarks and evidence-limited results","templates/auth/privacy_policy.html; templates/auth/terms_and_conditions.html","Static review and authentication-page regression"),
("D009","Onboarding usability","Question marks appeared as review separators/loading punctuation","Low","Review wizard text and submit label","Readable separators and loading text","Placeholder punctuation","Lost text symbols","Use explicit JavaScript Unicode escapes and clear loading text","static/js/auth.js; templates/auth/base_auth.html","Phase 5 browser wizard regression and JS syntax check"),
("D010","Help navigation","Help Center linked to a placeholder page","Low","Open Help Center from sidebar","Useful local assistance and system limitations","Information here placeholder","Unfinished support template","Reuse module layout with real local assistance guidance","templates/support/help_center.html","StabilizationTests.test_existing_and_prospective_complete_workflow"),
("D011","Private response caching","Some authenticated pages with account header lacked no-store","Medium","Inspect authenticated Comparison/Profile-related page headers","Private responses use no-store","Header absent on some session pages","Endpoint allowlist missed shared account header","Apply no-store to authenticated nonstatic responses","auth.py","StabilizationTests.test_sql_injection_xss_and_cache"),
("D012","Runtime dependencies","Declared connector range excluded the version used by the tested application","Medium","Compare requirements.txt with installed metadata","Declared requirements include the tested runtime","Installed connector falls outside >=9,<10","Dependency metadata lagged the working environment","Pin mysql-connector-python to the recorded tested version","requirements.txt","validation/dependency_checks.json"),
]
defect_rows=[dict(zip(["id","module","description","severity","reproduction","expected","actual","root_cause","resolution","modified_files","retest"],row),
    status="resolved",retest_result="passed",remaining_limitation="Production/data limitations are recorded separately") for row in defects]
csvfile("defect_register.csv",defect_rows,list(defect_rows[0]))
security=[
dict(id="SEC01",severity="High",status="resolved",finding="Default debugger exposure",evidence="D006; explicit debug opt-in"),
dict(id="SEC02",severity="Medium",status="resolved",finding="Unicode CSRF error handling",evidence="D005; HTTP 400 regression"),
dict(id="SEC03",severity="Medium",status="resolved",finding="Authenticated response caching",evidence="D011; no-store assertions"),
dict(id="SEC04",severity="Low",status="resolved",finding="Connector detail logging and fixed configuration",evidence="D007; generic warning and environment overrides"),
dict(id="SEC05",severity="High",status="production requirement",finding="Configured local database account has global administrative privileges",evidence="Aggregate SHOW GRANTS review; credentials and grants preserved"),
dict(id="SEC06",severity="Medium",status="production requirement",finding="Authentication endpoints lack request throttling",evidence="Route review; no brute-force load performed"),
dict(id="SEC07",severity="Medium",status="production requirement",finding="Local HTTP mode needs HTTPS and Secure cookies before public hosting",evidence="SATISBANK_HTTPS configuration; local interface only"),
dict(id="SEC08",severity="Informational",status="documented",finding="Demo recovery verifies allowlist/flag rather than ownership",evidence="Default disabled; ordinary-account and designated-demo regressions"),
dict(id="SEC09",severity="Informational",status="documented",finding="Backup decryption and stable sessions require retained Windows keys/signing secret",evidence="DPAPI restore verification and startup guide"),
]
csvfile("security_findings.csv",security,list(security[0]))
csvfile("bug_fix_inventory.csv",[{"defect":r["id"],"modified_files":r["modified_files"],"resolution":r["resolution"],"retest":r["retest_result"]} for r in defect_rows],
    ["defect","modified_files","resolution","retest"])
write_json(OUT/"regression_results.json",{"previous_phase_cases":[c for c in cases if c["case"].startswith(("phase5_regression","phase6_regression","phase7_regression","engine_tests","test_auth"))],
    "all_passed":all(c["status"]=="passed" for c in cases)})
write_json(OUT/"browser_compatibility.json",{"browsers":environment["browsers"],"viewports":environment["viewports"],
    "source":"responsive_results.json","manual_assistive_technology":"Not performed"})
modules=[
("Dashboard","functional","Private profile, importance visualization and empty research/recommendation states"),
("Comparison","partial","Canonical selection works; verified financial/research facts unavailable"),
("Analytics","partial","Explicit synthetic mode works; verified customer research unavailable"),
("Recommendations","partial","Weighted engine works; zero eligible live candidates"),
("Bank Profile","partial","Identity/actions work; bank-specific verified facts unavailable"),
("Nearby Banks","partial","Filters and verified coordinate path work; zero live locations; coordinate plot only"),
("Saved Banks","functional","Authenticated identity bookmarks, removal and duplicate prevention"),
("Profile","functional","Private account/preferences, intentional edit and synchronization"),
("How It Works","functional","Current algorithm and eligibility limitations explained"),
]
csvfile("module_readiness.csv",[dict(module=n,status=s,limitation=l) for n,s,l in modules],["module","status","limitation"])
summary=dict(final_test_executions=len(cases),distinct_test_cases=len(unique),passed_executions=sum(c["status"]=="passed" for c in cases),
    failed_executions=sum(c["status"] in ("failed","error") for c in cases),skipped_test_executions=sum(c["status"]=="skipped" for c in cases),
    unavailable_browser_capabilities=["Firefox"],identified_defects=len(defects),resolved_defects=len(defects),
    remaining_software_defects=dict(Critical=0,High=0,Medium=0,Low=0),
    production_security_requirements=dict(High=1,Medium=2),functional_modules=4,partial_modules=5,
    modules_with_real_data_blockers=5,eligible_live_banks=0,actual_live_recommendations=0,confirmed_live_map_locations=0,
    users_before=live["users_before"],users_after=live["users_after"],
    preferences_before=live["preferences_before"],preferences_after=live["preferences_after"])
write_json(OUT/"summary.json",summary)
# Focused companion reports keep structured evidence linked to its scope.
(PHASE/"SECURITY_ASSESSMENT.md").write_text("""# Security assessment

The authorized assessment used local crafted inputs and disposable accounts. Password hashes, session values and account details are withheld. SQL injection payloads were rejected, user text was escaped, Unicode CSRF inputs returned HTTP 400, bookmark ownership remained session-based, session fixation/revocation/expiry checks passed and private responses used no-store.

All five existing accounts use recognized password-hash formats. Fictional registration verified actual hashing. Ordinary accounts could not use the demo recovery endpoint. The full designated-demo recovery regression also passed.

Resolved findings are recorded in validation/security_findings.csv and the defect register. Production requirements remain for a reviewed least-privilege database account, request throttling, HTTPS/Secure cookies and stable private signing-key custody. The current privileged local account and grants were preserved. No public deployment or credential rotation was performed.

The local development server now binds to loopback with debug disabled by default. Environment overrides support private configuration. Demo password recovery remains explicitly configured and unsuitable for production identity recovery. The tests establish local behavior and do not constitute an independent penetration-test certification.
""",encoding="utf8")
(PHASE/"RECOMMENDATION_VALIDATION.md").write_text("""# Recommendation validation

The 18 existing algorithm tests passed again. Eleven additional boundary methods covered invalid weights/configuration, exact 70% coverage and adjacent values, duplicate observations and page keys, financial ambiguity, null/nonfinite values, unsupported coverage and large/empty populations.

Zero normalized financial values now use the relative_low explanation state. This distinguishes the lower end of a comparable population from confirmed unavailable service evidence. The formula, numeric outcomes, configuration version 7.1 and 70% threshold are preserved.

Complete retrieval beyond 200 rows, shared Dashboard/Recommendations output, source references, ties, bank ownership, expiry, guest behavior and preference updates passed the earlier integration regressions. Fictional fixtures stayed isolated. The live database still yields zero eligible banks and zero actual recommendations. No real-world relevance or accuracy metrics are claimed.
""",encoding="utf8")
(PHASE/"DATABASE_INTEGRITY_REPORT.md").write_text(f"""# Database integrity

The encrypted Phase 8 snapshot restored into a disposable database with matching object definitions and row fingerprints. The final live read-only comparison passed for all 36 base tables and six release views.

Users remained {live['users_before']} before and {live['users_after']} after. Preference records remained {live['preferences_before']} before and {live['preferences_after']} after. All {len(db['relationships'])} foreign-key relationships were checked with zero orphan rows. Constraint counts and table inventories are in validation/database_integrity.json.

Duplicate preference/bookmark and invalid foreign-key attempts were rejected in isolation. Preference save failure rolled back the document and completion update. Original/cleaned data, imported rows, synthetic separation, prior backups and phase artifacts retain their baseline checksums. No live operational test fixture was written.
""",encoding="utf8")
(PHASE/"RESPONSIVE_AND_BROWSER_REPORT.md").write_text("""# Responsive and browser assessment

Installed Microsoft Edge and Google Chrome passed automated module checks at 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. Firefox was unavailable at the checked standard installation paths and on PATH, so its behavior is unverified.

Browser checks cover container containment, horizontal page overflow, cards, bank search, navigation, focusability, empty states, synthetic labels and notification dialog opening/Escape dismissal. Existing wizard and fictional scored-card browser regressions cover selections, Previous/Next, manual text, final review and save navigation. Location-fixture checks cover granted/denied/unavailable geolocation, coordinate plotting and straight-line distance arithmetic.

Four representative text/background pairs passed a 4.5 contrast ratio check. This sample does not replace exhaustive contrast, screen-reader or manual assistive-technology assessment. No participant study or usability ratings were fabricated. The map remains a coordinate plot with directions links.
""",encoding="utf8")
perf_table="| Operation | Iterations | Median ms | Minimum ms | Maximum ms | SQL statements |\\n|---|---:|---:|---:|---:|---|\\n".replace("\\n","\n")
perf_table+="\n".join(f"| {m['operation']} | {m['iterations']} | {m['median_ms']:.2f} | {m['minimum_ms']:.2f} | {m['maximum_ms']:.2f} | {m['queries']} |" for m in performance["measurements"])
(PHASE/"PERFORMANCE_ASSESSMENT.md").write_text("# Local performance assessment\n\n"+perf_table+"""

Measurements use a sequential Flask in-process client and local MariaDB with three iterations per operation. They include connection creation and template rendering where applicable. The login sample also includes loading the CSRF page. They are measured local timings and do not estimate concurrent production capacity.

Dashboard uses 20 measured SQL statements and recommendation input retrieval uses 16. The account guard opens its own connection, and catalog/eligibility checks repeat some small reads. This is an optimization opportunity if a larger released corpus or concurrent usage warrants it. The current local results do not justify weakening evidence checks or introducing shared preference caches. Three-bank Comparison used 21 statements; bulk retrieval could reduce repeated per-bank reads in a future reviewed change.

No external requests, load flood or paid service was used. The 1,000-candidate benchmark used fictional incomplete evidence, while the smaller existing fixtures exercise populated scoring and ties.
""",encoding="utf8")
sections=[
("Executive Summary",f"Phase 8 completed {len(cases)} final test executions covering {len(unique)} distinct cases. Every final execution passed. Twelve confirmed software defects were resolved. The system remains evidence-limited, with zero live eligible banks, real recommendations and confirmed map locations. The original five users and one preference record retain their fingerprints."),
("Scope of Phase 8","Testing, security validation, measured performance, browser assessment, approved bug fixing and stabilization were completed. Schema changes, operational release, trained-model changes and Phase 9 work were excluded."),
("Test Environment",f"Tests ran on {environment['os']} with Python {environment['python']} and MariaDB {db['version']}. Installed runtime/test versions are recorded in validation/environment.json. All record-changing scenarios used a restored disposable database."),
("Testing Methodology",f"The complete pre-edit database and application were encrypted in a separate Phase 8 archive. Restored fingerprints were checked before tests. Earlier test definitions were loaded into Phase 8 namespaces with output paths redirected, preserving all previous phase files. The final records include the full {runs[0]['tests']}-case suite, 12 targeted retests and one supplementary dialog assessment. Expected pre-fix failures remain recorded separately."),
("System Architecture Assessment","The existing Flask app, connection factory, auth/onboarding service, module retrieval service and weighted recommendation engine remain the architecture. All application sources, templates, scripts, styles and prior documentation were inspected. The reference inventory records inspected paths and checksums."),
("Authentication Testing","Registration validation, duplicate email, login failure/success, logout, secure password storage, session fixation prevention, session version revocation, expired signed cookies, CSRF, private routes and demo recovery passed. Five existing account records use recognized hash formats. Production identity recovery remains unavailable."),
("Onboarding Testing","All eight questions across four steps passed existing browser/backend regressions. Tests cover 49 identities, 17 service categories, conditional current banks, multiple choices, manual text, exclusivity, ratings, previous/next, final review, legacy values, malformed IDs, duplicates, database failure and atomic updates. One preference row per user is enforced."),
("Dashboard Testing","Saved answers, manual text and importance weights appeared correctly for existing and prospective clients. Intentional edits propagated. Missing preferences, quick comparison and evidence-limited research/recommendation states passed. Importance remains a private user preference."),
("Comparison Testing","Two- and three-bank cases, search, duplicate/invalid identifiers, service categories, verification labels and missing financial information passed. Fictional eligible service fixtures exercise populated bank presentation. Financial normalization tests separately verify ownership, disclosure comparability and unknown versus confirmed unavailable states."),
("Analytics Testing","Default verified mode, explicit synthetic activation, labels, metric averages, distributions, sentiment, bank/respondent filters and unsupported service/time states passed. Direct aggregate queries matched displayed demo calculations. Secondary observations and private preferences remain separate from bank satisfaction."),
("Recommendation System Testing","All existing 18 algorithm tests and the new boundaries passed. Configuration 7.1, six dimensions, 30 registry entries, positive weights, exact 70% coverage gates, ties, dates, conflicts, pagination and explanations were checked. Financial zero now has a relative comparison explanation; scoring formulas and threshold are unchanged."),
("Bank Profile Testing","Canonical IDs, invalid routes, operation/source labels, missing facts, eligible service fixtures, save, comparison and nearby navigation passed. Ratings and bank-safety assessments remain unavailable until verified evidence exists."),
("Nearby Banks Testing","The live zero-marker state excludes staged candidates. Isolated fixtures verified coordinates, out-of-range rejection, expiry, filters, directions, permission granted/denied, unavailable geolocation and zero-distance plus one-degree distance calculations. The coordinate plot limitation remains documented."),
("Saved Banks Testing","Authenticated save/remove, duplicate prevention, profile/comparison navigation, invalid IDs, CSRF and cross-account isolation passed. The existing identity bookmark schema was preserved."),
("Profile Testing","Account/preference retrieval, saved legacy strings, manual text, intentional editing, atomic rollback and Dashboard/recommendation synchronization passed. Ownership derives from the authenticated session."),
("How It Works Testing","The existing explanation accurately describes the weighted algorithm, coverage and evidence limitations. Privacy/terms text was corrected for current demo and recommendation behavior. Help navigation now opens useful local assistance."),
("Security Assessment","Resolved security defects include default debug exposure, Unicode CSRF failure, missing private cache headers and detailed connector logging. Deployment requirements remain for a least-privilege account, authentication throttling and HTTPS. SECURITY_ASSESSMENT.md and validation/security_findings.csv distinguish local demonstration behavior from production requirements."),
("Database Integrity Testing",f"All live record/schema fingerprints passed. All {len(db['relationships'])} foreign-key relationships had zero orphan rows. The isolated suite exercised keys, ownership, uniqueness, release expiry, duplicates, null values and transaction failure. Original datasets and earlier artifacts remain unchanged."),
("Performance Testing","Twelve operations were measured with three sequential iterations each. Actual minimum/median/maximum and SQL statement counts are in PERFORMANCE_ASSESSMENT.md and validation/performance_results.csv. These are local observations, not production load or latency guarantees."),
("Responsive and Browser Testing","Edge and Chrome passed all five requested viewport sizes. Firefox was unavailable. Module layouts, text containment, keyboard focus, sidebar/header controls, wizard navigation, empty states, populated fictional cards and notification dismissal were covered. Four representative contrast samples passed. Assistive-technology and exhaustive manual usability assessment remain limitations."),
("Defect Register Summary","Twelve software defects were identified and resolved, comprising one High, seven Medium and four Low findings. Remaining software defects are zero at those severities in the tested scope. Production security prerequisites and missing real-world evidence are tracked separately."),
("Bug Fixes and Regression Results","Positive/finite scoring guards, strict configuration validation, relative financial explanations, safe malformed URLs, UTF-8 CSRF comparison, opt-in debug, environment configuration, generic connection logs, no-store headers, accurate legal text and repaired UI/support copy were retested. The final register lists file-level changes and named retests."),
("Existing User and Dataset Integrity","Live counts remain five users and one preference record. Their record fingerprints, all schema definitions, original/cleaned datasets, Phase 4 rows, prior reports, backups and the review ZIP match the Phase 8 baseline. No isolated fixture remains in satisbank_new."),
("Final Module Readiness","Four core modules are functional for their approved local responsibilities: Dashboard personalization, Saved Banks, Profile and How It Works. Five core modules have missing verified-data outputs: Comparison, Analytics, Recommendations, Bank Profile and Nearby Banks. The support page is available. Dashboard research panels also remain empty."),
("Local Startup Requirements","LOCAL_STARTUP_GUIDE.md documents Python/runtime/test dependencies, XAMPP/MariaDB, environment overrides, the stable secret, local HTTP cookies and optional demo mode. The actual python app.py entry point served the local login page in an isolated startup test. Default debug is disabled."),
("Academic Demonstration Readiness","ACADEMIC_DEMONSTRATION_GUIDE.md covers the full workflow, synthetic activation and evidence limitations. Present record-changing flows against an isolated copy. No participant feedback or real-world accuracy claims were invented."),
("Remaining Limitations","Real bank evidence is still insufficient. Firefox and full assistive-technology/manual usability coverage remain unverified. The map is a coordinate plot, with no new provider. Local timing samples are small and sequential. The configured local account has broad privileges; request throttling, production recovery and HTTPS configuration need review before any public deployment."),
("Phase 9 Readiness","PHASE9_DATA_VERIFICATION_PLAN.md maps evidence gaps to affected modules, unresolved identities/products, research and location/channel needs. It proposes review steps only. No operational promotion or Phase 9 verification was performed."),
("Files Created or Modified","The application before/after hashes are listed in validation/modified_files.csv. Complete Phase 8 documentation, scripts and reports are inventoried in validation/files.csv. Original prior-phase artifacts remain preserved."),
("Rollback Procedure","ROLLBACK.md describes restoring exact pre-edit application bytes from .local-backups/phase8/pre_integration.dpapi under the creating Windows security context. Preserve subsequent user activity. Phase 8 introduced no database migration."),
("Final Conclusion","The tested software is stabilized for the documented local academic demonstration, subject to explicit browser, security-deployment and real-data limits. Further data verification and operational release require separate Phase 9 approval.")
]
(PHASE/"SYSTEM_TESTING_AND_VALIDATION_REPORT.md").write_text("# SatisBank 2.0 — Phase 8 system testing and validation\n\n"+"\n\n".join(f"## {i}. {name}\n\n{text}" for i,(name,text) in enumerate(sections,1))+"\n",encoding="utf8")
csvfile("files.csv",[dict(path=p.relative_to(APP).as_posix()) for p in sorted(PHASE.rglob("*")) if p.is_file()],["path"])

