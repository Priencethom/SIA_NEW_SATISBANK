# SatisBank 2.0 — CS-10 Academic Demonstration Integration Preparation

**Release:** CS10-v1, 2026-11-30  
**Status:** offline preparation complete; isolated staging validated in SQLite; live integration blocked pending canonical crosswalk and MariaDB/Flask schema review.

Use `datasets/demo/` for simulated academic demonstrations and `datasets/secondary/` for official aggregate context only. Read `validation/CS10_VALIDATION_REPORT.md` before importing. The original CS09 release is preserved byte-for-byte in `archive/`; do not recursively import it.

## What is included
- 500 simulated survey responses (350 existing, 150 prospective), 392 simulated reviews, 81 official secondary observations carried forward with source provenance.
- 49 provisional bank records, 15 provisional service categories, 48 localities, 34 demo-ranked banks, and 2,591 normalized respondent/service links.
- All 14 CS09 demo files, plus the normalized link file; the three mixed-origin summaries now contain only simulated rows. Official data remains separate. No verified human responses or reviews are claimed.
- `database_mapping/`: typed **proposed staging** schema, column mapping, and canonical crosswalk templates. Live table and canonical ID fields are deliberately pending, not invented.
- `import_scripts/`: standalone staging loader and repeatable SQLite regression checks.
- `integration_manifest.csv`: active CSV files, roles, counts, targets and SHA-256 hashes.

## Quick start (safe offline)
From this folder, run Python 3:

```bash
python import_scripts/test_staging.py
python import_scripts/stage_cs10.py --engine sqlite --sqlite-file cs10_demo_staging.sqlite
```

The second command needs a new filename; it refuses to overwrite existing files. The test uses in-memory SQLite. No external dependencies are required for this path.

## Before any live integration
Follow `documentation/CODEX_INTEGRATION_HANDOFF.md`. Actual MariaDB execution and Flask UI testing have NOT been performed. This release does not authorize direct loading into the current application database. Do not treat provisional IDs as canonical, and do not enable real financial recommendations. For a demo-only display, use the supplied views and explicit simulation notices after mapping and local testing.

**Missing data:** keep blank rating/identifier values as SQL NULL. Do not fill with zero, fake reviews, fake sources or fabricated scores. Render NULL as “No Records Found” or “Insufficient simulated data,” as appropriate. Keep prospective preferences distinct from existing-bank experience.
