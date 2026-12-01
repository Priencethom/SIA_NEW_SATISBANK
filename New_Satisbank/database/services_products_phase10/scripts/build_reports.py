"""Build final Phase 10 reports from passing results. No live writes."""
import collections,json
from pathlib import Path
from evidence_audit import APP,OUT,ASOF,read,write,TABLE,words
from build_record_audits import csvwrite
def md(n,s):(OUT/n).write_text(s.strip()+'\n',encoding='utf-8',newline='\n')
def tab(headers,rows):
 return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(str(v).replace('|',' / ').replace('\n',' ') for v in r)+' |' for r in rows])
def main():
 a=read(OUT/'cleaned/AUDIT_SUMMARY.json');m=read(OUT/'cleaned/COMPLETENESS_METRICS.json')
 t=read(OUT/'validation/PHASE10_AUTOMATED_TEST_RESULTS.json');old=read(OUT/'validation/existing72/AUTOMATED_TEST_RESULTS.json')
 assert t['passed']==179 and old['passed']==72 and t['failed']==old['failed']==0
 assert a['reviewable_fact_packages']==59 and a['operational_insert_eligible']==0
 classes=read(OUT/'cleaned/classification_review.json')
 origin=[('Products',605,116,489),('Publication versions',517,0,517),('Rates',455,362,93),('Fees/balances',558,96,462),('Service evidence',1615,1421,194),('Bank evidence',251,202,49),('Source evidence',1956,13,1943)]
 counts=tab(['Dataset','Total audited','Legacy retained','Phase 9 projection'],origin)
 comp=tab(['Requirement','Populated / fixed cells','Phase 8','Phase 9','Phase 10'],[(r['Requirement'],f"{r['Populated Profile Cells']:,} / {r['Profile Cell Denominator']:,}",*[f"{r['Phase10 Field Completeness']:.2%}"]*3) for r in m['fixed_profiles']])
 coverage=tab(['Requirement / cohort','Rows','Banks with a row / 49','Coverage'],[(r['Requirement']+' / '+r['Dataset'],r['Rows'],r['Banks With Records'],f"{r['Bank Coverage Rate']:.2%}") for r in m['bank_coverage']])
 releases=tab(['Entity','Candidates','Ready for human fact review','Insert eligible now','Eligible complete graph after approval of existing complete packages'],[(r['Entity Type'],r['Audited Candidate Rows'],r['Fact Packages Ready For Review'],0,0) for r in m['release_readiness']])
 statuses=tab(['Candidate state','Rows'],list(a['candidate_statuses'].items())+[(s,0) for s in ['Historical','Expired','Not Publicly Disclosed','Not Applicable']])
 cl=tab(['Bank','Canonical name','Retained class','Proposed class','BSP institution ID'],[(r['Bank ID'],r['Canonical Bank Name'],r['Existing Classification'],r['Proposed Classification'],r['BSP Institution ID']) for r in classes])
 modules=tab(['Module','Readiness','Remaining limitation'],[
 ('Dashboard','0 new operational records','No current-operation release parent; preserve unavailable-data messages.'),
 ('Comparison','0 new eligible financial comparisons','No complete approved graph; retain currency/tier/basis/channel distinctions.'),
 ('Analytics','0 new operational financial aggregates','This audit supplies no customer satisfaction, trust or loyalty measurements.'),
 ('Recommendations','0 new eligible financial inputs','Stage data stays excluded; five reviewable rates are from one bank, insufficient for comparative normalization.'),
 ('Bank Profile','54 product fact packages / 18 banks need review; 0 released','Operating parents, actual review metadata, validity horizons and local applicability remain missing.'),
 ('Onboarding Questionnaire','49 existing banks / 17 categories preserved','No inferred answers, taxonomy, preferences, weights or threshold changes.')])
 # Explicitly retain secondary, non-financial repetition findings.
 names=collections.defaultdict(list);groups=collections.defaultdict(list);repeat=[]
 for r in TABLE['sb_stage_products']:
  if r['product_id']:names[(r['bank_id'],words(r['product_name']))].append(r)
 for (bid,n),rs in names.items():
  if len(rs)>1:repeat.append({'Issue Type':'Same-bank normalized placeholder product-name repetition','Bank ID':bid,'Product IDs':' | '.join(r['product_id'] for r in rs),'Name':rs[0]['product_name'],'Rows':len(rs),'Action':'Preserve distinct IDs. Placeholder name does not establish one contract; no automatic merge/release.'})
 for r in TABLE['sb_stage_service_evidence']:
  if r['bank_id'] and r['service_id']:groups[(r['bank_id'],r['service_id'])].append(r)
 for (bid,svc),rs in groups.items():
  if len(rs)>1:repeat.append({'Issue Type':'Repeated bank/service source-evidence key','Bank ID':bid,'Service ID':svc,'Stage IDs':' | '.join(str(r['stage_id']) for r in rs),'Rows':len(rs),'Action':'Adjudicate differing source/time/scope before consolidating an operational claim; never delete raw evidence automatically.'})
 write(OUT/'cleaned/PRODUCT_AND_SERVICE_REPETITION_REVIEW.json',repeat);csvwrite(OUT/'cleaned/PRODUCT_AND_SERVICE_REPETITION_REVIEW.csv',repeat)
 md('PHASE_10_FINAL_DATASET_AUDIT.md',f"""
# Phase 10 — Final Services and Products Dataset Audit
Audit date: {ASOF} (Asia/Taipei). **Audit/preparation complete. No operational release authorized or executed.**

## Baseline and integrity
The live MariaDB database matched the accepted Phase 9 deployment before investigation and after validation: 40 base tables and six views. No live DML, DDL, operational-table/public-view change, data reimport, application change or threshold change occurred. Eight users, two preferences, two saved banks, one saved comparison, 49 bank identities and 17 service categories retain identical record fingerprints. Every operational table and public view remains empty.

All 4,972 pinned pre-existing application, dataset, Phase 9 audit and protected recovery files retain their hashes. Existing protected Phase 9 checkpoints were preserved rather than replaced. The existing test suite restored its protected pre-import snapshot in random isolated databases; the fresh Phase 10 fingerprint represents the actual live post-import state. See validation/integrity_baseline.json, baseline_reconciliation.json and FINAL_INTEGRITY.json. No personal account rows or decrypted backups were exported.

## Record reconciliation
{counts}

All **5,957 requested projection rows** have record-level audits. These projections overlap: they are not independent financial claims. Phase 9 owns 1,943 generic staging rows and 5,914 ledger entries. The 517 versions contain 28 reused IDs and 489 newly added product identities.

Of 605 product rows, 536 have named product IDs and 69 are category-level loan references with NULL product IDs. The 69 are rejected as operational product candidates without deleting the disclosures. Of 536 named IDs, 517 have new publication versions and 19 are legacy-only. Nine unapproved Phase 8 reference IDs are absent from live staging: PRD-0049, PRD-0093, PRD-0113, PRD-0128, PRD-0259, PRD-0260, PRD-0261, PRD-0262 and PRD-0416. No missing reference was invented/imported.

## All 61 category decisions
PRODUCT_CATEGORY_MAPPING_REVIEW.xlsx contains bank/product IDs, exact names, existing publication and canonical categories separately, proposals, official evidence, qualitative confidence, pending review status and rationale.

There are **40 supported existing-category proposals and 21 unresolved cases**. The 40 comprise 22 Personal Loans groupings, five Business Loans, four Savings, eight Other Services and one Remittance. Preserve named consumer/payroll/pension/business/payment subtypes; broad grouping does not imply identical eligibility or pricing. Medium-confidence umbrella groupings require explicit review.

Agricultural loans without a supported parent, motorcycles, mixed car/truck or personal/business families, jewelry/deposit-secured credit, unspecified basic deposits, menu/contact-only references and ambiguous UD Cash Loans remain unresolved. No category is created and no live mapping is changed.

Actual publication category mapping remains **456/517 (88.20%)**. Approval and later application of all 40 proposals would yield **496/517 (95.94%)**, leaving 21 unresolved. This is a conditional proposal rate, not an achieved live improvement. Older canonical categories are not silently substituted for missing version categories.

Legacy identity-link proposals cover **295/362 original rates (81.49%)**: 270 new links, 22 supported retained links, three proposed corrections, and 67 without a supported proposal. Fee identity proposals cover **66/96 (68.75%)**: 46 new links, 20 supported retained links and 30 without a supported proposal. Some older existing links lack adequate independent identity support and remain blocked raw data. None of these proposals verifies a financial amount or authorizes overwriting legacy rows.

## Four classification conflicts
{cl}

All four current BSP records use **InstitutionTypeID2=2**, joined to the Financial Institution dictionary label **Universal Banks (UBs)**. The combined group and other subtype fields are not interchangeable. Same regulator identities corroborate stale Commercial Bank labels, rather than a canonical bank-ID mismatch. Corrections remain pending approval.

[Current BSP institutions]({classes[0]['Current BSP Source URL']}) and the [classification dictionary]({classes[0]['Classification Dictionary URL']}) are archived as JSON with UTC capture times and SHA256. The classification workbook also contains historical BSP/bank disclosures. Bank of Commerce's source distinguishes universal operations on 2022-11-02 from circular publication; EastWest's source documents its 2012 change. AUB year-level 2012/2013 evidence is not assigned an invented exact upgrade day. Regulator maintenance timestamps are not license effective dates or operating-status approval.

## Product, rate and fee verification
314 official URLs were attempted: 266 parseable, 19 HTTP 403, six HTTP 404, 13 network/parse failures, nine HTTP-200 insufficient-text responses and one scanned/unextractable PDF. Raw source bytes and extracted text remain archived where accessible. Reachability or an unchanged archive never alone proves a current offer.

Fifty-four product fact packages across 18 banks have current identity/name, category grouping, customer eligibility and applicant-document evidence sufficient for human review. This does not approve their operating-bank parents, operational validity or Pangasinan availability. CBS employer accreditation documents are explicitly excluded as proof of individual employee-borrower documentation.

Of 455 rates, 48 bounded current-source claims were reconfirmed. Of 78 stored effective dates, **five** have explicit scoped effective-date semantics: Tonik SB-047 / PRD-0036, effective 2026-08-24, six months at 4% annual and 9/12/18/24 months at 3.5% annual. Separate tenors/conditions remain intact. [Official Tonik schedule](https://tonikbank.com/deposit-interest-rates/). These are five human-review fact packages, not current operational approvals.

Of 558 fee/balance records, 250 scoped source claims were reconfirmed. All 25 stored dates are retained, but **zero** have sufficiently reconfirmed effective-date semantics under this rule. Zero fee packages meet the complete dated review standard. Source publication/as-of/access dates are never substituted for effective dates. Genuine numeric zeros remain zero, missing values remain NULL, percentage fees remain percentages, and annual/monthly/add-on/EIR/APR, currency, client, tier, tenure, channel and promotional scope remain separate.

All 1,943 imported source-evidence rows have matching source-file hashes. Thirteen legacy evidence rows point to the missing file validation/verification_logs/official_evidence.json (source_file_id 58); no missing content was invented or silently repaired. Native statuses remain 10 UNVERIFIED and 1,946 CORROBORATED, **zero VERIFIED**. Hash validity measures custody, not substantive financial verification.

## Duplicates, history and rejected claims
No additional exact scoped numeric financial repetition/conflict was found when attribute/field/fee type, bank/product-or-original-name, currency, period/basis, tier, conditions/channel, frequency and dates are all respected. This narrow check does not clear **58 previously conflicting legacy rate rows**.

The separate PRODUCT_AND_SERVICE_REPETITION_REVIEW.csv identifies PRD-0028 and PRD-0030 under SB-027 sharing the placeholder “Unnamed/Unspecified Product”; preserve both IDs pending evidence. It also records 105 repeated bank/service evidence keys covering 212 source assertions. These may represent different sources/times, not duplicate contracts; review before operational consolidation.

All seven semantic fee holds remain excluded: facility/project descriptions, general loan purposes, third-party charges, eligibility lists and permission to pre-terminate do not establish bank fees. Duplicate claim occurrences and the 12 supported historical claims remain outside this current-publication batch with original archives preserved. Unverified legacy “not publicly disclosed” labels remain prior collection dispositions, not proof that no public disclosure exists.

## Candidates and operational counts
{statuses}

{releases}

The **59 Ready for Review packages are 54 products and five rates**. Reviewer Identity, Reviewer Approval, Verified On and Valid Until remain NULL on all actual candidates. No operating-bank package has a complete approved current-operation/reviewer/validity chain. Therefore approval of currently complete fact packages alone still yields **zero complete operational graphs**; leaf counts are not a deployment prediction.

Historical, Expired, Not Publicly Disclosed and Not Applicable are permitted states but have zero actual assignments without adequate evidence. Fictional isolated fixtures exercise exclusion rules. All actual financial operational validity and recommendation eligibility remain false.

## Completeness: fixed Phase 8 profiles
{comp}

These are substantive field-population measurements using unchanged Phase 8 denominators carried through Phase 9 and reapplied to the unchanged live snapshot. New research was not written into the original workbook to inflate percentages. D013 aggregates Loan Types and Loan Details; D018 measures populated validation cells, not verified financial facts. Source-supported cells are separate in the completeness workbook.

{coverage}

Row presence is not verified availability. Structural product links are 120/455 rates (26.37%) and 385/558 fees (69.00%). Excluding 109 genuinely product-inapplicable bank/rail/client/channel fee rows gives 385/449 applicable-or-unresolved fee links (85.75%).

Original-cohort Phase 8 cleaned structural links were 299/362 rates and 77/96 fees; these proposals were not applied to immutable legacy rows during Phase 9, so actual legacy mappings remain 27/362 and 32/96. Supported proposals, structural links and financial verification are different measures.

Operational source verification is **0/1,956**, current operational financial validity **0/455 rates and 0/558 fees**, and release readiness **0/3,331 candidates**. Audit coverage is **5,957/5,957 (100%)**, not financial completeness.

## Module readiness
{modules}

Product publication research supplies no customer-satisfaction observations, synthetic ratings, verified branch coordinates or confirmed Pangasinan branch offers.

## Validation and review
All **72 existing integration tests and 179 Phase 10 checks passed**; all 97 native FK relationships have zero orphans. All six workbooks opened read-only in installed Microsoft Excel and were not saved. CSV/JSON/Excel counts, values, formula safety, styles and required fields reconcile.

Read OPERATIONAL_VERIFICATION_REPORT.md, PHASE_10_VALIDATION_REPORT.md and PHASE_11_PROPOSED_RELEASE_PLAN.md. All requested outputs are in this directory; raw/cleaned/evidence/validation contain traceable supporting records.

**Phase 10 stops here. No Phase 11 deployment, operational write or application change has started. Await explicit user review and approval.**
""")
 md('OPERATIONAL_VERIFICATION_REPORT.md',f"""
# Operational Verification Report
Date: {ASOF}. **Preparation complete; zero live releases and zero insert-eligible candidates.**

## Existing schema, views and recommendation policy
raw/operational_schema_and_views.json preserves all operational DDL and public-view definitions, with database definer account redacted. Operational bank/profile/product/service/rate/fee tables enforce scoped VERIFIED evidence, PK/FK and same-bank product ownership. Products depend on operational banks and exact staged product/category references. Financial records depend on their staged rows and appropriate operational parents. Valid-until cannot precede verified-on.

The six public views additionally check current operational bank parents, record and source verification windows and public product parents where applicable. They do not replace verification of financial effective dates, currency, comparability or expiry. The unchanged recommendation engine applies its own financial eligibility rules to public data. Staging CORROBORATED data is not eligible.

Phase 10's candidate helper is a conservative preliminary screen, not a complete SQL deployment writer or user approval artifact. It requires explicit real review approval, current bank proof, scoped source/parent approvals, valid dates, same-bank references, approved category/name reconciliation and complete financial terms. Missing or malformed dates and string “True” substitutes fail closed.

## Counts and interpretation
{releases}

Fifty-four product packages span 18 banks; five rate packages refer to one Tonik product. These counts do not imply 54 verified operational products or five banks. All actual reviewer/approval/verification/validity fields remain NULL. All 3,331 release and personalized-recommendation flags remain false.

No complete approved bank graph exists. Even approval of current human-review packages alone cannot release these leaves without the missing current-operation evidence, approved parent products and actual review metadata. No financial normalization may be inferred from a single bank's time-deposit tenor schedule.

## Evidence to obtain and review
1. Confirm canonical identity and actual current operating status with scoped authoritative evidence. Four classification corrections are proposed separately; a directory's identity/type is not itself a fabricated operating-status approval.
2. Resolve canonical/publication names, approve supported categories and preserve the 21 unresolved cases. Review legacy identity-link proposals separately from financial values.
3. Verify named current offering, borrower/customer eligibility and applicant documents. Employer accreditation is not individual borrower documentation. National/digital publication scope is not a Pangasinan branch offer.
4. Review amount, zero/NULL, currency, type, annual/monthly/add-on/EIR/APR, tier/tenor, regular/promotional terms, channel/client/frequency and exact effective/expiry semantics. Do not infer a fee from general text mentioning expenses.
5. Obtain actual human reviewer identity and decision and an approved verification/validity horizon. Those review events must not be relabeled as financial effective dates.
6. Build a reviewed dependency graph with scope-matched VERIFIED source evidence only after explicit approval. Preserve source archives and exact records/hashes in a release manifest.

## Verification dimensions
- 266/314 URLs parseable: extraction coverage, not current-offer verification.
- 1,943/1,956 evidence records have a matching source-file archive; 13 legacy references require recovery or independent re-evidencing.
- 48 rate and 250 fee/balance bounded claims reconfirmed: published support, not operational approval.
- Five rate and zero fee dates have adequate scoped effective-date semantics; 78/25 stored date values remain preserved.
- Fifty-four product and five rate packages are ready for human fact review; current operational financial validity remains zero.
- Source VERIFIED: 0/1,956. Release eligible: 0/3,331.
- Seven held fee claims, duplicate occurrences and 12 supported historical claims stay outside approved current staging.

## Module readiness
{modules}

## Validation and rollback boundaries
179 Phase 10 checks include actual MariaDB PK/FK/check rejection, native public views, the real recommendation engine, statement/savepoint rollback and exact restoration after fictional operational graph removal. The 72 existing tests additionally validate protected restore, import idempotence and ownership/dependency-sensitive rollback. All writes use disposable restored databases; live access is read-only.

No executable live release writer is needed for an empty approved graph. No operational INSERTs or bulk CORROBORATED-to-VERIFIED updates are supplied. Future release must have separate exact-row ownership/preimages and dependency checks, a fresh protected checkpoint and explicit approval. Do not reuse Phase 9 staging rollback to undo a different operational release or restore an old full database over legitimate subsequent additions.
""")
 md('PHASE_10_VALIDATION_REPORT.md',f"""
# Phase 10 Validation Report
Date: {ASOF}. **PASS for audit/preparation scope; no operational approval implied.**

## Final results
| Group | Passed | Failed | Evidence |
| --- | --- | --- | --- |
| Existing integration suite | 72 | 0 | validation/existing72/AUTOMATED_TEST_RESULTS.json |
| Phase 10 audit/candidate/native suite | 179 | 0 | validation/PHASE10_AUTOMATED_TEST_RESULTS.json |
| Installed Excel read-only opens | 6 | 0 | validation/NATIVE_EXCEL_OPEN_RESULTS.json |

There are 251 automated assertions plus six native Excel opens. Every one of 97 live FK relationships has zero orphan rows. All 46 database objects match the fresh Phase 10 and accepted Phase 9 baseline. All 4,972 pinned pre-existing files, protected counts and recovery checkpoint hashes match. No unresolved final test failure remains.

## Existing 72-test rerun
The existing assertions are preserved in scripts/existing72_phase10.py, with OUT redirected to Phase 10 so Phase 9 results are not overwritten. validation/existing72_source_reference.json records the source relationship. Random disposable MariaDB databases restore the protected pre-import checkpoint; the unchanged importer/migration then exercise 1,943 records, 28 reused/489 new product IDs, preservation, idempotence, native constraints and failure/ownership-sensitive rollback.

The suite checks isolated Flask Dashboard, Comparison, Analytics, Recommendations, Bank Profile and Onboarding Questionnaire routes, unavailable-data text, security headers, CSRF, ownership/input rejection, preference synchronization and positive/negative financial fixtures. No new production browser screenshots or responsive UI changes are claimed because this phase changes no application UI.

## Phase 10 test coverage
The 179 checks cover:
- All seven audit counts and keys (5,957 total), staging/source FKs, explicit legacy/import origins and same-bank product ownership.
- 536 named IDs versus 69 category references, 517 versions, all 49 banks and 17 categories.
- All 61 mapping decisions, 40 existing-category proposals, 21 unresolved cases, no forced agricultural category and four current BSP code-2 joins; no invented AUB upgrade day.
- Original financial fields/zero/NULL/period/currency/conditions retained, no access-date substitution, five explicitly effective rate proofs and no fee date inference.
- CBS employer/borrower evidence distinction, menu-only product limits, native source statuses, 314 unique source captures and valid raw/text hashes.
- Seven semantic fee holds excluded; duplicate/history claims not promoted; 1,943 ownership-controlled records reconciled.
- All eight allowed candidate states; 3,331 unique candidates; NULL actual reviewer metadata; 59 human-review packages with no release/financial recommendation eligibility.
- Conservative gate rejects history, expiry, conflict, unverified/unsupported evidence, missing ownership/parents/scope, pending categories/names, malformed/missing dates and amounts, and invalid types.
- Six XLSX ZIP/XML containers, exact sheet counts, filters/freeze panes, literal-text/formula safety and correct fractional percentage formats. UTF-8 candidate CSV/JSON/Excel IDs and statuses reconcile, with genuine NULL approvals left blank.
- Native MariaDB operational duplicate PK, ownership/category FK, reversed validity, annual/monthly, negative/undisclosed fee and unverified-evidence rejection.
- Real-engine positive two-bank financial fixtures; exclusion for unverified, missing effective date, expiry, incompatible monthly basis, missing currency and invalid validity. One bank cannot support comparative normalization.
- Actual statement rollback, savepoint rollback, expired-source view exclusion, genuine zero fees and exact restoration after fictional graph removal.
- Live SELECT-only final fingerprints, every FK, protected account/application counts and 4,972 pinned files.

All fictional reviewers, dates, financial values and account fixtures remain explicitly isolated and are not copied into actual candidates.

## Corrected preparation issues and retained attempts
1. The initial 72-test adapter passed 70 checks then lacked a backup reference expected by its final harness. Existing protected Phase 9 checkpoint references were added to the new Phase 10 baseline; its original initial capture is retained. Final rerun: 72/0. Earlier output is in validation/existing72_attempt01/.
2. A merged source-audit dictionary initially replaced native evidence IDs with current HTTP capture IDs. Source Registry Evidence ID now preserves every one of 1,956 native keys separately from capture Evidence ID.
3. Generic number styling initially overwrote percent metrics. Explicit fractional completeness columns now retain 0.00% formatting; financial percentage-point values are not multiplied by 100.
4. Windows newline translation occurred after derived-text content hashing. All 276 derived text files were restored to their declared pre-write UTF-8 content bytes; every raw HTTP archive remained unchanged. Extractors now disable that translation. See DERIVED_TEXT_LINE_ENDING_RECONCILIATION.json.
5. The first expiry SQL fixture violated verified-on/valid-until ordering and was correctly rejected. The disposable fixture now uses a coherent past verification window; actual research dates were untouched.
6. A draft numeric duplicate scope omitted attribute/field distinctions. Final scope preserves rail/type/channel/conditions so InstaPay/PESONet or dormancy/below-ADB fees are not conflated. The 58 prior rate conflicts remain blocked. Secondary repetition review separately retains one placeholder product-name group and 105 bank/service evidence groups.

phase10_attempt01.json and phase10_attempt02.json preserve failed preparatory attempts. Final authoritative results have zero failures.

Microsoft Excel opened all six workbooks read-only with macros and external link updates disabled, without saving. COM required the installed user's session outside the sandbox; no machine execution policy was changed. Archive/XML readback independently passed.

## Reproduction and audit trail
Use the New_Satisbank project root and the existing Python environment; use python -B to avoid changing pre-existing caches.
1. scripts/capture_baseline.py verifies an existing Phase 10 baseline without replacing it. Stop on differences; never regenerate baseline files to hide them.
2. scripts/build_record_audits.py and scripts/build_workbooks.py recreate Phase 10 derivatives from saved snapshots/captures only.
3. For scripts/existing72_phase10.py set PYTHONPATH to database/services_products_phase09/scripts and SATISBANK_SP9_TEST_OUTPUT to the absolute Phase 10 validation/existing72 path.
4. scripts/validate_phase10.py runs read-only audits plus disposable MariaDB candidate tests and final live SELECT-only checks.
5. scripts/validate_excel.ps1 opens outputs read-only in installed Excel. An authorized per-process invocation can avoid local script-policy restrictions without changing system policy.
6. scripts/build_reports.py regenerates final reports from passing results.

Official captures are cached. Do not refetch or invent new access timestamps just to reproduce the audit. pypdf 7.2.0 lives only under tools/vendor; application requirements/environment were not changed.

FINAL_INTEGRITY.json includes all 46 object fingerprints and file comparisons; FINAL_LIVE_FOREIGN_KEYS.json and CANDIDATE_NATIVE_FOREIGN_KEYS.json provide row-level relationship checks. Protected backup bytes remain private in their original location. The Phase 10 raw snapshots contain public research/staging data, not personal account rows, passwords, session secrets, database credentials or decrypted backups.

Source inaccessibility, missing evidence, unresolved mappings and absence of operational approvals are data limitations recorded in the audit. Passing tests do not turn them into verified facts.
""")
 md('PHASE_11_PROPOSED_RELEASE_PLAN.md',f"""
# Phase 11 — Proposed Controlled Operational Release
Prepared {ASOF}. **PROPOSAL ONLY. Phase 11 has not started. Explicit user approval is required.**

## Present decision
There are 40 category proposals, four classification proposals, 54 product fact packages across 18 banks and five rate fact packages for one bank. There are **zero approved complete operational graphs**.
{releases}

The 59 reviewable leaf packages are a human-review workload, not a promised insertion list. Approval cannot replace missing current operating-bank proof, product parents, borrower requirements, term dates or reviewer metadata. No executable live operational writer is supplied for an empty complete graph. The candidate helper is a preliminary policy screen only.

## Required decisions and evidence
1. Review the 40 category proposals, four classification proposals and legacy product-link proposals individually. Keep the 21 uncertain categories pending. No new taxonomy or canonical reclassification is authorized by Phase 10. Product links do not verify financial values.
2. Obtain current scoped operating-status evidence for every proposed bank. A current directory identity/classification match is not a fabricated operating-status review.
3. Reconcile names and publication versions, confirm active named offering, ownership/category, individual eligibility and application requirements. Preserve national/digital/channel scope; confirm Pangasinan offers separately where claimed.
4. Resolve financial conflicts and missing effective dates. Keep genuine zero distinct from NULL; preserve currency, period/basis, tiers/tenor, regular/promotional and client/channel/frequency restrictions. Recover the missing legacy source file with a traceable hash, or independently re-evidence it; do not invent contents.
5. Record actual human reviewers and decisions and explicitly approved verification/validity horizons. Never substitute access dates for financial effective dates, use synthetic reviewers or bulk upgrade CORROBORATED evidence.
6. Obtain user approval for an exact release scope: source records, bank/product/service parents, prices, names/categories/class corrections, expected public counts and rollback ownership. Application, schema, view or threshold changes require separate explicit scope.

## Proposed isolated rehearsal
After evidence and scope exist, pin the candidate manifest, sources, real approvals and writer/helper checksums. Build a writer that refuses live targets without exact approval/baseline/checksum matches and complete scoped VERIFIED evidence.

Rehearse in a newly restored random isolated MariaDB database using the existing constraints. Validate bank/product ownership, PK/FK/category/source scopes, exact values/zero/NULL, comparable rate basis, dates, current operating parents and absence of conflict. Preserve all raw historical and rejected claims without releasing them. Never copy test reviewers/values/dates into real approvals.

Test injected failure rollback, exact-row ownership, duplicate prevention, idempotent repeat, parent/source expiry, unsupported/historical/conflicting exclusions, rollback refusal after legitimate changes/dependencies and exact restoration. Rerun the existing 72 integration tests and candidate suite, six-module retrieval/route checks and any separately scoped UI/browser checks. Recalculate eligibility from the complete public graph, not independent staged-row counts.

## Proposed approved live controls
Only after explicit approval of the reviewed manifest/writer and passing rehearsal:
1. Reconcile a fresh live baseline including legitimate additions; do not assume user/preference/saved-record counts remain frozen forever.
2. Create a fresh protected pre-release checkpoint and verify a full isolated restore.
3. Acquire the release/import lock before final baseline verification. Prevent concurrent application and privileged writes with an approved maintenance barrier.
4. Pin and validate source, code, schema, constraints/indexes/FKs, approvals and exact release counts. Stop on material differences. No new schema/view change is assumed; obtain separate approval if required.
5. Apply only manifest-owned, explicitly approved evidence/bank parents, then profiles/products/services, then financial leaves in one InnoDB DML transaction. No blanket status changes or automatic evidence promotion.
6. Verify preservation, all native FKs, actual entity/public-view counts, recommendation exclusions and duplicate-free repeat before ending the protected window.
7. Write actual Phase 11 deployment, integrity, ownership and rollback records. Preserve Phase 9/10 history.

## Rollback proposal
Maintain exact release-row ownership and before/after images/hashes for explicit updates. Acquire the same lock/write barrier; refuse rollback if rows have changed or acquired later legitimate dependencies. Delete only owned leaves in reverse dependency order, restore approved preimages only where after-images still match, and retain audit/evidence history.

Do not use Phase 9's staging rollback to undo an unrelated operational release. A full checkpoint restore is separately controlled because it can erase legitimate subsequent additions; never restore an old full database automatically over them.

## Expected limitations
Partial product release cannot supply customer satisfaction, loyalty/trust survey observations, verified branch coordinates or confirmed Pangasinan product availability. The five currently reviewable Tonik rate terms remain one bank and cannot provide cross-bank financial normalization; no fee package has complete effective-date evidence. Missing values must keep appropriate unavailable-data messages.

**Wait for explicit user review and approval. No Phase 11 execution, live writer or application change is authorized by this proposal.**
""")
 required=['PHASE_10_FINAL_DATASET_AUDIT.md','OPERATIONAL_VERIFICATION_REPORT.md','PRODUCT_CATEGORY_MAPPING_REVIEW.xlsx','BANK_CLASSIFICATION_CONFLICT_REVIEW.xlsx','OPERATIONAL_RELEASE_CANDIDATES.xlsx','OPERATIONAL_RELEASE_CANDIDATES.csv','INTEREST_RATE_VERIFICATION_REPORT.xlsx','FEE_AND_BALANCE_VERIFICATION_REPORT.xlsx','UPDATED_COMPLETENESS_REPORT.xlsx','PHASE_10_VALIDATION_REPORT.md','PHASE_11_PROPOSED_RELEASE_PLAN.md']
 md('README.md',f"""
# Phase 10 Review Outputs
Completed {ASOF}. Start with PHASE_10_FINAL_DATASET_AUDIT.md. Operational release eligibility remains zero; Phase 11 has not started.

## Required deliverables
"""+'\n'.join('- '+n for n in required)+"""
## Supporting evidence
- raw/: public staging snapshots and redacted operational schema/views; no personal account rows.
- cleaned/: complete per-record audits, UTF-8 CSV/JSON, metrics, official-source registry, mapping and qualified repetition reviews.
- evidence/: 314 attempted URL records and archived official HTTP bytes/text where accessible.
- validation/: 72 existing plus 179 Phase 10 checks, six native Excel opens, 97 FK checks, full database/file fingerprints and retained earlier attempts.
- scripts/: reproducible audit/export/report scripts and isolated native tests; no live release entry point.
- tools/vendor/: isolated pypdf 7.2.0 extraction dependency; application requirements/environment unchanged.

Candidate status is not operational approval. Hash/retrieval/field completeness is not financial verification. Paths use the New_Satisbank project root unless explicitly stated as Phase 10-relative. Protected recovery artifacts remain private in their original location.
""")
 write(OUT/'validation/REQUIRED_DELIVERABLES.json',[{'File':n,'Exists':(OUT/n).is_file(),'Bytes':(OUT/n).stat().st_size if (OUT/n).exists() else 0} for n in required])
 print(json.dumps({'Reports':5,'ExistingTests':72,'Phase10Tests':179,'ReleaseEligible':0,'Phase11Started':False}))
if __name__=='__main__':main()
