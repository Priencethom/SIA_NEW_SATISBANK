# SatisBank 2.0 ? Phase 9A review

Start with [BANK_IDENTITY_VERIFICATION_REPORT.md](BANK_IDENTITY_VERIFICATION_REPORT.md).

Research files cover all 49 canonical banks. Findings are automated research pending human approval; no operational promotion is authorized.

- [Main identity review](bank_identity_verification.csv)
- [Operating status](bank_operating_status.csv)
- [Classification comparison](bank_classification_verification.csv)
- [Official profiles and websites](bank_profile_verification.csv)
- [Pangasinan scope](pangasinan_scope_verification.csv)
- [Five unresolved legacy identifiers](unresolved_bank_identity_review.csv)
- [Source registry](official_source_registry.csv)
- [Field-specific claim/source ledger](evidence/field_claims.csv)
- [Conflicts](evidence_conflicts.csv) and [missing information](missing_information.csv)
- [Review release dispositions](proposed_operational_release.csv)
- [Validation results](validation_results.json)
- [Initial baseline](integrity_baseline.json)
- [Integrity variance report](INTEGRITY_VARIANCE_REPORT.md)
- [Rollback instructions](ROLLBACK.md)
- [Manual review checklist](MANUAL_VERIFICATION_CHECKLIST.md)
- [File inventory and checksums](file_inventory.csv)

43 checks pass and four exact-baseline checks fail because additional records/assets appeared concurrently. The original five accounts and original preference are byte-equivalent; current totals are six users and two preferences. Do not remove additions or rewrite the original baseline to manufacture a pass.

scripts/build_review.py only builds research files. scripts/validate.py runs read-only live comparisons and exits nonzero while baseline variances remain. No migration, promotion or automatic restore is included. The protected backup is outside this review directory and must not be distributed.

Phase 9B has not started.
