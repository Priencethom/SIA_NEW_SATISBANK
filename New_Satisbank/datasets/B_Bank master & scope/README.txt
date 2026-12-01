Release: B-Bank Master & Scope — academic demonstration dataset, 2026-11-29

Purpose: Bank directory, classifications, profile information and municipality-level reference. Not a complete current register or financial advice.

Import first: bank_master.csv (49 records); match existing SB IDs, update only intended master/profile fields. Do not overwrite existing numeric primary keys.

Import second: localities.csv (48 records), if needed. Match existing LGU IDs or approved mapping.

Reference only: branch_presence_reference.csv (184 pairs; 202 reported branches; zero verified). Do not import as physical map points or show as confirmed counts. Use separate branches/maps dataset.

Audit only: evidence_log.csv; original uploaded workbook retained in archive/.

Missing values: Empty CSV cells = SQL NULL for optional fields. Display 'Information unavailable'; use generic bank icon when logo_url is NULL.

Operating status: 46 source-reported active labels and 3 dated PDIC listings. Neither is a live license guarantee. Display source wording with date; do not infer PDIC insurance for present-day use.

Scope: 43 source physical-bank listings and 6 digital-only banks, not exhaustive. All 49 IDs retained; do not add a fictional branch for a digital bank.

Profile: Source-reported descriptions, contacts and websites are not all reverified. Do not use head office address as a Pangasinan branch address.

Ratings and products: Bank identity is not satisfaction or recommendation evidence. Use separate customer satisfaction and products datasets; label simulated ratings as demonstration data.

Database safeguards: Back up and test existing DB; match canonical IDs; no truncate/delete/renumber; retain users, preferences, bookmarks, and existing foreign keys.

Verification: Unique IDs/names, cross-sheet categories/statuses, all branch and locality links, branch totals and digital-only zero counts checked. No MariaDB or Flask tests were run.

New evidence: SB-001 PDIC directory 2026-04-15; SB-010 and SB-037 indexed directory text 2025-11-19; SB-006 BSP circular 2025-05-08. Other claims retained as supplied.

Logo correction: 32 original logo entries point to corporate homepages with a text annotation, not image files; remaining 17 are missing. All logo_url values left NULL; use local approved assets separately.