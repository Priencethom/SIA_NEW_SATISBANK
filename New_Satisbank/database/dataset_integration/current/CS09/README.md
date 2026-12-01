# SatisBank 2.0 — CS-09 provisional academic demonstration release

Start with `CS09_VALIDATION_REPORT.md` and `metadata/CS09_RELEASE_STATUS.json`. The package is for offline inspection and preparation ONLY. No database integration is authorized.

- `datasets/`: 20 current CSVs (demo, quarantine, verified templates, official secondary). Do not combine origins.
- `analytics/`: CS-08 derived scoring diagnostics.
- `reference_taxonomy/`: provisional crosswalk inputs; no canonical IDs.
- `questionnaire/`, `review_collection/`, `sentiment_research/`: draft instruments, source references, experimental results. Not accepted research data.
- `sources/`: detailed source registries, source conflicts and secondary dictionary.
- `metadata/`: current integration manifest, unified dictionary, source registry, requirements, phase tracker and release status.
- `validation/`: current checks and whole-package manifest.
- `historical/`: superseded checks/provenance, earlier reports.
- `archive/`: eight original/prior ZIPs, byte-identical. Do not load recursively; nested packages are audit history only.
- `policy/`: CS08-v1, retained without changes.

Demo data and all synthetic rankings must be explicitly labeled simulated. Official aggregates cannot score banks. No verified customer responses or reviews are present. Do not use the archived experimental model in live code.
