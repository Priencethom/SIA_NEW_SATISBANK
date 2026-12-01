"""Essential Stage1 plan, validation and rollback documents; no deployment."""
from stage1_common import *
def md(n,s):(OUT/n).write_text(s.strip()+'\n',encoding='utf-8',newline='\n')
def main():
 p=read(OUT/'PROPOSED_RELEASE_MANIFEST.json');t=read(OUT/'validation/STAGE1_TEST_RESULTS.json');r=read(OUT/'validation/ACTUAL_REVIEW_STATUS.json')
 if t['failed'] or t.get('manifest_sha256')!=p['package_sha256']:raise RuntimeError('Final manifest has not passed rehearsal')
 counts=read(OUT/'validation/ISOLATED_BEFORE_AFTER_COUNTS.json');base=read(OUT/'validation/BASELINE.json')
 table='\n'.join(['| Operational table | Current live rows | Maximum after all required approvals |','| --- | ---: | ---: |']+[f'| {n} | {base["objects"][n]["records"]} | {v} |' for n,v in p['maximum_operational_rows'].items()])
 md('STAGE_01_RELEASE_PLAN.md',f"""
# Stage 1 — Consolidated Review and Controlled Release
**Preparation and isolated rehearsal complete. Live release is pending genuine record decisions and explicit approval of the exact manifest.**

## Essential review files
- CONSOLIDATED_APPROVAL_REVIEW.xlsx: one owner review workbook.
- PROPOSED_RELEASE_MANIFEST.json: exact supported record payloads, proposed changes, source pins and approval dependencies.
- scripts/controlled_release.py: proposed transaction, dependency, idempotence and rollback writer, currently restricted to disposable rehearsal databases.
- STAGE_01_VALIDATION_REPORT.md and ROLLBACK_INSTRUCTIONS.md.

Manifest package SHA256: **{p['package_sha256']}**.
This canonical package identifier is also in workbook Instructions cell B2. It is calculated from the manifest excluding its own package_sha256 field; final artifact file hashes are separate.

The accepted Phase 10A sources, all earlier research, the prior partial Stage 1 checkpoint and application files are preserved. Work resumed in the required database/stage01_consolidated_release directory. No new research, schema, UI/backend redesign or demonstration-mode activation was performed.

## Exact owner decisions
The workbook contains **364 record-specific scopes**. Filter Supported Release Scope = TRUE to review the **206 supported scopes**:
1. 34 bank-operation decisions, each including the explicitly proposed UNKNOWN to CONFIRMED_ACTIVE canonical status change needed by its existing composite foreign key.
2. 34 scoped bank-profile decisions.
3. 54 named-product decisions, preserving financial conditions and product subtypes. Product approval does not approve a price.
4. 33 consolidated bank/service decisions.
5. Six scoped interest-rate decisions with their existing ownership, units, tiers, terms, conditions and financial dates.
6. 40 category mappings: 32 High and eight Medium confidence, exposed as filterable columns. Each proposes the exact category ID for both typed product and publication-version rows. No raw payload, source dataset or service-taxonomy change.
7. Four classification decisions: SB-002, SB-004, SB-016 and SB-027, Commercial Bank to Universal Bank. Bank IDs/legal names are not changed.
8. **A separate Maya Savings date decision** (S1-DATE-MAYA-SAVINGS): approve or withhold the proposed operational 2026-05-01 effective date. The imported staged 2026-04-01 value and its history remain unchanged. This is distinct from approving the regular 3% annual amount; bonus rates are excluded.

All actual decision, reviewer, verification-date and approved-valid-until cells remain blank. For approved operational rows, supply the real reviewer, actual completed review date and an explicitly approved validity end date. Category/classification/date-correction decisions need a real reviewer/date; they do not invent a financial validity period.

To reduce repetitive entry, the owner may explicitly approve identified record IDs or clearly identified manifest groups in writing, supplying actual reviewer/date/validity information and a separate Maya date decision. Such an instruction must reference this exact manifest and represent genuine completed review. It can then be transcribed to individual rows. Preparation acceptance, blank cells and default dates never count as approval.

Unsupported scopes remain documented in the same workbook: 15 banks without complete operating evidence, their profile dependencies, incomplete/blocked products/services, 21 unresolved mappings, 25 incomplete rates and 75 fee/balance disclosures. These **158 held scopes are not in the release manifest**. They are not zero-filled, promoted or deleted.

## Proposed maximum database result
{table}

This is **161 operational rows**, not 206. Mapping, classification and Maya-date decisions are distinct approval requirements. A partial approved connected subset is permitted: missing bank/mapping approvals hold dependent records only; withholding the separate Maya date approval leaves the other five rates available for release consideration.

With all supported scopes approved, the rehearsal also produces:
- 161 new bank-scoped, scope-specific VERIFIED source-evidence rows; existing 1,956 source-evidence rows retain their values/statuses.
- 61 new source-file references, reusing exact existing path/checksum matches where available: 280 to 341 in the rehearsed baseline.
- 40 typed product category updates and 40 publication-version category updates.
- 34 canonical operating-status updates and four classification updates; 49 bank identities and 17 categories remain.
- No operational fee, branch, coordinate, synthetic-research or secondary-statistics release.

Two legacy personal-loan stage categories are NULL while their existing publication versions already supply a valid canonical category. Those original NULL fields are retained; approved publication categories support the operational products without extra legacy overwrites.

## Controlled execution boundary
A fresh CurrentUser-DPAPI checkpoint was created and successfully restored into a random isolated MariaDB database with exact fingerprints for all 46 objects. Backup reference/checksum are in validation/BASELINE.json; protected bytes stay outside this review directory.

The proposed writer currently refuses all live targets. No live execution entry point was activated while genuine approvals are absent. After record decisions and explicit exact-manifest approval, the deployment step must bind the reviewed decisions and script/input hashes, recheck checkpoint freshness and isolated restoration, acquire the release/import lock before final baseline verification, and prevent concurrent application writes. Reuse the prior controlled-maintenance pattern; do not weaken gates or add tables. Stop for material baseline/source differences and preserve legitimate subsequent additions.

Apply only the approved connected graph, source evidence and explicit corrections in one InnoDB transaction. No DDL is proposed. Validate predicted counts, unchanged unrelated rows, all native FKs, exact no-op repeat and verified-reader exclusions before ending maintenance. Persist real approval references and protected exact before/after images for rollback; rehearsal fixture metadata must never enter a live release.

## System impact and remaining limits
Existing verified readers can retrieve released bank profiles, products, services and supported rates after approved release; the present live views are still empty. Six financial records span savings and time deposits, so two banks do not establish an exact comparable financial-normalization group. Undated fees remain unavailable for verified scoring.

Existing synthetic responses/metrics/reviews remain separate DEMO ONLY datasets for subsequent approved integration. No synthetic values become genuine research or VERIFIED measurements. No ratings, financial prices or coordinates are fabricated. Stage 2 and Academic Demo Mode have not started.

**Next required action: genuine record decisions and explicit owner approval of the exact manifest. No permanent changes have been executed.**
""")
 md('STAGE_01_VALIDATION_REPORT.md',f"""
# Stage 1 Validation
**{t['passed']} checks passed; {t['failed']} failed. One additional native Excel read-only open passed.**
Tested manifest: {p['package_sha256']}.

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
- validation/ACTUAL_REVIEW_STATUS.json: **{r['genuine_approved_records']} genuine approvals**, no actual connected release.
- validation/NATIVE_EXCEL_RESULT.json: installed Excel read-only open, macros/link updates disabled and no workbook save.
- validation/FINAL_FILE_PRESERVATION.json and validation/ARTIFACT_CHECKSUMS.json: final independent preservation and artifact hashes.

## Preparation corrections
The initial isolated connection used the earlier helper's namespace allowlist, which intentionally rejected the new Stage 1 database name. A local adapter now accepts only the exact random Stage 1 namespace; the original helper is unchanged.

The first release rehearsal also detected two legacy stage-category NULLs with valid published categories. Their publication/category relationship is now explicitly validated without rewriting those original legacy NULLs. These corrections affected Stage 1 preparation only. Earlier sanitized attempts are retained; final checks pass.

The owner workbook gained explicit High/Medium mapping-confidence and record-name columns for practical review. Its final blank decisions were parsed against the final manifest. No prior-phase report or dataset was regenerated.

Two additional files appeared after input pinning: database/services_products_phase10a.zip and .local-backups/phase3/pre_phase3_backup.sql. Their origin was not inferred; contents were left untouched and checksums recorded separately in validation/EXTERNAL_ADDITIONS.json. All 6,293 originally pinned files still match. No database baseline difference was found.

## Limits
The test reviewers/dates are fictional isolated fixtures, not owner decisions. No genuine review, permanent release, frontend/backend change, global demo-mode activation or Stage 2 work is claimed. Previously passing application integration tests remain available from Phase 10A; they were not redundantly rerun after an application-unchanged preparation step.
""")
 md('ROLLBACK_INSTRUCTIONS.md',"""
# Stage 1 Rollback Instructions
**Proposal and tested isolated procedure. No live Stage 1 release exists to undo.**

## Before any approved release
Keep a fresh verified CurrentUser-DPAPI checkpoint and an isolated restore proof. Bind the exact manifest, genuine record decisions, script/source hashes and live baseline. Preserve prior Phase 9/10/10A checkpoints and histories.

Maintain a protected Stage 1 operation ledger containing table/key, before-image, after-image and actual decision references. No new audit table is required. The existing proposed code protects a fixture ledger for rehearsal; a live ledger must contain genuine approvals and must not be marked as a rehearsal.

## Transaction failure
A failure before commit must roll back the entire InnoDB transaction. No DDL or nontransactional application-table changes are proposed. Do not reset auto-increment sequences to reuse IDs.

## Owned-row rollback after commit
Acquire the same release/import lock and application-write barrier used for deployment. Verify the exact approved ledger/package. Compare current owned rows against the final after-images, including rows changed twice (for example classification and operating status).

Refuse rollback if an owned row was subsequently edited, or if later legitimate records depend on released parents/evidence. Do not delete those later records to force rollback. The isolated tests prove both refusal paths are atomic.

Reverse only Stage 1 operations in dependency order: rates; services/products/profiles; operational banks; newly owned source evidence/files; canonical status/classification and category preimages as appropriate to the actual ledger. The writer reverses its recorded operation order so shared source-file references are removed only after their owned users. Restore preimages only where the reviewed after-image still matches.

Recheck every FK, unrelated protected records, native view counts and original fingerprints after rollback. Preserve the release/rollback history and checkpoint; never rewrite earlier reports. A rolled-back ledger must not be treated as proof that its rows are still applied; stale owned-row checks must refuse replay.

## Phase 9 interaction
Category corrections touch typed rows originally imported or retained during Phase 9. Its historical ownership ledger stays unchanged, so a later Phase 9 staging rollback may correctly refuse edited/dependent rows. Undo the Stage 1 release safely first; do not call the Phase 9 import rollback as a shortcut for operational rollback.

## Full database recovery
A checkpoint restore may erase legitimate subsequent additions and is a separately controlled recovery decision. Never overwrite the live database automatically with an older full snapshot. Plan recovery around the current baseline, preserve later users/preferences/saves and seek explicit approval for a destructive restore.

No live rollback is enabled by the preparation scripts. Current rehearsal code restricts mutation and rollback to exact random Stage 1 test schemas; protected checkpoint restoration was tested there without changing live records.
""")
 print('Three essential Stage 1 documents completed.')
if __name__=='__main__':main()
