# SatisBank 2.0

The complete shareable project is in [`New_Satisbank/`](New_Satisbank/). The original repository history and placeholder file are preserved.

## Run locally

Start XAMPP MariaDB, configure the `SATISBANK_DB_HOST`, `SATISBANK_DB_USER`, `SATISBANK_DB_PASSWORD` and `SATISBANK_DB_NAME` environment variables for your local database, then run:

```powershell
cd New_Satisbank
python -m pip install -r requirements.txt
python -B app.py
```

Open http://127.0.0.1:5000. Database schemas, import scripts, reports and source datasets remain in their original project-relative folders. Do not import nested historical archives as additional records. Stage 1 operational financial release still requires its documented approval.

## Upload inventory

`UPLOAD_FILE_INVENTORY.csv` lists copied project files and SHA-256 hashes. `UPLOAD_EXCLUSIONS.json` records local-only exclusions and empty-directory markers. Application source, templates, static assets, documentation, `datasets/`, `New_dataset/` and shareable `database/` files are included.

Protected backups, personal profile images, environment secrets, logs, caches, the account-bearing original compiled workbook and the old user-data SQL dump remain local. The source project was not edited. Its `.gitignore` was extended only in this publication copy. Empty shareable folders are preserved with `.gitkeep` files.
