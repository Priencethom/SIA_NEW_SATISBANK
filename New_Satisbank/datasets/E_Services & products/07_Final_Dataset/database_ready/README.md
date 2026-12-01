# Phase 8 database-ready staging CSVs

These CSV columns follow database/phase3/final_schema.sql. UTF-8 without BOM; LF records; quoted multiline text; an empty cell is SQL NULL. Read with a real CSV parser. Never coerce missing values into zero.

This is a staging package, not an operational-data deployment. Load only into an isolated, empty staging namespace for review. CSV_MANIFEST.json gives dependency order and checksums. bank_identities_REFERENCE_ONLY.csv supplies 49 existing canonical identities for isolated FK tests; it does not authorize replacing live bank identities/classifications.

All BIGINT IDs are package-local. Any future live load requires natural-key reconciliation and surrogate-ID rebasing across all foreign keys. Batch status is PENDING: no import has occurred. Existing service taxonomy IDs are intentionally NULL until an approved mapping exists.

Phase 7 published-claim VERIFIED is represented as CORROBORATED in the existing schema because schema VERIFIED additionally requires a reviewer, verified_on and valid_until. None are invented. The original Phase 7 status remains in raw_payload. Historical terms are separate under ../approved_data and are not loaded as current staging claims. The seven semantic fee holds are audit-only.

stage_payload.csv preserves exact field wording, currency/period/fee basis, conditions, parent-product relationships and source locators. Percentage fees are not currency amounts. APR/EIR/add-on periods are not converted. Partial publication/effective dates stay in raw_payload; DATE fields only accept complete explicit dates. Package observation timestamps are UTC generation times, not source publication times.

Named loan amount/term/eligibility/documents are OTHER claim payloads because the existing staging schema has no loan-detail table. No schema change is proposed or performed. Service evidence says Unverified for current availability while preserving supported published product identities. BSP authority or a bank's classification never proves product/branch availability.

Validation uses existing-schema-derived types, ENUMs, checks and foreign keys in an isolated SQLite compatibility harness. This is not a MySQL server execution test. Review ../SERVICES_AND_PRODUCTS_FINAL_REPORT.md and the Phase 8 validation results before a separately authorized import.
