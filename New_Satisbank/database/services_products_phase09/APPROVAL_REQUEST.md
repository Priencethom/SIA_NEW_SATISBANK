# Phase 9 live staging approval request — pending
The user explicitly requested approval before any live database changes.

Reviewable scope:
- Create sb_sp_import_runs, sb_sp_import_objects and sb_sp_product_versions.
- Import 1,943 corroborated staging records with source/evidence lineage, 489 new products and 517 publication versions; reuse 28 product IDs without overwriting.
- Preserve all existing accounts, preferences, saved banks/comparisons, identities, canonical taxonomy and operational/public data.
- Apply only the tested existing-category mappings; leave 61 unresolved mappings NULL.

This approval would authorize staging persistence only. New operational financial values require separate current evidence/reviewer/validity review. No unverified financial data will enter recommendations.

Evidence: 72/72 native-engine/Flask tests passed; protected backup and exact restore validated; original live data/schema unchanged. Exact artifact pins are in LIVE_APPROVAL_TEMPLATE.json (PENDING, not authorization).

Before deployment, refresh the encrypted checkpoint if any baseline has changed and record the user's real approval. Missing/mismatched approval is refused by the scripts. Do not create a purported user-approval record during testing.
