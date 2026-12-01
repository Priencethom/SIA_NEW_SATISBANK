# D020 — Final Data Quality Validation

**SatisBank 2.0 | Academic demonstration release | 2026-11-30**

## Decision

PASS — conditional staging readiness. D020 independently checked the actual D019 Excel and CSV files. The release is ready for controlled staging and schema review, not approved for direct production import or automated financial recommendations.

## Validation results

- 108 passed checks; 0 failed checks; 7 documented review items. See D020_Validation_Checks.csv for the individual results.
- All 17 CSVs match the corresponding Excel worksheet values and row counts (numeric-equivalent formatting allowed).
- 49 canonical banks; 7,249 staging rows across 11 tables (including the 2,695 coverage rows).
- All primary IDs and populated bank/product/source-record links passed the checked relationship rules.
- All 2,695 coverage rows are unique bank-category pairs with valid nonblank status codes.
- Numeric types, ordered bounds and normalized ISO dates checked; Excel error cells scanned.

## Coverage status counts

| Dataset | Rows | Available | Published offering/listing/reference | Requires Verification | No Records Found | Unavailable |
|---|---:|---:|---:|---:|---:|---:|
| D012 | 539 | 135 | 122 | 27 | 237 | 18 |
| D013 | 882 | 65 | 123 | 0 | 694 | 0 |
| D014 | 490 | 0 | 174 | 10 | 306 | 0 |
| D015 | 245 | 0 | 32 | 207 | 6 | 0 |
| D016 | 539 | 0 | 104 | 49 | 386 | 0 |
| Total | 2695 | 200 | 555 | 293 | 1629 | 18 |

100% structural completeness is not 100% factual verification. Published references are not current offers or local branch certifications.

## Remaining review items

- **Unmapped product references:** 260 loan/rate/fee records are intentionally null: 69 loan, 63 rate, 128 fee; no guessed IDs. Some may legitimately be bank-wide.
- **Source traceability:** 686 provenance records lack a resolved related_record_id; 706 have null product_id (may be valid bank-wide scope).
- **D018 reconciliation queue:** 436 unresolved records retained for audit; not included as new canonical facts.
- **Factual and temporal verification:** No fresh online verification in D020; no current Pangasinan branch availability certified; 18 inherited unavailable claims are not independently reverified.
- **Semantic duplicate review:** No exhaustive equivalence review of variants or overlapping financial terms; distinct evidence remains preserved.
- **Financial use restriction:** All 1,053 rate and fee records have automatic comparisons and current-use approvals disabled; all product and loan records also have automatic comparison disabled.
- **Live database readiness:** No live schema, migration, import, or application test performed; staging schema mapping and explicit approval still needed.

## Import controls

1. Back up the existing database and inspect the actual schema before writing migrations or mapping tables. Preserve users, preferences, saved banks and comparisons.
2. Use staging/ CSVs in order: bank_master, product_catalog, loan_product_details, interest_rates, fees_and_balances, source_provenance, then d012–d016 coverage. Map columns and types explicitly; resolve schema differences before promotion.
3. UTF-8 BOM, comma-delimited CSV with header. Blank typed fields are NULL, not zero or text placeholders. Use status_code and system_display/display_status for UI; keep unknowns, historic terms and published-only evidence distinct.
4. Do not import audit/ or archive/ as canonical application records. Do not use review-only observations, unapproved rates or fees for calculations or recommendations.
5. Test row counts, keys, rollback, and feature display in a local test database before integration. Obtain approval separately.

## Scope

D020 did not modify the cleaned workbook or CSV data, contact live online sources, or integrate with VS Code/Flask/MariaDB. The package preserves D018 and the original evidence archive for traceability.
