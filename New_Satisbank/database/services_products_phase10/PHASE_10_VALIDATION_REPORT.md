# Phase 10 Validation Report
Date: 2026-11-29. **PASS for audit/preparation scope; no operational approval implied.**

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
