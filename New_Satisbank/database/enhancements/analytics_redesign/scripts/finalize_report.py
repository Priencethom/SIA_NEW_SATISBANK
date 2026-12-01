"""Generate accurate review documentation, source copies and a sanitized inventory."""
import csv,json,shutil
from pathlib import Path
from snapshot_analytics import snapshot,OUT,APP
SUITES=["after_browser","populated_browser","statistical_results","functional_results","structural_security_results",
    "regression_cases","catalog_validation","source_audit","local_smoke","integrity_after"]
results={}
for name in SUITES:
    result=json.loads((OUT/f"validation/{name}.json").read_text())
    assert result["failed"]==0,name
    results[name]={key:result.get(key) for key in ("passed","failed")}
def write(name,body):(OUT/name).write_text(body.strip()+"\n",encoding="utf-8")
def luminance(color):
    values=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
contrast=[]
for name,fg,bg in [("primary button","#ffffff","#0052cc"),("heading","#0052cc","#ffffff"),
        ("body","#102442","#ffffff"),("muted text","#556984","#f4f6fa"),("supporting blue","#073283","#ffffff")]:
    low,high=sorted([luminance(fg),luminance(bg)]);ratio=(high+.05)/(low+.05)
    contrast.append(dict(pair=name,foreground=fg,background=bg,ratio=round(ratio,3),minimum=4.5,passed=ratio>=4.5))
assert all(c["passed"] for c in contrast)
write("validation/color_contrast.json",json.dumps(contrast,indent=2))
results["color_contrast"]=dict(passed=len(contrast),failed=0)
summary=dict(passed=sum(r["passed"] for r in results.values()),failed=sum(r["failed"] for r in results.values()),suites=results,
    scope="Post-enhancement assertions; original 20 before-browser baseline checks are separate. Passing checks do not imply unavailable genuine research or untested browser families have become available.")
write("validation/test_summary.json",json.dumps(summary,indent=2))
catalog=json.loads((OUT/"validation/catalog_validation.json").read_text())
audit=json.loads((OUT/"validation/source_audit.json").read_text())
integrity=json.loads((OUT/"validation/integrity_after.json").read_text())
local=json.loads((OUT/"validation/local_smoke.json").read_text())
shell=json.loads((OUT/"validation/header_sidebar_preservation.json").read_text())
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8",newline="") as stream:inventory=list(csv.DictReader(stream))
assert len(inventory)==8
write("BANK_DIRECTORY_COVERAGE_REPORT.md",f"""
# Bank directory coverage

The default Analytics bank filter contains **{catalog['directory_entries']} original entries**, all {catalog['selectable']} resolved and selectable, plus All Banks. There are {catalog['unresolved']} unresolved entries in that inventory. The live canonical catalog retains all {audit['counts']['sb_bank_identities']} identities.

The existing Bank Profile reconciliation is reused: {catalog['reused_reconciliation_path']}. SHA-256: {catalog['reused_reconciliation_sha256']}. No competing reconciliation, hardcoded bank list, duplicate identity or new logo mapping was introduced. Display ordering is alphabetical; search uses approved directory names and aliases.

All 43 entries, canonical IDs and supported aliases are listed in bank_directory_coverage.csv. Genuine research coverage is currently unavailable; a listed bank does not establish current operation, a local branch or eligible survey/app-review evidence. The KPI counts only actually represented research banks.

All seven catalog audit assertions passed, including exact canonical IDs, unique original directory and approved taxonomy/alias validation. See validation/catalog_validation.json.
""")
rows="\n".join(f"| {r['service_id']} | {r['service_code']} | {r['service_name']} |" for r in catalog["categories"])
write("CANONICAL_SERVICE_CATEGORY_VALIDATION.md",f"""
# Canonical service category validation

**{catalog['canonical_categories']} categories / {catalog['service_aliases']} aliases** are unchanged. The default dropdown has {catalog['dropdown_options']} choices including All Categories. Every MariaDB ID/code/name and alias/target pair exactly matches its approved cleaned CSV. The original workbook is structurally readable; application requests query MariaDB instead of files.

Visual group labels organize the existing categories and do not create database taxonomy records. Only explicit supported research relationships can filter service analysis. Bank service availability is never substituted for research usage, preference or satisfaction.

| Canonical ID | Existing code | Existing display name |
|---|---|---|
{rows}

See validation/catalog_validation.json for actual assertions and RESEARCH_DATA_SOURCE_MAPPING.md for source boundaries.
""")
testrows="\n".join(f"| {name} | {r['passed']} | {r['failed']} |" for name,r in results.items())
write("FUNCTIONAL_TEST_REPORT.md",f"""
# Functional and regression validation

Completed on 2026-11-27 (Asia/Taipei client date): **{summary['passed']} passed, {summary['failed']} failed** across the post-enhancement assertion suites below. Baseline browser checks are separate.

| Suite | Passed | Failed |
|---|---:|---:|
{testrows}

All mutating account/auth/profile/recommendation tests used disposable restored databases. Research fixtures existed in memory only. Original test definitions were loaded unchanged; the runner redirected imports to this checkout and output to this enhancement directory. The 53 legacy cases include 34 profile/registration, 1 complete authentication flow and 18 recommendation-engine cases.

New functional checks cover validated filters, default/source/demo/private states, scoped combined filters, privacy, generic 503 errors, anonymous/guest access and unrelated route responses. Statistical, structural/security and browser cases are independently recorded. Native server-rendered GET filtering remains available.

Live guest-only tests passed on both existing local ports. Local sequential request times ranged from {min(t['elapsed_ms'] for t in local['timings']):.2f} to {max(t['elapsed_ms'] for t in local['timings']):.2f} ms in that run. This is a smoke/performance observation, not a concurrent-load or deployment-capacity claim.

Case-level evidence: validation/*_results.json, validation/regression_cases.json, validation/regression_output.txt, validation/after_browser.json, validation/populated_browser.json and validation/local_smoke.json. Validation/test_summary.json is the machine-readable combined summary.
""")
write("STATISTICAL_VALIDATION_REPORT.md",f"""
# Independent statistical validation

**{results['statistical_results']['passed']} checks passed; zero failed.** Expected values were calculated independently from elementary formulas, not copied from the implementation.

The explicit actual-rating fixture [1,2,3,4,5] has N=5, mean=3, median=3, sample SD=sqrt(2.5), minimum=1 and maximum=5. Additional prospective/unknown/missing/invalid responses do not enter those actual ratings. Overall is 3 while the mean of four other dimension means is 3.5, proving that overall is not synthesized from them.

Tests cover even median, N=0/1, constant data, invalid numeric types/nonfinite values, exact integer and decimal-bin boundaries, source duplicates/conflicts, missing identities, mixed contexts/scales, genuine/demo eligibility, service usage/preferences/actual satisfaction, sentiment denominators/unclassified handling and BSP source/period/unit restrictions.

The eight-review fixture has classified counts 3/2/1 and two unclassified, using denominator six. Supported bank/service/Existing/year filtering yields actual N=3/mean=3. Source filtering and nonapplicable filters do not contaminate other streams. BSP lines require two or more compatible years, reject lookalike domains and conflicting same-year values, and space x coordinates by elapsed time.

See DESCRIPTIVE_STATISTICS_METHODOLOGY.md, SENTIMENT_CALCULATIONS.md and validation/statistical_results.json for expected formulas and complete actual fixture results. No inferential significance, causal claim or genuine research finding is asserted from these fictional fixtures.
""")
write("RESPONSIVE_BROWSER_TEST_REPORT.md",f"""
# Responsive browser validation

Fresh-profile Microsoft Edge headless completed **{results['after_browser']['passed']} redesigned-state/interaction assertions** and **{results['populated_browser']['passed']} fictional populated-layout assertions**, all passing.

Five viewports: 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. Every verified/synthetic/BSP screen has all 13 sections, pure white main cards, 44 default bank choices, 18 service choices, keyboard focus and no page-level horizontal overflow. Notification behavior is preserved. Native table/card scrolling handles wide/detailed content.

Interaction checks cover bank alias search, Apply/Reset, retained selection, supported and explained unsupported filters, explicit demo activation/deactivation, prospective actual-rating exclusion, independent review count, metric switching, Back navigation, stale-result hiding, error/retry and duplicate-ID/runtime-error checks.

Fictional populated screenshots exercise distributions, respondent doughnut, bank bars, descriptive/service tables, reviews, sentiment and a compatible multi-year line. Every such screenshot has a prominent FICTIONAL TEST FIXTURES ONLY warning; no fictional research is stored in a database.

There are 15 matching before screenshots, 15 after screenshots and 5 populated screenshots. Header/sidebar source/DOM/style/geometry preservation and explained rendering differences are separately documented in HEADER_SIDEBAR_PRESERVATION.md.

The inherited browser harness blocks external HTTPS font/icon resources. Fallback fonts/empty icon containers may appear in screenshots while the original icon markup is unchanged. No Firefox/Safari, physical mobile or screen-reader execution is claimed.
""")
countrows="\n".join(f"| {name} | {count} |" for name,count in integrity["counts"].items())
write("DATABASE_INTEGRITY_REPORT.md",f"""
# Database and file integrity

**{results['integrity_after']['passed']} checks passed; zero failed.** Every live database object, normalized schema hash and record fingerprint exactly equals the independently captured pre-Analytics baseline. No table, column, index, view or record was added, removed or modified.

| Preserved object | Current records |
|---|---:|
{countrows}

All seven users, two preferences, two saved-bank records and the existing saved comparison are preserved, including legitimate additions predating this baseline. No existing address was invented. Original/cleaned datasets, bank logos, Phase 9 evidence, historical baselines and review archives retain their hashes. Dashboard, Bank Profile, Comparison, auth/onboarding and the recommendation engine are unchanged.

Three existing application files changed; five Analytics application files were added. See modified_file_inventory.csv for exact hashes and byte sizes. Protected backup checksum and DPAPI decryption were verified; private backup contents are not copied into review artifacts.

One pre-existing local runtime log appended while running; its original byte prefix matches the old hash. This is a documented append-only exception, not a rewritten research or application artifact. See validation/runtime_log_exceptions.json. Shared-header purpose text, old BOM blank-line removal and native scrollbar/rasterization effects are documented separately from database integrity.

Sanitized before results: integrity_baseline.json (hashes/counts only). Sanitized after results: validation/integrity_after.json. No account values, credentials, password hashes, database dump or private preference payload is included in these reports.
""")
status=[
("1","Analytics Headline","Complete; unchanged shared header with requested Analytics title/purpose."),
("2","Analytics Filters","Complete; 43 searchable banks, 17 services, All/Existing/Prospective, four source choices; supported filters apply and unsupported relationships are explained."),
("3","Data Overview","Complete; four source-aware KPIs, N/A versus confirmed zero, explicit scale/N and review period."),
("4","Customer Satisfaction Analysis","Complete; five explicit dimensions and comparable actual experiences only; genuine ratings unavailable."),
("5","Descriptive Statistics","Complete; N/mean/median/sample SD/min/max from valid individual observations; genuine raw store missing."),
("6","Satisfaction Distribution","Complete; exact observed integer/decimal frequencies with honest genuine empty state."),
("7","Bank Satisfaction Comparison","Complete; five metric choices, all eligible banks, scale/N and internal scrolling; genuine comparative ratings unavailable."),
("8","Survey Respondent Analysis","Complete; Existing/Prospective/Unknown counts and all-respondent denominator; no account/onboarding substitution."),
("9","Banking Service Analysis","Complete for supported source relationships; genuine and imported demo service-level relationships are unavailable."),
("10","Bank App Review Analysis","Complete rating/count/distribution/period/source presentation; genuine store and verified feedback themes unavailable."),
("11","Sentiment Analysis","Complete explicit approved-label calculations and unclassified denominator handling; genuine results unavailable, no new model."),
("12","BSP Report Analysis","Complete official eligibility/table and compatible two-plus-year charts; current eligible indicators zero."),
("13","Key Analytical Insights","Complete deterministic summaries only when supported; current genuine insights unavailable.")
]
statusrows="\n".join("| "+" | ".join(r)+" |" for r in status)
filerows="\n".join(f"| {r['status']} | {r['path']} |" for r in inventory)
write("ANALYTICS_REDESIGN_REPORT.md",f"""
# SatisBank 2.0 — Analytics redesign and functional enhancement

Completed 2026-11-27 (Asia/Taipei client date). The redesigned /analytics main content is implemented, validated and running on the existing local ports 5000 and 5001. All **13 requested sections** are present, including honest unavailable-data states. **{summary['passed']} post-enhancement checks passed; zero failed.** No new Phase 9 subphase was started.

The interface supports current limited verified data and future approved populated sources. It does not claim missing genuine research has been integrated or verified. Existing imported simulations remain an explicit, conspicuously labelled separate mode.

| No. | Section | Implementation and current data status |
|---|---|---|
{statusrows}

## Catalogs and filters

Default bank filter: **43 original inventory entries plus All Banks**, alphabetically searchable by existing names/aliases. All **49 canonical identities** are preserved; a valid additional linked identity is labelled separately. Service filter: **17 exact canonical categories, 42 aliases**, with visual groups only. Respondents: All, Existing Bank Clients, Prospective Bank Clients, with Unknown retained transparently in distributions. Sources: All Eligible Sources, Customer Survey, BSP Reports and Bank App Reviews.

Server-side canonical/enum/year validation, dynamic Apply/Reset, selected-state retention, stale-response cancellation, metric switching, Back support, native GET fallback and clear unsupported-filter notices passed. Survey service/year relations must be explicit; respondent type never filters unrelated reviews/BSP. Unselected streams do not emit irrelevant scope warnings. See FILTER_VALIDATION_REPORT.md.

## Calculations and data separation

Mean, median, n−1 sample SD, min/max and per-metric valid N use complete eligible observations. Independent expected fixtures validate the calculations. Missing/invalid values are excluded; unavailable sources are N/A, confirmed empty counts are zero. Explicit overall satisfaction is not an average of four dimensions. Prospective/unknown responses cannot become actual satisfaction. Mixed contexts/scales are withheld; exact duplicate identities count once and conflicting versions are excluded.

App stars are separate from survey experience and sentiment. Classified sentiment percentages exclude unclassified reviews; only documented existing labels are used. BSP figures retain published units, reporting years, official source and national/sector scope; no single-point trend or bank-safety claim is invented. Insights are descriptive and deterministic, never personalized recommendations or significance claims.

The current genuine survey/app-review raw stores are missing; eligible bank-level satisfaction is empty; BSP has zero current indicator rows. Existing demo data is 150 survey respondents (130 Existing/20 Prospective) and 130 app reviews. It is never combined with genuine data or real BSP. No new synthetic rows, sentiment models, feedback themes or research claims were generated. RESEARCH_STORAGE_PROPOSAL.md is a logical future proposal only, with no DDL deployment.

## Design, layout and accessibility

Pure **#FFFFFF main cards**, **#F4F6FA canvas**, **#0052CC royal blue**, **#073283 existing secondary blue**, **#102442/#556984 slate**, **#CCD7E7 borders** and the requested green/amber/red sentiment accents match the inspected Dashboard/Bank Profile Soft UI. No existing teal token was found, so no purported existing teal color was invented. Rounded cards, soft outer shadows, recessed controls, compact native charts and visible keyboard focus are scoped exclusively to Analytics.

Five requested desktop/tablet/mobile viewport sizes passed, including populated fictional layouts. All main cards were measured white, and no page-level horizontal overflow was found. Wide tables and complete bank/review details scroll internally. Contrast checks passed. Accessibility uses labels, native controls, status announcements, chart text/tables and focusable descriptions; no screen-reader lab certification is claimed.

The shared header/sidebar templates, CSS, navigation, logo and controls are unchanged. The requested Analytics description is supplied through existing header context. The old template BOM was removed, eliminating an 18px mobile blank line; natural scrollbar and measured rasterization differences are documented in HEADER_SIDEBAR_PRESERVATION.md. Exact screenshot equality is reported separately rather than universally claimed.

## Reused services and source changes

Reused Flask connection/access/CSRF/session infrastructure; repeatable-read snapshots; module_data safe URL/evidence/catalog helpers; Bank Profile original-directory reconciliation; Comparison category grouping; Dashboard approved weighted aggregate summarizer; unchanged recommendation-engine number/date/evidence helpers. Runtime requests use MariaDB, not CSV/Excel. The new statistical functions contain calculations rather than embedding them in templates. Scoped Bootstrap grid source and license are included.

| Status | Application path |
|---|---|
{filerows}

Only these **8 application paths** changed or were added. Exact before/after hashes, bytes and source copies are in modified_file_inventory.csv and source_files/. Requirements and all unrelated application files are unchanged.

## Validation and preservation

| Suite | Passed | Failed |
|---|---:|---:|
{testrows}

Original registration/profile/authentication/recommendation test definitions passed on disposable databases. New tests validate filter combinations, prospective/source separation, independent expected statistics, source links/escaping, private-data boundaries, missing/error states, keyboard interaction, native chart updates and layout. Live guest checks passed on both existing ports. No live modification tests were used.

Live database objects, schemas and record fingerprints exactly match the Analytics baseline: **7 users, 2 preference records, 2 saved-bank records, 1 saved comparison and 49 canonical identities** are preserved. All original/cleaned datasets, logos, Phase 9 research, historical baselines and review ZIPs are preserved. One prior runtime log appended; its original byte prefix is intact. No unauthorized schema change or research promotion occurred.

The protected pre-enhancement backup was created and verified; it remains outside the review documentation under .local-backups/analytics_redesign/. No private backup, database dump, credentials, password hashes, user records or private onboarding payloads were added to review artifacts.

## Review artifacts and limitations

- 15 before screenshots, 15 redesigned verified/synthetic/BSP screenshots, and 5 fictional populated screenshots across all five viewports.
- Catalog coverage/validation, source mapping, eligibility, KPI/statistical/sentiment/BSP/chart documentation, proposal, exact file inventories, actual case results, preservation evidence and rollback instructions are included.
- Microsoft Edge headless was tested; Firefox/Safari, physical touch devices and screen-reader execution were not. The inherited harness blocks external font/icon resources, so fallback typography/empty icon containers in screenshots are documented.
- Genuine service research, raw survey/review stores, sentiment results and feedback themes still require approved collection/verification/storage. The proposed store must receive explicit schema approval and isolated validation before any live DDL or data release.
- Local response observations are smoke timings, not a concurrent-load capacity guarantee.

Review /analytics locally; explicit demo activation is available in the filter disclosure, and Reset returns to genuine defaults. The current limited-data state is deliberate. **Stop here for review and approval; no further Phase 9 subphase is authorized or started.**
""")
# Verify required documentation, image sets and source-copy integrity.
required=["ANALYTICS_REDESIGN_REPORT.md","FILTER_VALIDATION_REPORT.md","BANK_DIRECTORY_COVERAGE_REPORT.md",
    "CANONICAL_SERVICE_CATEGORY_VALIDATION.md","RESEARCH_DATA_SOURCE_MAPPING.md","KPI_CALCULATIONS.md",
    "DESCRIPTIVE_STATISTICS_METHODOLOGY.md","SENTIMENT_CALCULATIONS.md","BSP_INDICATOR_MAPPING.md",
    "CHART_AND_VISUALIZATION_DOCUMENTATION.md","DATA_ELIGIBILITY_AND_SEPARATION.md","modified_file_inventory.csv",
    "FUNCTIONAL_TEST_REPORT.md","STATISTICAL_VALIDATION_REPORT.md","RESPONSIVE_BROWSER_TEST_REPORT.md",
    "HEADER_SIDEBAR_PRESERVATION.md","DATABASE_INTEGRITY_REPORT.md","ROLLBACK.md","RESEARCH_STORAGE_PROPOSAL.md",
    "DESIGN_SYSTEM.md","TESTING_AND_LOCAL_REVIEW.md","integrity_baseline.json","BOOTSTRAP_LICENSE.txt"]
for phase in ("before","after"):
    for state in ("verified","synthetic","bsp"):
        for width in (1920,1366,768,390,360):required.append(f"screenshots/{phase}/{state}_{width}.png")
for width in (1920,1366,768,390,360):required.append(f"screenshots/populated/fictional_{width}.png")
assert all((OUT/path).is_file() for path in required)
for row in inventory:
    source=APP/row["path"];target=OUT/"source_files"/row["path"]
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    assert snapshot.sha(target)==row["after_sha256"]
deliverables=[]
for path in sorted(OUT.rglob("*")):
    if path.is_file() and "__pycache__" not in path.parts and path.name!="deliverable_inventory.csv" and path.suffix!=".log":
        assert path.suffix!=".dpapi" and path.name!=".env"
        deliverables.append(dict(path=path.relative_to(OUT).as_posix(),bytes=path.stat().st_size,sha256=snapshot.sha(path)))
with (OUT/"deliverable_inventory.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=["path","bytes","sha256"]);writer.writeheader();writer.writerows(deliverables)
print("Final review:",summary["passed"],"checks passed; zero failed;",len(deliverables),"artifacts inventoried; 8 source copies verified; 35 required screenshots present.")
