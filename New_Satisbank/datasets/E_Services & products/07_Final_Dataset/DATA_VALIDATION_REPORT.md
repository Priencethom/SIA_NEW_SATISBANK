# Phase 8 data validation report
As of 2026-11-29.

Automated result: **128/128 passed; 0 failed**. Full actual results: ../05_Validation_Reports/Phase_08_Final_Integration/FINAL_VALIDATION_RESULTS.json and .csv.

## Workbook and integrity
OOXML ZIP CRC/readability and complete openpyxl read-back passed. All 25 sheets are readable; original 21 sheet names/order and original column prefixes are preserved. Header styling, wrapping, widths, filters, frozen headers, percentages and conditional formatting are present. Excel formulas do not execute from imported source text. All workbook CSV values match saved Excel cells, allowing only floating-point serialization tolerance of 1e-14. Bank/product/rate/fee/loan/source PK/FK checks, same-bank relationships, original-ID retention and before/after metric recomputation passed.

All 2,401 input-baseline files remain byte-identical, including original workbook and prior phase artifacts. Original and Phase 1/Phase 8 backups match SHA-256 5fd29be9519c779d31864dbd6ad7bf08b00cb9b4146483a58ce777c34b21c347. Raw, historical and LGU sheet cell contents remain intact. Every correction to an original cell has a recorded old/new transformation. No live database connection, schema migration, application initialization or user-record operation occurred.

## Native Microsoft Excel check
Microsoft Excel opened the final workbook successfully in a hidden, read-only instance. It confirmed all 25 worksheets and their exact row counts, including 545 products, 466 rates and 559 fee/balance rows. The file was closed without saving and its SHA-256 remained unchanged. Initial restricted-session COM initialization failed; the authorized read-only check succeeded outside that session. The script and actual native results are in validate_native_excel.ps1 and NATIVE_EXCEL_VALIDATION.json. This confirms native opening; a human visual review is separate.

## Evidence and classification
All 5,458 prior claim occurrences survive with raw JSON. Thirty duplicates are flagged; 1,183 approved published claims and 12 supported historical claims have archive hashes, locators, exact wording and claim provenance. The seven semantic fee holds do not appear in approved financial exports. The 517 supported product identities do not imply complete financial details. Four bank-classification conflicts remain explicit; no canonical bank ID or classification was silently replaced. Missing, undisclosed, not-applicable, historical, conflicting and unresolved states remain distinct.

## Database compatibility
The CSVs under database_ready match exact existing staging columns and enums from database/phase3/final_schema.sql. A logical SQLite translation of that DDL loaded all 1,943 staging records with clean foreign keys and checked string lengths/date formats. This validates schema compatibility logic; **no native MySQL server execution was performed**.

Negative tests rejected an invalid bank FK, cross-bank product FK, invalid availability enum, unjustified VERIFIED evidence, malformed JSON, product scope without a product ID, a negative fee, a rate/period mismatch, reversed dates and duplicate product IDs. These tests use an in-memory isolated database only.

Operational VERIFIED requires reviewer/verification/expiry metadata not supplied by source publication. Exports therefore use CORROBORATED, preserving original Phase 7 status in raw_payload. Existing service taxonomy IDs remain NULL pending approved mappings. Percentage fees retain raw rate/basis instead of being coerced to money. All package-local surrogate IDs require rebasing/natural-key reconciliation before any future live import. The batch is PENDING, not an executed import.

## Limits
Passing structural tests does not resolve the substantive evidence gaps, source conflicts, missing effective dates, sparse loan details or present offer/local availability questions. No current product guarantee or 100% completeness is claimed.
