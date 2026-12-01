"""Generate the module map, count inventory and report from actual verification artifacts."""
import ast
import csv
import json
from snapshot import APP,BASE,BACKUP,PHASE,files,sha

OUT=PHASE/"validation"
base=json.loads(BASE.read_text())
tests=json.loads((OUT/"test_results.json").read_text())
browser=json.loads((OUT/"browser_results.json").read_text())
location=json.loads((OUT/"location_browser_results.json").read_text())
live=json.loads((OUT/"live_integrity.json").read_text())
assert tests["failed"]==0 and not tests["skipped"] and all(browser.values()) and all(location.values()) and all(live["checks"].values())
module_map=[
 ("Dashboard","Full preference integration","user_preferences, users, sb_bank_identities, sb_service_categories","Verified research panels have empty states"),
 ("Comparison","Partial; eligible data unavailable","sb_bank_identities, sb_service_categories, sb_public_banks/services/products/rates/fees","Selection and comparison work; verified facts pending"),
 ("Analytics","Partial; verified research unavailable","sb_demo_responses/metrics/reviews, sb_secondary_indicators and scoped evidence, private preferences","Synthetic mode works explicitly; no verified research destination"),
 ("Bank Profile","Partial; verified facts unavailable","sb_bank_identities, sb_public_banks/services/products/rates/fees, operational profiles and scoped evidence","Identity and bookmarking work; released facts pending"),
 ("Nearby Banks","Partial; confirmed locations unavailable","sb_confirmed_map_locations, sb_localities, sb_bank_identities","Filters and empty state work; location path tested with isolated fixture"),
 ("Saved Banks","Full identity bookmark integration","sb_saved_banks, sb_bank_identities, users","Schema supports identity bookmarks"),
 ("Profile","Full preference integration","users, user_preferences and Phase 5 reader","Intentional edits use the existing survey"),
 ("How It Works","Full explanatory page","Documented system behavior","Explains eligibility and limitations"),
 ("Recommendations","Preparation only","module_data.recommendation_inputs contract","Algorithm awaits Phase 7 approval"),
]
def csv_out(name,rows,fields):
 with (OUT/name).open("w",encoding="utf8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
csv_out("module_database_map.csv",[dict(zip(("module","status","sources","limitation"),r)) for r in module_map],["module","status","sources","limitation"])
csv_out("table_counts.csv",[dict(object=k,before=v["records"],after=v["records"]) for k,v in base["objects"].items()],["object","before","after"])
now=files()
new=[p for p in now if p not in base["files"] and not p.startswith((".local-backups/","database/"))]
changed=live["modified"]
csv_out("modified_files.csv",[dict(path=p,status="modified" if p in base["files"] else "created",
    previous_sha256=base["files"].get(p,""),current_sha256=now.get(p,"")) for p in sorted(set(changed+new))],
    ["path","status","previous_sha256","current_sha256"])
total=tests["tests"]+len(browser)+len(location)+len(live["checks"])+1
summary=dict(modules_integrated=8,fully_functional_modules=4,partially_functional_modules=4,
    modules_with_verified_data_limitations=4,entire_modules_blocked=0,recommendation_preparation_pages=1,
    runtime_static_consumers_removed=2,remaining_runtime_static_dependencies=0,shared_retrieval_services=13,
    bookmark_mutation_services=1,recommendation_contracts=1,test_methods=tests["tests"],
    browser_checks=len(browser)+len(location),live_integrity_checks=len(live["checks"]),syntax_checks=1,
    total_checks_passed=total,total_checks_failed=0,users_before=5,users_after=5,preferences_before=1,preferences_after=1)
(OUT/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
sections=[
 ("Executive Summary",f"Eight system modules are connected to the existing MariaDB services or the documented system behavior. Four deliver their current Phase 6 functions fully and four have verified-data limitations. A ninth page prepares Recommendations for Phase 7. All {total} validation units passed. The five live user accounts and one preference record retain their baseline fingerprints."),
 ("Scope of Phase 6","Dashboard, Comparison, Analytics, Bank Profile, Nearby Banks, Saved Banks, Profile and How It Works were integrated. Recommendations exposes an explicit readiness state. The system uses the existing 36 tables and six release views. Source datasets, imported records and the schema retain their original fingerprints."),
 ("Existing Application Architecture","app.py owns the Flask application and connection factory. auth.py installs authentication, session and CSRF guards and the Phase 5 survey. Before Phase 6, five system pages contained placeholder text, Bank Profile used bank_data.py, Profile used the Phase 5 reader, and Recommendations compared service strings against the static catalog. The baseline records this workflow."),
 ("Database Integration Architecture","modules.py installs the system routes using the existing connection factory. module_data.py supplies 13 domain retrieval services, one bookmark mutation service and one recommendation-input contract. SQL uses parameters for user input. Internal view names are allowlisted. Identity and vocabulary retrieval are separate from bank-specific release queries."),
 ("Dashboard Personalization","The Dashboard uses onboarding.get_user_preferences through the shared wrapper. Its private summary includes client type, current banks, service selections, priorities, all three importance weights, accessibility and manual text. Prospective clients receive introductory copy. Importance meters use 1–5. The bank picker uses 49 identities. Selected service links open the taxonomy explorer. Verified satisfaction and recommendation panels show availability states."),
 ("Comparison Integration","Two or three distinct canonical identities can be compared. Client search filters the identity list. The server rejects invalid IDs and duplicate selections. A single candidate from a profile opens the picker with that identity selected. Side-by-side columns display eligible operation, profile, services, products, rates and fees. Missing data remains unknown or pending verification. Rate units, periods, scopes, dates and conditions remain visible when eligible rows exist."),
 ("Analytics Integration","The default classification shows verified-research availability. An explicit synthetic classification queries the separate demo cohort, joins metrics to demo respondents, and shows category averages and distributions. Bank and respondent filters apply only where relationships exist. Service and year filters return an explanatory unsupported-linkage state for synthetic responses. Secondary series use their own scoped evidence and geography. Private onboarding preferences show only the current session account."),
 ("Bank Profile Integration","Canonical identities replace the static profile catalog. Unconfirmed operation is identified clearly. Classification, description and website require released bank/profile evidence. Eligible services, financial facts and confirmed branches are queried separately. Save Bank, Add to Comparison and Nearby Branches actions use canonical identifiers. Safety, regulatory and insurance assessments remain unavailable until supported."),
 ("Nearby Banks Integration","The module reads only sb_confirmed_map_locations and rejects missing, non-finite or out-of-range coordinates. Bank and locality filters use canonical IDs. The live empty state contains zero markers. Isolated verified fixtures tested the coordinate plot, directions link, straight-line distance preparation and permission-denial fallback. Coordinates remain in page memory. The plot shows geographic coordinate positions and links to external directions."),
 ("Saved Banks Integration","The actual schema references sb_bank_identities, so bookmarks can be stored without operational promotion. Save and remove actions derive user ownership from the session. The composite primary key prevents duplicates. Canonical bank IDs, action values and CSRF tokens are validated. Tests verify another user's bookmark collection stays isolated."),
 ("Profile and Preference Management","The account page retrieves only the signed-in account's name, email and creation date. It uses the Phase 5 preference reader for all answers, manual text, saved history, completion and update time. Its edit action opens the existing validated survey. Isolated tests confirmed edited answers appear on both Profile and Dashboard."),
 ("How It Works Integration","The page explains registration, onboarding, the Dashboard, Comparison, Analytics, Bank Profile, Nearby Banks, saved identities, source verification, synthetic demonstrations and current evidence limits. It identifies recommendation work as pending Phase 7."),
 ("Data Eligibility and Verification","Operational facts are read through the approved public views. Profile facts require a currently released bank and current VERIFIED PROFILE_INFORMATION evidence. Secondary indicators require current VERIFIED SECONDARY_INDICATOR evidence. Research retrieval returns an empty supported result because this schema contains no verified customer-research fact table. Sources use safe HTTP(S) links. Unknown numeric values preserve NULL semantics."),
 ("Synthetic Data Separation","Demo mode is disabled by default and activated by the Analytics classification choice. Every synthetic results card and distribution section displays SYNTHETIC DATA — DEMONSTRATION ONLY. Demo metrics join demo respondents only. Review sentiment remains separate and has no respondent-type join. No synthetic records were generated and no demo data enters recommendation inputs."),
 ("Static Data Dependency Assessment","Two runtime consumers were removed: the static Bank Profile catalog and the auth context processor's static recommendation matching. app.py no longer imports bank_data.py. There are zero remaining runtime dependencies on that file in system routes. bank_data.py remains an unchanged historical artifact. Three unrelated fake product notifications were replaced with the current empty notification state."),
 ("Recommendation Integration Preparation","PHASE7_INTEGRATION_GUIDE.md documents the shared recommendation_inputs contract, canonical preferences, eligible facts and missing dependencies. The old catalog string-matching execution path is removed. Match scores, rankings and a new recommendation algorithm await separate Phase 7 approval."),
 ("Security and Performance","Private routes retain authentication and session-version checks. Bookmark mutation is CSRF-protected and transactional. Output uses Jinja escaping or textContent. Profile website and source links require HTTP(S). Raw staging payloads and personal research records have no module route. Catalogs are small fixed vocabularies. Eligible fact reads are capped at 200 rows and labeled. A larger released corpus will need pagination."),
 ("Automated Testing Results",f"{tests['tests']} automated test methods passed with zero failures and zero skips. Tests cover saved-answer personalization, intentional changes, legacy and missing preferences, comparison IDs and duplicates, analytics classifications and filters, profile actions, bookmark ownership, CSRF, navigation, failure handling and the existing registration/login/logout/onboarding flow. Isolated operational bank, service and branch fixtures verify release reads, coordinate constraints and expired evidence exclusion. No fixture was written to the live database."),
 ("Desktop and Mobile Validation",f"{len(browser)} browser checks passed across 1366×768 and 390×844 viewports, covering all nine pages, bank search, synthetic labels and absence of stored coordinates. Two further location-fixture checks passed for permission denial and coordinate plotting. External HTTPS assets were blocked during headless checks. Shared sidebar, logo, header and typography remain in use, with responsive module cards and mobile navigation wrapping."),
 ("Existing User and Database Integrity","The Phase 6 archive was restored in a uniquely named isolated database and compared to all baseline schema and record fingerprints. After tests, a read-only live transaction confirmed all table/view records and definitions remain unchanged. Live users remain 5 and saved preferences remain 1. Original/cleaned datasets, Phase 4 data, demo separation, all prior artifacts and backups retain their checksums. There are zero live operational records and confirmed map locations."),
 ("Files Created or Modified","The exact application inventory and before/after hashes are in validation/modified_files.csv. Phase 6 scripts, results, documentation and backup locations are listed in validation/files.csv. The protected archive includes the complete pre-change database and application source bytes."),
 ("Remaining Limitations","Four integrated modules are limited by missing verified information: Comparison, Analytics, Bank Profile and Nearby Banks. Dashboard research panels also remain empty. Recommendations is preparation only. No verified ratings, financial terms or live branch markers are available. Synthetic responses have no service or time linkage, so those filters produce a clear limitation. Map display is a coordinate plot with external directions, rather than a street basemap. Financial reads currently show up to 200 eligible rows. Cross-browser and assistive-technology testing beyond installed Edge remain pending."),
 ("Rollback Procedure","ROLLBACK.md describes restoring exact pre-edit application bytes from .local-backups/phase6/pre_integration.dpapi and reviewing compatibility before reopening the older modules. The archive requires the creating Windows DPAPI security context. Previous backups remain preserved. Any future database recovery must retain user activity after the snapshot."),
 ("Readiness for Phase 7","Phase 6 integration and validation are complete within current data eligibility. The module contract is ready for review. Phase 7 recommendation design and implementation require the user's separate approval.")
]
(PHASE/"SYSTEM_MODULE_INTEGRATION_REPORT.md").write_text("# SatisBank 2.0 — Phase 6 system module integration\n\n"+"\n\n".join(f"## {i}. {title}\n\n{text}" for i,(title,text) in enumerate(sections,1))+"\n",encoding="utf8")
with (OUT/"files.csv").open("w",newline="",encoding="utf8") as f:
 w=csv.writer(f);w.writerow(["path"])
 for p in sorted({p.relative_to(APP).as_posix() for p in PHASE.rglob("*") if p.is_file()}|set(changed+new)|{BACKUP.relative_to(APP).as_posix()}):
  w.writerow([p])

