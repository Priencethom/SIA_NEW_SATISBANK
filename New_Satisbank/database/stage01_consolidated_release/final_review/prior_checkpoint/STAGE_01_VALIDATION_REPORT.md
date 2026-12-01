# Stage 1 Validation
**43 checks passed; 0 failed. One additional native Excel read-only open passed.**
Tested manifest: 1de18b2707ae03fc7217ea6bca2bb3fd70cfa902f6eefaa6a69e6529fa7baf6e.

## What was validated
The 364-row workbook retains blank real approvals and immutable proposals/source pins. Only 206 supported decision scopes enter the manifest; all held fees/unresolved categories remain excluded. Tests confirm missing reviewer/date/validity fields, future review dates, expired horizons and fictional reviewer identities cannot become genuine approval records. Edited proposal cells are rejected.

Dependency tests confirm that missing bank/category approvals withhold affected leaves without blocking unrelated graphs. A separate Maya date approval is mandatory for its rate and does not hold the other five packages.

The fresh protected checkpoint round-tripped through DPAPI and restored exactly to a disposable satisbank_s1_test_<random> database: all 46 schema/data/view fingerprints matched. No live write occurred.

An injected mid-release error rolled back every mutation. A full fixture-only rehearsal then produced 34 banks, 34 profiles, 54 products, 33 services and six rates, with zero fees. Corresponding public views exposed exactly those eligible counts. All 97 logical native FK relationships had zero orphan rows.

Original users, preferences, saved banks/comparisons, all raw staging rows, rates, fees, demo rows and Phase 9 audit ledgers remained unchanged. All 49 identities and 17 categories remained; no schema definition changed. Existing source-evidence rows were preserved; only 161 new evidence records became VERIFIED **inside the disposable test**, explicitly marked with fictional rehearsal reviewer metadata.

All 40 category decisions updated only their typed product/version links. Four classifications changed only as proposed. The Maya operational date was 2026-05-01 while the imported staged date remained 2026-04-01. The real retrieval layer returned 54 products/six rates/zero verified fees, and the unchanged engine did not incorrectly compare savings against time-deposit rates.

Exact repeat was a no-op. Rollback refused modified owned rows and later dependent records, without partial deletion. After those isolated test changes were removed, rollback restored all 46 pre-release fingerprints and previous histories. Before-images and fixture decisions were encrypted in a separate protected rehearsal ledger, not exported as genuine approval data.

## Evidence
- validation/STAGE1_TEST_RESULTS.json: individual checks.
- validation/ISOLATED_BEFORE_AFTER_COUNTS.json: complete before/after row counts.
- validation/ISOLATED_FOREIGN_KEYS.json and FINAL_LIVE_INTEGRITY.json: all 97 relationships and live fingerprint.
- validation/PROTECTED_REHEARSAL_LEDGER_REFERENCE.json: encrypted fixture-only ledger reference.
- validation/ACTUAL_REVIEW_STATUS.json: **0 genuine approvals**, no actual connected release.
- validation/NATIVE_EXCEL_RESULT.json: installed Excel read-only open, macros/link updates disabled and no workbook save.
- validation/FINAL_FILE_PRESERVATION.json and validation/ARTIFACT_CHECKSUMS.json: final independent preservation and artifact hashes.

## Preparation corrections
The initial isolated connection used the earlier helper's namespace allowlist, which intentionally rejected the new Stage 1 database name. A local adapter now accepts only the exact random Stage 1 namespace; the original helper is unchanged.

The first release rehearsal also detected two legacy stage-category NULLs with valid published categories. Their publication/category relationship is now explicitly validated without rewriting those original legacy NULLs. These corrections affected Stage 1 preparation only. Earlier sanitized attempts are retained; final checks pass.

The owner workbook gained explicit High/Medium mapping-confidence and record-name columns for practical review. Its final blank decisions were parsed against the final manifest. No prior-phase report or dataset was regenerated.

Two additional files appeared after input pinning: database/services_products_phase10a.zip and .local-backups/phase3/pre_phase3_backup.sql. Their origin was not inferred; contents were left untouched and checksums recorded separately in validation/EXTERNAL_ADDITIONS.json. All 6,293 originally pinned files still match. No database baseline difference was found.

## Limits
The test reviewers/dates are fictional isolated fixtures, not owner decisions. No genuine review, permanent release, frontend/backend change, global demo-mode activation or Stage 2 work is claimed. Previously passing application integration tests remain available from Phase 10A; they were not redundantly rerun after an application-unchanged preparation step.
