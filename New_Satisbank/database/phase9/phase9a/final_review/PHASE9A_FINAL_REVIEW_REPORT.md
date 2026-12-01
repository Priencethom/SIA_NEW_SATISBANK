# Phase 9A final review and integrity reconciliation

Review time: 2026-11-27 16:29:25 UTC+08:00 (Asia/Taipei)

## Outcome

**Ready for Phase 9A external review. Phase 9B has not started and is not authorized by this review.**

The four historical exact-baseline exceptions are accounted for through preservation checks, the user's explicit acceptance of the later account state, and the separately approved Registration and Profile enhancement. **25 current reconciliation checks pass; 0 fail.** Current users/preferences/saved banks are **7 / 2 / 1**. All 49 bank identities, 48 localities and banking/reference/staging records retain their original contents.

The historical validation result remains **43 passed / 4 failed**. It has not been erased, reset or converted to a false exact-match result. Historical research files and baselines remain unchanged; this is an additive review.

## Baseline chain and accepted account additions

| Recorded stage | Users | Preferences | Saved banks |
| --- | ---: | ---: | ---: |
| Original Phase 9A baseline | 5 | 1 | 0 |
| Historical Phase 9A final snapshot | 6 | 2 | 1 |
| Enhancement preparation baseline | 7 | 2 | 1 |
| Accepted pre-deployment and approved post-deployment | 7 | 2 | 1 |
| Current read-only verification | 7 | 2 | 1 |

The user's enhancement deployment authorization explicitly required preserving all seven existing users, two preference records and one saved-bank record, including legitimate subsequent additions. That establishes the accepted state; it does not retrospectively identify the actor who created each earlier record.

The original five accounts and original preference were compared in memory to the protected Phase 9A backup and remain unchanged in every original field. All seven accepted accounts, both preferences and the saved bank also match the protected pre-deployment snapshot. No private row values, account identifiers, passwords or credential hashes were exported.

Details: baseline_chain.json, integrity_exception_reconciliation.csv and live_integrity_snapshot.json.

## Four historical exceptions

1. **Aggregate table/view equality:** additions changed account/preference/bookmark totals. All original records and every bank/reference/staging/release record are preserved. Accepted additions explain aggregate inequality.
2. **User aggregate equality:** the original five accounts remain intact; two additions were later explicitly included in the accepted seven-account state.
3. **Preference aggregate equality:** the original preference remains intact; the second preference and one saved bank are preserved accepted additions.
4. **File-addition equality:** asset additions were separate from Phase 9A research. Later application/schema differences match the independently approved enhancement. Exact original file equality is not claimed.

No account, preference, saved bank or logo was removed to force a passing comparison. No backup was restored and no database or application write was performed by this final review.

## Separately authorized enhancement

The approved and deployed schema delta is exactly:

    ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL;

Removing only address and AUTO_INCREMENT maintenance metadata from the current users DDL reproduces the original Phase 9A users DDL. Every other schema object is unchanged. The seven existing addresses remain NULL; no values were invented.

All eleven deployed application files match the approved inventory hashes. Recommendation engine/configuration, module_data.py and onboarding.py remain unchanged. Supporting authorization, schema-change records and post-deployment results are included under their original database/enhancements/registration_profile/ paths.

Deployment authorization is not approval of banking evidence, operational promotion or Phase 9B.

## Logo count discrepancy

The historical main report says three new logos; its saved variance JSON enumerates seven names. Both records are preserved. The accepted enhancement/pre-deployment baseline contains twelve logo files, and all twelve current hashes match it.

The historical eastwest.jpg filename is absent from the accepted baseline, which contains 16_EastWestBank.jpg. Earlier content-equivalent renaming is not proved or asserted. This filename transition predates the accepted enhancement baseline. Preservation from the accepted baseline onward is proved.

See logo_reconciliation.json for all names and accepted/current checksums. No logo assets were changed in this review.

## Additional Word-document representation difference

A full cross-phase checksum comparison found that datasets/original/A_Final_Pangasinan_Banks.docx changed package bytes between enhancement preparation and the fresh pre-deployment snapshot:

- Original Phase 9A/enhancement-initial SHA-256: a9117459467346a8c393999074a01ed7994bb9671e84b3de4adb5e36d86d7e9a.
- Pre-deployment/current SHA-256: 9e5f5df46839fc2c10d8232dea88a4b2a199d2de78748149d21f19007fcfa543.

The original source copy in PROJECT/DATA/FINAL exactly matches the original Phase 9A checksum. Read-only comparison confirms **all 294 paragraph texts, all nonempty Word text parts and all external link targets are identical**. The OOXML container/metadata representation differs; byte identity is not claimed. No source file or lineage manifest was rewritten.

Every other original/cleaned/processed/metadata dataset checksum matches the original Phase 9A baseline. All dataset bytes, including this Word representation, match the accepted pre-deployment baseline. This difference was not caused by the authorized deployment or final review.

See word_document_comparison.json. The raw Word files, including document author metadata, are excluded from the review ZIP.

## Research findings remain review-only

| Research measure | Result |
| --- | ---: |
| Canonical identities reviewed / classifications supported | 49 / 49 |
| Supported recent operating activity / insufficient evidence | 34 / 15 |
| Attributed websites / reviewed website content | 31 / 24 |
| Pangasinan address or bank branch-list association | 13 |
| Legacy identifiers reviewed / live mappings added | 5 / 0 |
| Supported historical successor proposals | 1 |
| Supporting official documents reviewed | 47 |
| Conflict/risk records | 11 |
| Operational review candidates | 30 |
| Human bank-evidence approvals / live promotions | 0 / 0 |

Source as-of dates, access dates, proposed validity and all pending-review decisions are unchanged. This final review performs no new bank research and does not refresh old operating evidence merely by rereading it. The 30 candidate dispositions remain proposals; no unverified record is promoted.

## Package and privacy

The ZIP preserves relative paths, includes the complete Phase 9A documentation/evidence/scripts plus this additive review, and includes selected enhancement authorization/baseline/validation records and release-rule references.

Protected backups, .local-backups contents, environment/configuration secrets, actual user records, password hashes, database dumps, virtual environments, caches, browser profiles, transient logs and unrelated application copies are excluded.

Public website scripts/nonces and any local user-path identifiers are removed from packaged copies where needed. Original local source files remain unchanged. Package-level manifests describe actual packaged bytes; historical inventories continue to describe their original workspace snapshots. See PACKAGE_README.md and PACKAGE_SANITIZATION_REPORT.json inside the ZIP.

## Remaining provenance limits and next gate

The initial actor/timing behind earlier account/logo additions is not independently audited. Their later explicit acceptance and preservation are evidenced. The Word file's container author/action is not established, but banking text and external link equivalence are proved. These limits are documented rather than invented away.

There is **no unexplained current integrity drift** against the accepted post-deployment state. Human approval of bank evidence and explicit Phase 9B authorization remain separate gates. Phase 9B has not started.
