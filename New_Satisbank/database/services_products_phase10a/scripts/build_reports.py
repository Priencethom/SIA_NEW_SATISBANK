"""Final Phase 10A reports and four-stage completion proposal. No application/live changes."""
import json,re
from pathlib import Path
from build_dataset import APP,OUT,P10,ASOF,read,write
def md(n,s):
 s=re.sub(r'\bPhase(?=\d)', 'Phase ', s)
 s=re.sub(r'\b(all|All|existing|original|previous|prior|selected|of|with|remaining|necessary)(?=\d)',r'\1 ',s)
 s=re.sub(r'(\d)(users|preferences|saved|identities|categories|responses|metrics|reviews|banks|bank|products|rates|fees|fee|source|observations|rows|records|coordinates|priorities|cases|category|identifiers|localities|assertions|objects|candidates|percent|day|days|staged|native|eligible|synthetic|high|medium|uncertain|dated|pending|conditional|live|review|Existing|Prospective)',r'\1 \2',s)
 s=re.sub(r'(\d)(January|February|March|April|May|June|July|August|September|October|November|December)',r'\1 \2',s)
 s=re.sub(r'(January|February|March|April|May|June|July|August|September|October|November|December)(\d{4})',r'\1 \2',s)
 (OUT/n).write_text(s.strip()+'\n',encoding='utf-8',newline='\n')
def table(headers,rows):
 return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(str(v).replace('|',' / ').replace('\n',' ') for v in r)+' |' for r in rows])
def main():
 summary=read(OUT/'cleaned/SUMMARY.json');m=read(OUT/'cleaned/COMPLETENESS_METRICS.json')
 tests=read(OUT/'validation/PHASE10A_TEST_RESULTS.json');p10=read(OUT/'validation/relevant_phase10/AUTOMATED_TEST_RESULTS.json');p72=read(OUT/'validation/existing72/AUTOMATED_TEST_RESULTS.json');demo=read(OUT/'validation/ACADEMIC_MODE_FEASIBILITY.json')
 assert all(t['failed']==0 for t in [tests,p10,p72,demo])
 total=tests['passed']+p10['passed']+p72['passed']+demo['passed']
 fixed=table(['Requirement','Phase10','Phase10A (same overall denominator)'],[(r['Requirement'],f"{r['Phase10 Field Completeness']:.2%}",f"{r['Phase10A Field Completeness']:.2%}") for r in m['fixed_overall_profiles']])
 targeted=table(['Requirement','Target cohort rows','Populated / specified field cells','Targeted field completeness'],[(r['Requirement'],r['Phase10A Cohort Rows'],f"{r['Substantive Cells']}/{r['Cell Denominator']}",f"{r['Phase10A Field Completeness']:.2%}") for r in m['targeted_field_profiles']])
 ready=table(['Entity','Candidate rows','Human-review ready','Conditional dependency-ready','Actual operationally eligible'],[(r['Entity Type'],r['Phase10A Targeted Candidate Rows'],r['Phase10A Human Review Ready'],r['Phase10A Conditional Dependency Ready'],0) for r in m['readiness']])
 banks=read(OUT/'cleaned/bank_verification.json')
 priority=table(['Canonical ID','Exact retained canonical name','Operating package'],[(r['Bank ID'],r['Canonical Bank Name'],'Ready for Human Review' if r['Operating Evidence Supported'] else 'Requires Additional Evidence') for r in banks if r['Priority']])
 matrix=table(['Module','Available now','Remaining integration / limitation'],[
 ('Dashboard','Canonical49 identities, stored preferences, separate synthetic metric cohort','Stage3 demo aggregate/ranking adapter and visible synthetic labels; verified satisfaction reader currently empty.'),
 ('Comparison','Current2–3bank selection and public-data readers;59 targeted products,31 rates,75 fee/balance disclosures in this review package','Release approved records; add separate demo rating data adapter. Do not score incompatible rates or undated fees.'),
 ('Analytics','Existing explicit synthetic classification reads150responses/150metrics/130reviews; bank/respondent filters supported','Service/year linkage absent for synthetic cohort; review sentiment has no respondent relationship. BSP10rows need scoped integration.'),
 ('Recommendations','Existing preferences/taxonomy/evidence-gated engine and explanation paths','Verified financial comparative groups incomplete. Demo illustration needs explicitly separate provenance-aware adapter, not fake VERIFIED inputs.'),
 ('Bank Profile','Canonical identity, public profile/product/service/financial readers;34 conditional bank profiles','Release actual records and add clearly labelled demo satisfaction/feedback summaries; safety facts cannot become a solvency score.'),
 ('Nearby Banks','207 staged branch candidates across43 bank IDs;48 localities','No staged coordinates and zero confirmed map points. No real branch map/distance demo until genuine coordinates and branch evidence are integrated.'),
 ('Saved Banks / comparisons','Existing per-user saves and ownership handling;2 saved banks/1 saved comparison preserved','Continue canonical-ID saving; mode context may be display/filter state and must never alter saved ownership.'),
 ('Profile / Onboarding','Existing8 users/2 preferences;49 bank and17 service choices','No UI/auth/profile changes required; show which data mode informs explanations after Stage3 approval.'),
 ('How It Works','Existing process and evidence explanations','Stage3 copy can explain academic versus verified modes without redesign or fabricated guarantees.')])
 md('PHASE_10A_BANK_VERIFICATION_REPORT.md',f"""
# Phase 10A — Minimum Viable Dataset Completion
Date: {ASOF} (Asia/Taipei). **Research, review package and validation completed. No live release, application change or new mode activation.**

## Practical result
Retained all49 canonical banks and17 categories. Investigated every bank, prioritizing the specified18. **34 banks** now have scoped dated national operating-activity packages connected to proposed bank/product/service dependencies; **17/18 priority banks** are supported. These reuse and recheck Phase9A's recent evidence, rather than claiming34 newly discovered banks. GM Bank remains pending: its available news is too old to establish recent operation under the reused90-day research rule.

There are **59 selected products**, including every correct prior54 package and five targeted deposit records. **56 products** are ready for human fact review. Tonik Account and Time Deposit add two complete requirement packages. Maybank Classic TD, ADDvantage Flex and EastWest Peso TD remain explicit eligibility/application-evidence holds. Two otherwise review-ready GM Bank products have no complete operating-bank parent, leaving54 conditionally complete product dependencies.

There are **31 scoped rate disclosures**, **six complete rate packages for review** and **75 fee/balance disclosures**, with **zero fee packages** meeting the effective-date-complete release standard. Missing terms remain documented; no value, date or approval was invented.

## Priority banks
{priority}

All49 identities match existing BSP institution IDs and classification records. All49 also have exact/explicit-name-alias matches in dated PDIC insured-bank directories as of15April2026. This is dated membership evidence, not a present-day solvency guarantee or an active local-branch certification. Regulator maintenance dates are not license effective dates.

BSP InstaPay/PESONet participant lists dated31October2026 support recent national payment activity; Treasury's17November2026 OFBank app disclosure supports OFBank. Pangasinan Bank's5October2026 premises advisory supports its separate recent activity. National/digital reach, Pangasinan business addresses and dated branch lists remain distinct from current local branch/product operation.

## Category and classification decisions
All61 category cases were reviewed: **32 High-confidence proposals, eight Medium-confidence proposals,21 unresolved cases**. Proposals use only existing17 categories, retain product subtypes, eligibility, pricing and channel scope, and remain pending real approval. Agricultural/motorcycle/mixed-purpose/jewelry/menu-only ambiguities are not forced. Mapping remains456/517 (88.20%) live, potentially496/517 (95.94%) after all40 approved proposals. There is no invented improvement to this already-completed review.

Reconfirmed current BSP subtype2 for SB-002 AUB, SB-004 Bank of Commerce, SB-016 EastWest and SB-027 Philtrust. Proposed Universal Bank corrections preserve the old Commercial Bank history; no canonical classification or status was updated.

## Financial findings
The five Tonik PRD-0036 terms preserve their explicit24August2026 effective date, separate tenors, base rates and conditional1% bonus. New account/FAQ documents establish customer eligibility, verified-ID application requirements and TD placement scope; they do not approve anyone's actual account or guarantee local branch service.

A sixth package proposes Maya Savings' regular3% annual base rate and an explicit **1May2026** effective date. The current Maya Bank savings page corroborates the amount; an official Maya product article explicitly says “starting May1,2026.” Native REC6-7A16C98A3AEA7FB7 retains its original stored1April2026 date; legacy RT-0339 already records1May. The proposed correction requires explicit reviewer/source-authority adjudication and preserves both originals. Maya Wallet is not treated as a licensed digital bank. Conditional bonuses up to15% are excluded from this base-rate record.

The other25 rates retain missing effective dates, basis or scope. Maybank's February2026 FAQ version is not a financial effective date. EastWest's24November–1December2026 window is preserved, but a withholding-tax “p.a.” footnote is not used to invent the TD rate's annual/monthly basis. UNO card-activation effective-date wording is not applied to every savings rate/fee.

Fee evidence includes transfer schedules, zero/waived charges, minimum placements and balances. Missing is never converted to zero; percentage charges and monetary amounts remain distinct. No75-row fee package is approved for financial scoring merely because the schedule is publicly accessible.

## Original legacy provenance recovered
Recovered the original13-observation official_evidence.json in three dataset folders and two ZIPs. Every copy matches recorded SHA256 **5b7cf990d35e7860e6ecc7d7fcc59f50b8314b71f4d25c481c1b0541ec136a73**. All13 source rows, URLs and summaries reconcile. A byte-identical evidence copy and recovery crosswalk are included; original files, ZIPs, live source paths and statuses are unchanged. Recovery resolves custody, not substantive verification.

## Review and release readiness
{ready}

Conditional means the supported facts and existing staging dependencies can form a graph **only after** genuine record-specific decisions, scoped VERIFIED source evidence, canonical operating-status/category/date approvals and real verification/validity horizons. It is not a release instruction or automatic evidence promotion. Actual eligibility is0 across all298 candidates.

CONSOLIDATED_HUMAN_REVIEW.xlsx groups records by bank while retaining individual decisions. All reviewer identities/approvals, actual verification dates and proposed/approved validity cells remain blank. No fictional reviewer from isolated tests is copied into research data.

## Completeness
{fixed}

The unchanged overall profile compares identical Phase10 denominators; no original workbook/live field was overwritten. New targeted-cohort measurements are:
{targeted}

Targeted cohorts have different denominators and are not substituted into the overall comparison. D013 includes28 selected loan products; D017 is337 evidence-claim log rows; D018 is candidate audit-field coverage, not verified financial accuracy. Field population/audit100% does not mean financial verification100%.

All59 product IDs have valid same-bank native identities. Physical source-file traceability improves1943/1956 to1956/1956 using the recovered crosswalk. Human-approved source verification remains0/1956; complete rate-review packages6/31 (19.35%), fee-review packages0/75; actual operational/recommendation eligibility0/298.

## Academic demonstration assessment
The current database already holds150 DEMO ONLY responses,150 synthetic metrics and130 synthetic reviews, covering49 bank identities. All are SYNTHETIC, not genuine research. Of responses,130 are Existing and20 Prospective. The20 prospective respondents have no experience ratings;35 existing respondents lack digital-banking scores. Use per-dimension sample counts: service/trust/loyalty130, digital95; dimension coverage49/49/48/49 banks. Never impute zeros or rank missing dimensions as poor performance.

The existing Analytics synthetic reader works; the verified satisfaction reader intentionally returns no facts. A global Academic Demo Mode is **feasible but neither implemented nor activated**. Existing synthetic records can support labelled demo ratings, feedback, rankings and illustrative preference matches after approved integration. Verified mode must continue using existing operational gates. Published real-bank financial disclosures can be displayed with sources/date limitations but cannot become fabricated or automatically verified scoring inputs.

There are207 staged branch addresses across43 banks and **zero coordinates / confirmed map locations**. Real maps/distances remain blocked; product/satisfaction data cannot manufacture locations. BSP secondary data has10 staged source observations and0 released indicators. Bank Safety Insights may describe dated BSP/PDIC identity facts and caveats, not synthesize financial safety/solvency ratings.

## Validation and preservation
{p72['passed']} existing integration checks, {p10['passed']} relevant Phase10 checks, {tests['passed']} Phase10A checks and {demo['passed']} read-only demo-feasibility checks pass: **{total} assertions, zero final failures**. Eleven workbooks opened read-only in Microsoft Excel. Native tests rehearsed complete two-bank/profile/product/service/six-rate graphs with explicitly fictional approvals in disposable databases, then restored all pre-fixture fingerprints. All97 live/native FK relationships remain orphan-free.

The live46-object fingerprint matches accepted Phase10. Full preservation evidence covers6,032 pre-existing files, users/preferences/saves, Phase9/10 history and protected backups. No live DML/DDL, schema, frontend/backend, header/sidebar, authentication, dataset or threshold change occurred. Final whole-file verification is recorded separately from tests that need the original DPAPI user context.

## Next steps
Follow only the four stages in SIMPLIFIED_SYSTEM_COMPLETION_PLAN.md: (1) consolidated review/controlled release, (2) remaining dataset integration, (3) functionality completion in the existing UI, (4) essential testing/documentation. The retained PHASE_10B_PROPOSED_RESOLUTION_PLAN.md filename now points to consolidated Stage1; it does not initiate another research phase.

**Phase10A ends here. Await explicit review/approval before consolidated release or system integration.**
""")
 md('LEGACY_EVIDENCE_RECOVERY_REPORT.md',"""
# Legacy Evidence Recovery
**Original recovered; no reconstruction or live update.**

The13 legacy evidence rows reference source_file_id58 and the historical relative path validation/verification_logs/official_evidence.json. Phase10's configured root-path check could not locate it.

A read-only filename and ZIP-central-directory search found the original at:
- 1datasets/datasets/validation/verification_logs/official_evidence.json
- datasets_updated_1/validation/verification_logs/official_evidence.json
- datasets_updated_2/validation/verification_logs/official_evidence.json
- datasets_Updated.zip: datasets_Updated/validation/verification_logs/official_evidence.json
- datasets_updated_2.zip: datasets_updated_2/validation/verification_logs/official_evidence.json

All five match the recorded SHA256: 5b7cf990d35e7860e6ecc7d7fcc59f50b8314b71f4d25c481c1b0541ec136a73. All13 native source rows reconcile URL and evidence_summary exactly. Search details are in validation/LEGACY_FILE_SEARCH.json; the clean recovery crosswalk is cleaned/legacy_recovery.csv. The byte-identical review copy is evidence/recovered/official_evidence.json.

Original access observations remain dated26November2026. Their dynamic-directory/403/404 limitations, historical identity, locator-only and one-day closure scopes remain unchanged. Locating the file does not certify current operation, rate schedules, product terms or coordinates. Current BSP APIs and later collected official sources are separate evidence, not retroactively fabricated content.

No original dataset/file/ZIP was renamed, overwritten or deleted. The stored live relative path and source statuses were not updated. A future controlled release can use the documented locator/crosswalk after approval; Phase9/10 audit history remains intact.
""")
 md('SYSTEM_MODULE_READINESS_REPORT.md',f"""
# System Module and Academic Demonstration Readiness
**Assessment/proposal only; no application or mode change.**

## Current source inventory
- Canonical bank master49, service taxonomy17, localities48: already integrated for identities, choices and relationships.
- Synthetic response/metric tables150 each and synthetic reviews130: already in separate DEMO ONLY tables, all49 bank IDs represented. Existing Analytics exposes an explicit synthetic classification.
- Clean source files: 1datasets/datasets/cleaned/customer_satisfaction/synthetic_demo/Synthetic_Responses.csv, Synthetic_Metrics.csv and Synthetic_Reviews.csv. Original D_Customer satisfaction.xlsx also has “Real”/template worksheets; their names do not prove real research. Imported counterparts are explicitly QUARANTINED and must not be relabeled as genuine observations.
- Service/product staging605products,517versions,455rates,558fees: present but no public operational release. Phase10A narrows useful review packages without importing more.
- Branch candidates207 across43 bank identities: addresses exist, coordinates0, confirmed map points0.
- BSP_Secondary_Data.csv:10 secondary observations; released sb_secondary_indicators0. National statistics are not bank- or Pangasinan-specific customer satisfaction.
- Bank Safety Insights: BSP identities/classifications and dated PDIC membership support sourced factual notes only. No approved safety/solvency or trust-score dataset was established.

Read-only probes and source paths are recorded in validation/MODULE_DATA_AVAILABILITY.json, ACADEMIC_MODE_FEASIBILITY.json, DEMO_APPLICABILITY_COUNTS.json and DEMO_DIMENSION_BANK_COVERAGE.json.

## Module assessment
{matrix}

## Two-mode implementation proposal
**Verified Data Mode** should retain the current default and existing sb_public_* views, confirmed-map view, source scopes and recommendation checks. Never fall back to synthetic, historical, conflicting or unreviewed data to fill empty verified panels. module_data.satisfaction currently returns[] because the schema has no eligible genuine customer-research fact adapter.

**Academic Demo Mode** should be a deliberate, clearly named display/data context approved for Stage3. Reuse sb_demo_responses/metrics/reviews and their DEMO ONLY/SYNTHETIC labels, rather than creating parallel tables or promoting them into operational evidence. Every affected chart, bank rank, feedback panel, score, explanation and export must retain a visible “Synthetic academic demonstration” label. The current Analytics synthetic option is an existing feature, not a newly activated global mode.

An explicit per-request/session mode selection can route to existing verified readers or separate demo readers. Validate allowed mode values; cache/filter results by mode and canonical bank IDs; do not mix provenance within one score. Keep the header/sidebar/navigation/layout intact. A minimal existing-content control plus card-level labels may be proposed later; none is implemented now.

Demo satisfaction summaries/rankings should be dynamically aggregated from stored metrics with dimension-specific sample counts, documented tie handling and missing values preserved.130 Existing responses have service/trust/loyalty measurements; digital has95.20 Prospective rows have no experience ratings and must not be treated as customer-experience data.35 Existing digital scores are missing. Bank coverage is49 for service/trust/loyalty and48 for digital. Small synthetic samples imply no claim of statistical or real-world bank ranking validity.

Bank/respondent filters exist for synthetic responses. There is no supported synthetic service/year relationship, and review sentiment has no respondent-type relation; keep explanatory unavailable states instead of inventing joins. Existing sentiment labels are demonstration data, not verified app-store/customer research. Do not invent text, coordinates or financial prices for real banks.

For demo recommendation illustrations, reuse existing configuration/math where appropriate through a **separate, explicitly demo-labeled input/result adapter**. Never manufacture VERIFIED measurement rows to trick the production evidence gate. Preserve the current verified engine and thresholds. Display provenance-aware explanations. Financial comparisons/scoring should still require supported real terms and compatible groups; published but undated prices can be shown separately with limitations, not silently scored. The six reviewable rates currently span savings and time deposits, so two banks do not imply a valid shared financial comparison group.

## Readiness conclusion
The academic data sources are available and the existing Analytics demo read path works. Dashboard/comparison/rankings/recommendation/profile demo integration remains proposed Stage3 work. The system is **not yet a fully populated end-to-end academic demonstration**. Authentication/preferences/saved records remain functional, while genuine research/financial/map panels retain their availability gates.

A real Nearby Banks map remains blocked by absent coordinates. No all-module readiness or fabricated satisfaction/financial release is claimed. Consolidate review and integration into the four-stage plan, rather than adding verification subphases.
""")
 md('PHASE_10A_VALIDATION_REPORT.md',f"""
# Phase10A Validation
**Final acceptance: PASS for preparation scope. No live release/mode activation.**

| Check group | Passed | Failed | Evidence |
| --- | --- | --- | --- |
| Existing integration suite | {p72['passed']} | 0 | validation/existing72/AUTOMATED_TEST_RESULTS.json |
| Relevant Phase10 checks | {p10['passed']} | 0 | validation/relevant_phase10/AUTOMATED_TEST_RESULTS.json |
| Phase10A acceptance/native graph | {tests['passed']} | 0 | validation/PHASE10A_TEST_RESULTS.json |
| Read-only demo feasibility | {demo['passed']} | 0 | validation/ACADEMIC_MODE_FEASIBILITY.json |
| Installed Excel read-only opens | 11 | 0 | validation/NATIVE_EXCEL_OPEN_RESULTS.json |

{total} automated assertions plus11 native Excel opens passed. There are zero final unresolved validation failures. Missing financial/branch/dimension evidence is still a data limitation, not converted to a passing verification claim.

## Coverage
All49 bank identities,18 priorities,34 current-operation research packages,49 dated PDIC matches,61 category cases and four classification corrections reconcile. Product IDs remain same-bank native identities; all54 previous correct packages are retained;56/59 selected packages satisfy the review evidence standard. Six complete rate packages have real staging parents;75 fee/balance disclosures retain their gaps.

The298 candidates have stable IDs and distinct record-level decisions. Actual reviewer identity/approval/date and validity fields are blank; statuses remain CORROBORATED and actual release/recommendation flags false. All13 recovered observations match source row, URL, summary and original file hash.

All98 source entries preserve byte/text hashes where archived;79 prior captures retain their original access timestamps. Nineteen new targets were attempted earlier; three remain inaccessible alternatives. No repeated web research was performed after the continuation direction. The previously archived BSP fees PDF was linked into the new source registry without another request.

Workbooks passed ZIP/XML/readback, sheet-count, literal-text/formula safety, filter/freeze, numeric/date/unit and editable blank approval-cell checks. All11 corresponding principal-sheet UTF-8 CSVs reconcile. Installed Excel opened every workbook with macros/external link updates disabled, read-only, without saving.

## Native MariaDB rehearsal
All writes were limited to random disposable schemas restored with the original user's protected checkpoint. The unchanged Phase9 importer recreated the known staging state. Candidate tests constructed two complete bank/profile/product/service graphs and six actual proposed rate terms with **explicitly fictional test approvals only**. They checked valid native views, duplicate PK rejection, same-bank/category/evidence FKs and financial-group exclusions, then removed only fixture-owned evidence/graphs and restored the exact pre-fixture record/schema fingerprints.

No undated fee was fabricated for a positive case. The real engine does not compare Maya savings against Tonik TD merely because both banks are present. Undated inputs remain excluded. All97 live/native FK relationships have zero orphans.

## Existing tests and execution-context notes
The72 assertions are unchanged; output paths are redirected into Phase10A. A first elevated attempt could not decrypt the original user's DPAPI checkpoint; rerunning under the original protected-user context succeeded. That context cannot read66 restricted Phase10 parser dependency files, so a separate fresh elevated **read-only actual hash receipt** verifies them, followed by the final independent full6,032-file preservation pass. No encryption scope, file ACL, credentials or earlier test source was modified.

The relevant179 Phase10 checks use the preserved old outputs. New result writes are redirected to Phase10A; Phase10 reports/archives remain unchanged. Those legacy checks still observe the original stored missing-file path, while the new recovery crosswalk locates its exact original elsewhere. This is not a retroactive rewrite of Phase10 results.

Preparatory corrections were limited to Phase10A outputs: standardized evidence enum versus pending-review text; attached the existing BSP fee-source archive to69 fee rows; refined explicit/legal aliases and ampersand normalization; fixed an escaped peso regex literal; retained missing synthetic metrics rather than assuming all150 complete. The initial completeness hypothesis/permission attempts are retained where recorded. Final assertions preserve the known55 incomplete metric rows as an explicit limitation, without imputation.

## Demo feasibility
Current stored labels are DEMO ONLY/SYNTHETIC; dynamic aggregates and a real bank filter work. Unsupported service/year filters return explanatory empties, verified satisfaction remains empty and unverified locations remain absent. Data has130 Existing and20 Prospective responses;35 Existing digital measurements and all20 Prospective experience measurements are missing. This limits per-dimension demo ranks and does not authorize filling missing values.

## Preservation and reproduction
Read-only live checks compare all46 objects to accepted Phase10 and the new baseline;8users,2preferences,2savedbanks,1savedcomparison,49identities and17categories remain unchanged. Full preservation includes6,032 pre-existing files, protected backups, the Phase10 ZIP and all earlier reports/datasets. Final file receipts/checksums are in validation/FINAL_PRESERVATION.json and ARTIFACT_CHECKSUMS.json.

Scripts run from New_Satisbank with python -B. build_dataset.py and build_workbooks.py regenerate only necessary Phase10A derivatives; validate_phase10a.py conducts isolated acceptance tests; assess_demo_readiness.py is SELECT-only; validate_excel.ps1 opens outputs read-only; build_reports.py and finalize.py produce reports/manifests. Do not recollect cached official sources or restamp access dates merely to reproduce the package. Nothing here activates a mode or begins another phase.
""")
 md('SIMPLIFIED_SYSTEM_COMPLETION_PLAN.md',"""
# Simplified System Completion Plan
**Proposal only. After Phase10A, use exactly these four major stages. No stage starts automatically.**

## Stage1 — Consolidated Review and Controlled Data Release
Combine necessary former10B/10C/11 tasks into one review/release effort. Use CONSOLIDATED_HUMAN_REVIEW.xlsx to review34 operating-bank packages, the supported product/service/rate dependencies,40 category proposals and four classification corrections. Keep missing fees/dates and uncertain categories pending instead of delaying useful supported records for100% completeness.

Obtain genuine record-specific decisions, reviewer identities and approved verification/validity horizons. Approve the Maya effective-date adjudication separately from unchanged amount/bonus evidence. Canonical operating-status updates are required by existing composite bank FKs and need explicit approval. Classification/category/status proposals are not already applied.

Prepare an exact manifest and proposed writer using existing staging/operational tables and public views. Avoid new tables or architecture. Verify fresh hashes/baseline, create a fresh protected pre-release backup and test an isolated restore. Rehearse native dependencies, atomic rollback, idempotence, preservation and exclusions. Request approval for the exact permanent changes before live release. Apply only approved scopes under lock/write protection; stop on differences. Preserve all existing users, preferences, saves, identities, raw/historical records, backups and audit history.

Deliver one release summary with before/after counts and rollback instructions. No separate round of research subphases is proposed.

## Stage2 — Remaining Dataset Integration
Inventory and reuse existing sources rather than regenerate data:
- Bank master/scope: existing49identities,17categories,48localities plus approved corrections.
- Branches/locations: existing207candidates; genuine coordinates/current-branch evidence are absent and must remain pending. Do not create sample coordinates for real banks.
- Customer satisfaction/reviews/sentiment: reuse150synthetic responses,150metrics and130reviews in separate DEMO ONLY tables. Preserve quarantined “Real” worksheets/CSVs outside genuine results.
- BSP secondary data: integrate the10 available observations only with correct geography/year/indicator/source scope. They do not establish bank-level customer satisfaction.
- Services/products: use Stage1-approved public graphs; keep unverified published financial disclosures explicitly labeled outside verified scoring.
- Bank Safety Insights: source-backed identity/regulatory/PDIC facts and limitations, not invented safety/trust/solvency scores.

Use existing architecture; propose a migration only if a demonstrated need cannot be met safely. Keep missingness, non-applicable dimensions and provenance explicit.

## Stage3 — System Functionality Completion
Implement the separately approved two-mode proposal in SYSTEM_MODULE_READINESS_REPORT.md using existing Flask/data readers and the current UI. Retain header, sidebar, navigation, White Neumorphism cards, palette, layouts, auth/profile/onboarding and saved-record ownership.

Verified Data Mode keeps current public-view/source/recommendation gates. Academic Demo Mode uses separate synthetic readers and prominent labels on each chart, rating, rank, feedback summary, explanation and export. Do not mark synthetic measurements VERIFIED or mix them into real research results.

Populate Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Saved Banks, Profile and How It Works dynamically from the appropriate database sources; no hardcoded banking results in HTML. Reuse existing formula/configuration math for explicitly separated demo illustrations without bypassing verified evidence gates or changing thresholds.

Compute demo aggregates from eligible existing synthetic dimensions with per-dimension n and explicit missing values. Keep unsupported service/year/review-respondent filters unavailable. Official published real-bank prices remain source/date labeled; only compatible, approved financial terms may be scored. A real Nearby Banks map/distance remains unavailable until genuine coordinates are supplied. Explain limitations in the existing interface rather than redesigning it.

## Stage4 — Final Testing and Documentation
Perform essential end-to-end flows, account ownership/CSRF, stored preferences/save synchronization, database integrity and rollback checks. Test both data modes, mode labels, provenance in exports, no synthetic leakage into verified results and no unsupported financial comparisons. Test existing responsive screens and supported browsers after approved Stage3 changes.

Prepare a local startup guide, academic demonstration walkthrough, source/data dictionary, known-limitations notes and final test report. Demonstrate meaningful available results, while clearly distinguishing simulated satisfaction/rankings from official banking facts and unavailable branch locations. Do not claim a production advisory or genuine customer-research system.

**Current status:** Phase10A review package complete; none of these four stages has been executed or activated. Await explicit approval for consolidated release and system integration.
""")
 md('PHASE_10B_PROPOSED_RESOLUTION_PLAN.md',"""
# Proposed Resolution — Retained Required Filename
**Proposal only. This document does not initiate Phase10B.**

The continuation request supersedes the former multi-subphase roadmap. Use SIMPLIFIED_SYSTEM_COMPLETION_PLAN.md as the controlling proposal, with exactly four remaining stages:
1. Consolidated Review and Controlled Data Release (necessary former10B/10C/11 work combined).
2. Remaining Dataset Integration.
3. System Functionality Completion.
4. Final Testing and Documentation.

Stage1 reviews40 mappings/four classifications and complete evidence dependencies, obtains genuine approvals and rehearses a minimal existing-schema release before requesting permission for permanent writes. Missing25 rate packages,75 date-incomplete fee packages,21 uncertain categories and unsupported bank/local-branch evidence remain documented rather than forcing completeness.

No additional architecture or research phase, live migration, automatic evidence promotion, global demo-mode activation or UI redesign is proposed or executed. The two-mode assessment and current dataset/module limitations are in SYSTEM_MODULE_READINESS_REPORT.md. Keep Phase9/10 history intact.
""")
 names=['PHASE_10A_BANK_VERIFICATION_REPORT.md','PRIORITY_BANK_VERIFICATION.xlsx','BANK_OPERATING_STATUS_REVIEW.xlsx','BANK_CLASSIFICATION_CORRECTIONS.xlsx','PRODUCT_CATEGORY_MAPPING_REVIEW.xlsx','MINIMUM_VIABLE_PRODUCT_DATASET.xlsx','ESSENTIAL_INTEREST_RATES.xlsx','ESSENTIAL_FEES_AND_BALANCES.xlsx','OPERATIONAL_BANK_CANDIDATES.xlsx','OPERATIONAL_RELEASE_CANDIDATES.xlsx','CONSOLIDATED_HUMAN_REVIEW.xlsx','LEGACY_EVIDENCE_RECOVERY_REPORT.md','UPDATED_COMPLETENESS_REPORT.xlsx','SYSTEM_MODULE_READINESS_REPORT.md','PHASE_10A_VALIDATION_REPORT.md','PHASE_10B_PROPOSED_RESOLUTION_PLAN.md','ARTIFACT_CHECKSUMS.json']
 md('README.md',"""
# Phase10A Review Package
Start with PHASE_10A_BANK_VERIFICATION_REPORT.md. Review individual decisions in CONSOLIDATED_HUMAN_REVIEW.xlsx. Source evidence/recovery, clean datasets,11 corresponding principal-sheet CSVs and validation results are included.

All17 original deliverables are listed below; SIMPLIFIED_SYSTEM_COMPLETION_PLAN.md is the additional continuation deliverable. Conditional evidence/dependency counts are not actual approvals. Neither an application mode nor a controlled live release has started.
"""+'\n\n'+'\n'.join('- '+n for n in names)+"""
 
Use only the four proposed remaining stages in SIMPLIFIED_SYSTEM_COMPLETION_PLAN.md. Previous phase reports are preserved. Await explicit user review/approval.
""")
 write(OUT/'validation/REQUIRED_DELIVERABLES.json',{'Original17':names,'ContinuationExtra':['SIMPLIFIED_SYSTEM_COMPLETION_PLAN.md'],'AutomatedAssertions':total,'NativeExcelReadOnlyOpens':11})
 print(json.dumps({'OriginalDeliverables':17,'ContinuationExtra':1,'TestsPassed':total,'ModesActivated':False,'LiveWrites':False}))
if __name__=='__main__':main()
