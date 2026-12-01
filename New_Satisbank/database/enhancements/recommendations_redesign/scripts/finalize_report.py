"""Generate review documentation from actual results and verify source/screenshot artifacts."""
import csv,json,shutil
from snapshot_recommendations import snapshot,OUT,APP
SUITES=["after_browser","populated_browser","live_empty_browser","functional_results","regression_cases",
    "catalog_validation","source_audit","encoding_regressions","local_smoke","integrity_after"]
results={}
for name in SUITES:
    result=json.loads((OUT/f"validation/{name}.json").read_text())
    assert result["failed"]==0,name
    results[name]={k:result[k] for k in ("passed","failed")}
def write(name,text):(OUT/name).write_text(text.strip()+"\n",encoding="utf-8")
def luminance(color):
    values=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    return sum((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)*weight for v,weight in zip(values,(.2126,.7152,.0722)))
contrast=[]
for name,fg,bg in [("button","#ffffff","#0052cc"),("blue heading","#0052cc","#ffffff"),("body","#102442","#ffffff"),
    ("muted text","#556984","#f4f6fa"),("coverage teal","#0f766e","#ffffff")]:
    low,high=sorted([luminance(fg),luminance(bg)]);ratio=(high+.05)/(low+.05)
    contrast.append(dict(pair=name,foreground=fg,background=bg,ratio=round(ratio,3),minimum=4.5,passed=ratio>=4.5))
assert all(row["passed"] for row in contrast)
write("validation/color_contrast.json",json.dumps(contrast,indent=2))
results["color_contrast"]=dict(passed=len(contrast),failed=0)
summary=dict(passed=sum(v["passed"] for v in results.values()),failed=0,suites=results,
    scope="Post-enhancement assertions only; the 45 original before-browser checks are recorded separately.")
write("validation/test_summary.json",json.dumps(summary,indent=2))
catalog=json.loads((OUT/"validation/catalog_validation.json").read_text())
audit=json.loads((OUT/"validation/source_audit.json").read_text())
integrity=json.loads((OUT/"validation/integrity_after.json").read_text())
local=json.loads((OUT/"validation/local_smoke.json").read_text())
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8",newline="") as stream:inventory=list(csv.DictReader(stream))
assert len(inventory)==7
write("BANK_DIRECTORY_COVERAGE_REPORT.md",f"""
# Approved bank directory

The default dropdown accounts for **{catalog['directory_entries']} original banks**, all {catalog['selectable']} resolved, plus All Banks. All {audit['counts']['sb_bank_identities']} canonical identities remain intact. Search uses canonical display names and approved aliases; the bank list is dynamically retrieved and alphabetically ordered.

Reused reconciliation: {catalog['reused_reconciliation_path']}. SHA-256 {catalog['reused_reconciliation_sha256']}. No new identity/logo mapping or separate hardcoded bank list exists. A valid extra canonical ID linked outside the original inventory is labelled separately; none is deleted.

All original entries and aliases are in bank_directory_coverage.csv. A directory listing does not prove operation, local presence or recommendation eligibility. The current live released-bank count is {audit['live_eligible_banks']}, so selecting a catalog bank cannot force a recommendation. See validation/catalog_validation.json and validation/source_audit.json.
""")
rows="\n".join(f"| {row['service_id']} | {row['service_code']} | {row['service_name']} |" for row in catalog["categories"])
write("CANONICAL_SERVICE_CATEGORY_VALIDATION.md",f"""
# Canonical service validation

**{catalog['canonical_categories']} existing categories / {catalog['service_aliases']} aliases** are preserved. MariaDB ID/code/name and alias/target pairs exactly match the approved cleaned CSVs; the original workbook remains structurally readable. The actual runtime reads MariaDB, never CSV/Excel per request.

| Existing ID | Existing code | Existing name |
|---|---|---|
{rows}

All Categories is the default. Existing visual deposit/loan/card/digital/other groups are reused, with no database grouping categories created. Filtering requires explicit eligible service availability or released products and excludes conflicting/unverified facts. Scoring and saved onboarding choices are unaffected.
""")
functional=json.loads((OUT/"validation/functional_results.json").read_text())["checks"]
for filename,title,terms in [
    ("SEARCH_FILTER_VALIDATION_REPORT.md","Search/filter validation",("filter","search","alias","canonical","temporary","rating","pagination")),
    ("SORTING_VALIDATION_REPORT.md","Sorting validation",("sort","rank","normalization","coverage","scores"))]:
    selected=[(name,value) for name,value in functional.items() if any(term in name.casefold() for term in terms)]
    cases="\n".join(f"- {'PASS' if value else 'FAIL'}: {name}" for name,value in selected)
    write(filename,f"# {title}\n\nThe recorded cases below passed. Full control semantics, limitations and fallback behavior are in SEARCH_FILTER_AND_SORTING_VALIDATION.md; case-level results are in validation/functional_results.json and validation/populated_browser.json.\n\n{cases}")
testrows="\n".join(f"| {name} | {value['passed']} | {value['failed']} |" for name,value in results.items())
write("FUNCTIONAL_TEST_REPORT.md",f"""
# Actual functional and regression results

**{summary['passed']} assertions passed; zero failed.** All modifying tests ran in disposable restored databases. Research fixtures existed only in memory.

| Suite | Passed | Failed |
|---|---:|---:|
{testrows}

The 53 original regression cases include 34 registration/profile cases, 1 full authentication flow and 18 independent Phase 7 engine scenarios. Their original definitions were loaded unchanged with output redirected only to this enhancement directory. New cases cover normalized private summaries, saved updates, safe returns, canonical/enum validation, engine equality, complete-result filtering, financial comparability, satisfaction separation, owner/CSRF protections, bookmarks, comparison and error states.

Expected scoring fixture: match 100% with assessed weight 13 of 15 yields coverage 86.6666666667%. Original scores/coverage/rank/tie fields persist under display filters. Financial PHP monthly terms preserve full-peer normalization, while incompatible currencies withhold comparison. After an actual isolated preference update, Dashboard and Comparison tuples match the direct shared engine over every result.

The browser suite caught and verified the fix for a hidden action control shadowing form.action; the corrected URL access preserves the backend storage semantics. Native and AJAX bookmark toggles now pass. Test server failure warnings are deliberately simulated and generic, not actual live outages or confidential logs.

Five viewport sizes, all current states, populated fixture states, real guest source availability, links/logos, tooltips, input focus, Apply/Reset, paging, Back, comparison limits and error/retry behavior pass. The source encoding guard covers every live template. Actual results are in validation/; no summary-only substitute is used.

Local sequential guest request observations ranged {min(row['elapsed_ms'] for row in local['timings']):.2f}–{max(row['elapsed_ms'] for row in local['timings']):.2f} ms in the recorded run. This is a local smoke observation, not a concurrent-load capacity claim.
""")
write("RESPONSIVE_BROWSER_TEST_REPORT.md",f"""
# Responsive and browser validation

Microsoft Edge headless completed {results['after_browser']['passed']} redesigned-state checks, {results['populated_browser']['passed']} populated/interaction checks and {results['live_empty_browser']['passed']} actual live guest empty-state checks, all passing.

Viewports: 1920x1080, 1366x768, 768x1024, 390x844, 360x800. Measured main-card backgrounds are pure white. No page-level horizontal overflow, bank-name/bookmark overlap or tooltip viewport overflow was found. Existing logo images load. Header/sidebar controls and standards-mode document structure are preserved.

Browser interaction covers approved alias search, case/partial matching, changed-filter stale-result hiding, Apply, service-filter score preservation, sorting, Reset, full-result pagination, Back, AJAX bookmark save/removal with exact feedback, one/two/three comparison selections, maximum enforcement, removal and actual existing Comparison prepopulation. Keyboard and click/touch-style tooltip activation and Escape work; native details expand.

Screenshots total 40: 15 matching before, 15 after (Existing/Prospective/Guest), 5 explicitly fictional populated, and 5 actual live guest empty. Isolated account screenshots reproduce the live zero-eligible-data state without exposing original people's preferences. Every populated screenshot has a prominent fictional warning.

The inherited fresh-profile harness blocks external HTTPS font/icon requests. Fallback font/empty icon containers in screenshots are documented rather than attributed to a design change. No Safari/Firefox, physical touch-device or screen-reader lab execution is claimed.
""")
counts="\n".join(f"| {name} | {count} |" for name,count in integrity["counts"].items())
write("DATABASE_DATASET_INTEGRITY_REPORT.md",f"""
# Database, dataset and source integrity

{integrity['passed']} preservation assertions pass; zero fail. All database objects, record fingerprints and normalized schemas exactly match the independently captured pre-Recommendations baseline. No table/column/index/view was added, removed or changed, and no live account, preference, saved record, research or dataset was modified.

| Current preserved object | Records |
|---|---:|
{counts}

The fresh baseline already contained zero saved comparisons; older phase counts remain historical and were not restored or rewritten. All current legitimate records were preserved. Original/cleaned datasets, logos/images, Phase 9 research, prior review ZIPs, prior reports and unrelated source files retain hashes. Any append-only runtime-log exception is explicitly byte-prefix-verified in validation/runtime_log_exceptions.json.

Modified application scope is four existing paths plus three additions, documented by exact hashes in modified_file_inventory.csv. The original questionnaire/template/CSS/JavaScript, onboarding storage/normalizer, recommendation engine/configuration and shared headers/sidebar remain unchanged. auth.py changes only necessary return/error routing; modules.py integrates the Recommendations context/bookmark action.

The protected backup checksum and DPAPI decryption are verified. Private backup contents, SQL dumps, credentials, hashes of individual passwords and personal records are not copied into review artifacts. integrity_baseline.json and validation/integrity_after.json are sanitized object/file fingerprints and counts.
""")
statuses=[
("1","Welcome and Headline","Complete; requested title/purpose reuse the unchanged shared header."),
("2","Banking Preference Summary","Complete; session-owned normalized names, current logos, services/priorities, importance, accessibility, Other and legacy history."),
("3","Update Banking Preferences","Complete; existing prepopulated questionnaire, unchanged validation/storage, allowlisted return, one existing record updated."),
("4","Advanced Search and Filters","Complete; approved aliases/partial/case search, 43-bank directory, 17 services and evidence-aware rating filter."),
("5","Sort Recommendations","Complete; five orders, original personalized rank/ties and full-set normalization preserved."),
("6","Personalized Bank Recommendations","Complete; unchanged engine gates, all qualified results with six-card pagination; live qualified count zero."),
("7","Preference Match Score","Complete; original engine percent, blue meter and accessible explanation; no fabricated live score."),
("8","Evidence Coverage","Complete; original weighted percent, teal meter, criterion counts and unchanged 70% plus additional gates."),
("9","Reasons for Recommendation","Complete; original matched/partial/nonmatch/relative/unknown states and selected supporting evidence."),
("10","Supporting Satisfaction Ratings","Complete; five separate verified measures/scales/N; currently unavailable, with N/A tracks and disabled unsupported thresholds."),
("11","View Bank Profile","Complete; unchanged canonical bankProfile route and eligibility."),
("12","Bookmark Bank","Complete; original owner-scoped table/service, CSRF/idempotence, native/AJAX toggles and Saved Banks/Profile synchronization."),
("13","Add to Comparison","Complete; distinct maximum three selections, removals/count, two/three-bank canonical Comparison navigation; original flags unchanged.")
]
statusrows="\n".join("| "+" | ".join(row)+" |" for row in statuses)
filerows="\n".join(f"| {row['status']} | {row['path']} |" for row in inventory)
write("RECOMMENDATIONS_REDESIGN_REPORT.md",f"""
# SatisBank 2.0 — Recommendations redesign and functional enhancement

Completed 2026-11-27 (Asia/Taipei client date). The /recommendations main content is implemented, validated and running on existing local ports 5000 and 5001. **All 13 requirements are accounted for. {summary['passed']} post-enhancement assertions passed; zero failed.** No new Phase 9 subphase was started.

The current live data has **{audit['live_eligible_banks']} eligible released banks and {audit['live_recommendation_count']} recommendations**. Eligible genuine satisfaction measurements are unavailable. Those limitations remain truthful empty states; fictional populated screenshots do not represent live recommendations.

| No. | Requirement | Implementation / current status |
|---|---|---|
{statusrows}

## Preferences, catalog controls and synchronization

The page reads the authenticated account's current saved preferences via the existing reader; guests cannot see private summaries. Existing/prospective classifications, multiple current banks/logos, actual services/priorities/accessibility and five-point importance values remain separate from research ratings. Other/history choices are preserved and displayed human-readably without raw JSON/internal identifiers.

Update Preferences reuses the original questionnaire in edit/prepopulated flow. A fixed Recommendations return is allowlisted and retained in the signed session across review/edit submissions; external returns are rejected. Original storage validation/UPSERT prevents duplicate preferences. Normal questionnaire use retains Dashboard return. Fresh scoring after update matches Dashboard and personalized Comparison over the entire bank/score/coverage/rank set; Profile reads the same record.

The bank dropdown has **43 original approved entries plus All Banks**; all **49 canonical identities** remain preserved. It uses the approved Bank Profile reconciliation/alias data and alphabetical names. Valid additional linked identities are labelled separately. Services use **17 actual canonical categories and 42 aliases**, with existing visual groups only. Search, individual/combined filters, all five sort modes, Reset, Back and six-card pagination pass. Temporary filters never overwrite preferences or normalize scores on a display subset.

Satisfaction thresholds apply only to eligible comparable five-point overall research; unavailable options are disabled and a crafted valid threshold is explained. Unknown ratings are not zero. Default sorting retains the engine order; alternative sorts retain original ranks/ties. Alphabetic display does not assign a new “best” bank.

## Engine, scores and evidence

The existing Phase 7 engine, version {audit['configuration']['version']}, all scoring weights, normalization rules and {audit['configuration']['minimum_coverage']}% minimum coverage plus additional gates remain unchanged. No second algorithm, threshold bands or automatic facts were introduced. Complete release-view keyset retrieval runs in a repeatable-read snapshot before filtering/pagination.

Preference match and weighted coverage are distinct actual engine outputs. The independent fixture validates 100% assessed match with 13/15 assessed weight = 86.6666666667% coverage. Criterion counts are separate unweighted counts. Existing weighted/threshold/tie/financial scenarios and new direct-engine comparisons pass.

Reasons retain matched, partial, confirmed nonmatch, relative financial and unknown/unsupported distinctions. Supporting links are safe public sources with review/validity dates. Financial disclosures use the original helper's selected comparable group over all candidates, including currency/period/scope/conditions. Different currencies are withheld. No fabricated scores, customer-service claims, sentiment or ratings were generated. Recommendations has no live synthetic mode.

## Actions, error states and layout

Profile links use canonical IDs and the unchanged route. Bookmarks use existing account-owned storage/unique keys and CSRF, with outline/filled state, save/remove, exact feedback, no cross-account ownership override and server-rendered fallback. Comparison uses at most three distinct canonical selections, supports removal/count and actual two/three-bank prepopulation. No new persistent comparison storage was created.

Guest/incomplete/missing preferences, no eligible banks, insufficient evidence, no qualifying matches, filtered empty, unsupported ratings and database/service failure each receive appropriate copy/actions. A failure returns 503 and N/A counts, not a fake zero-result success. Retry/error recovery is tested.

All main cards are **#FFFFFF**, canvas **#F4F6FA**, primary **#0052CC**, dark/muted slate **#102442/#556984**, borders **#CCD7E7**, coverage teal **#0F766E**, with requested green/amber/red status icons and dark readable text. No reusable existing teal token was present, so the requested coverage accent is Recommendations-scoped. Rounded surfaces, soft outer/inset shadows, compact controls and existing typography follow the inspected Dashboard/Bank Profile design references. All CSS/Bootstrap rules are scoped; no shared reset was introduced.

Two-column detailed cards adapt to one column; mobile fields/scores/actions wrap without page overflow. Tooltips support hover/focus/click, Escape and bounded positioning. Native labels/meters/details, accessible bookmark controls and polite feedback are retained. Main title/description are not duplicated.

## Modified and new application files

| Status | Path |
|---|---|
{filerows}

Only these **7 application paths** changed/appeared. The four existing edits are Recommendations HTML/CSS and necessary modules.py/auth.py integration. New files are its presentation/filter helper, JavaScript and scoped grid. Original engine/config, module_data, onboarding, questionnaire HTML/CSS/JS, .editorconfig and encoding test are unchanged. Exact hashes/bytes and verified source copies are provided.

## Actual validation

| Suite | Passed | Failed |
|---|---:|---:|
{testrows}

All mutating tests used unique restored disposable databases. Fictional recommendation/research inputs were evaluated only in memory by the unchanged engine. The 53 original account/auth/engine tests pass without altering their definitions. New cases verify private summary isolation, safe update returns, unchanged weights/normalization/ranks, financial comparability, rating separation, canonical filtering, bookmarks/CSRF, comparison, error handling and current preference synchronization.

Five requested viewport sizes pass: 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. There are 15 matching before, 15 after, 5 clearly fictional populated and 5 actual live guest-empty screenshots. Existing images load; tooltips stay within bounds. The inherited Edge harness blocks external font/icon resources, so fallback fonts/empty icon containers may appear. Safari/Firefox, physical devices and screen-reader laboratory execution are not claimed.

## Preservation, backup and remaining limitations

Header/sidebar templates/CSS, logo/navigation/profile/notification controls and other module source/assets match baseline hashes. The explicitly requested Recommendations description is passed through the unchanged header component. Natural desktop scrollbar width changes are documented separately from source preservation; exact pixel equality is recorded rather than universally claimed.

Every live database object/schema/record fingerprint matches the independently captured Recommendations baseline. Current counts are **{audit['counts']['users']} users, {audit['counts']['user_preferences']} preferences, {audit['counts']['sb_saved_banks']} saved banks, {audit['counts']['sb_saved_comparisons']} saved comparisons and {audit['counts']['sb_bank_identities']} canonical identities**. The fresh baseline already contained zero saved comparisons; old phase counts were not restored. No records, schema, datasets, bank logos, prior archives or Phase 9 evidence were modified/promoted.

A protected pre-enhancement backup was created and verified before application edits. It remains local under .local-backups/recommendations_redesign/; private backup contents/credentials/personal user records are excluded from these review artifacts. All original/cleaned datasets and unrelated source remain unchanged. Runtime log append exceptions, if any, are byte-prefix-verified and explicitly recorded.

Real recommendations and supporting ratings remain limited by missing released evidence, not by invented results or bypassed gates. New live schema/data release/model work would require separate approval; none was undertaken.

## Deliverable locations and review

- RECOMMENDATIONS_REDESIGN_REPORT.md: all 13 statuses and actual results.
- source_files/: seven exact modified/new source copies with original relative paths.
- screenshots/: before, after, fictional populated and actual live-empty desktop/tablet/mobile views.
- BANKING_PREFERENCE_INTEGRATION_REPORT.md, BANK_DIRECTORY_COVERAGE_REPORT.md, CANONICAL_SERVICE_CATEGORY_VALIDATION.md.
- SEARCH_FILTER_VALIDATION_REPORT.md, SORTING_VALIDATION_REPORT.md and SEARCH_FILTER_AND_SORTING_VALIDATION.md.
- RECOMMENDATION_ENGINE_INTEGRATION_REPORT.md, PREFERENCE_MATCH_SCORE_VALIDATION.md, EVIDENCE_COVERAGE_VALIDATION.md and RECOMMENDATION_EXPLANATION_VALIDATION.md.
- CUSTOMER_SATISFACTION_INTEGRATION_REPORT.md, BANK_PROFILE_INTEGRATION_VALIDATION.md, BOOKMARK_INTEGRATION_VALIDATION.md, COMPARISON_INTEGRATION_VALIDATION.md and DASHBOARD_SYNCHRONIZATION_VALIDATION.md.
- DATA_ELIGIBILITY_AND_SEPARATION_REPORT.md, DESIGN_SYSTEM.md, FUNCTIONAL_TEST_REPORT.md, RESPONSIVE_BROWSER_TEST_REPORT.md.
- HEADER_SIDEBAR_PRESERVATION.md, DATABASE_DATASET_INTEGRITY_REPORT.md, modified_file_inventory.csv, integrity_baseline.json and validation/ actual case results.
- ROLLBACK.md, TESTING_AND_LOCAL_REVIEW.md, scripts/ and deliverable_inventory.csv.

Review the local Recommendations page. **Stop here for approval; no additional Phase 9 subphase or unapproved engine/schema change was started.**
""")
required=["RECOMMENDATIONS_REDESIGN_REPORT.md","BANKING_PREFERENCE_INTEGRATION_REPORT.md","BANK_DIRECTORY_COVERAGE_REPORT.md",
    "CANONICAL_SERVICE_CATEGORY_VALIDATION.md","SEARCH_FILTER_VALIDATION_REPORT.md","SORTING_VALIDATION_REPORT.md",
    "RECOMMENDATION_ENGINE_INTEGRATION_REPORT.md","PREFERENCE_MATCH_SCORE_VALIDATION.md","EVIDENCE_COVERAGE_VALIDATION.md",
    "RECOMMENDATION_EXPLANATION_VALIDATION.md","CUSTOMER_SATISFACTION_INTEGRATION_REPORT.md","BANK_PROFILE_INTEGRATION_VALIDATION.md",
    "BOOKMARK_INTEGRATION_VALIDATION.md","COMPARISON_INTEGRATION_VALIDATION.md","DASHBOARD_SYNCHRONIZATION_VALIDATION.md",
    "DATA_ELIGIBILITY_AND_SEPARATION_REPORT.md","modified_file_inventory.csv","FUNCTIONAL_TEST_REPORT.md","RESPONSIVE_BROWSER_TEST_REPORT.md",
    "HEADER_SIDEBAR_PRESERVATION.md","DATABASE_DATASET_INTEGRITY_REPORT.md","ROLLBACK.md","TESTING_AND_LOCAL_REVIEW.md","DESIGN_SYSTEM.md",
    "BOOTSTRAP_LICENSE.txt","integrity_baseline.json"]
for phase in ("before","after"):
    for state in ("existing","prospective","guest"):
        for width in (1920,1366,768,390,360):required.append(f"screenshots/{phase}/{state}_{width}.png")
for width in (1920,1366,768,390,360):
    required.extend([f"screenshots/populated/fictional_{width}.png",f"screenshots/live_empty/guest_{width}.png"])
assert all((OUT/path).is_file() for path in required)
for row in inventory:
    source=APP/row["path"];destination=OUT/"source_files"/row["path"]
    destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,destination)
    assert snapshot.sha(destination)==row["after_sha256"]
artifacts=[]
for path in sorted(OUT.rglob("*")):
    if path.is_file() and "__pycache__" not in path.parts and path.name!="deliverable_inventory.csv" and path.suffix!=".log":
        assert path.suffix!=".dpapi" and path.name!=".env"
        artifacts.append(dict(path=path.relative_to(OUT).as_posix(),bytes=path.stat().st_size,sha256=snapshot.sha(path)))
with (OUT/"deliverable_inventory.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=["path","bytes","sha256"]);writer.writeheader();writer.writerows(artifacts)
print("Recommendations final review:",summary["passed"],"assertions passed; zero failed;",len(artifacts),"artifacts inventoried; 7 source copies; 40 screenshots verified.")
