# Stage 1 — Consolidated Review and Controlled Release
**Preparation and isolated rehearsal complete. Live release is pending genuine record decisions and explicit approval of the exact manifest.**

## Essential review files
- CONSOLIDATED_APPROVAL_REVIEW.xlsx: one owner review workbook.
- PROPOSED_RELEASE_MANIFEST.json: exact supported record payloads, proposed changes, source pins and approval dependencies.
- scripts/controlled_release.py: proposed transaction, dependency, idempotence and rollback writer, currently restricted to disposable rehearsal databases.
- STAGE_01_VALIDATION_REPORT.md and ROLLBACK_INSTRUCTIONS.md.

Manifest package SHA256: **1de18b2707ae03fc7217ea6bca2bb3fd70cfa902f6eefaa6a69e6529fa7baf6e**.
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
| Operational table | Current live rows | Maximum after all required approvals |
| --- | ---: | ---: |
| sb_operational_banks | 0 | 34 |
| sb_operational_profiles | 0 | 34 |
| sb_operational_products | 0 | 54 |
| sb_operational_services | 0 | 33 |
| sb_operational_rates | 0 | 6 |
| sb_operational_fees | 0 | 0 |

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
