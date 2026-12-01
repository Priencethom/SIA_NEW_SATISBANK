# Authorized schema change ? Registration and Profile enhancement

User approval: explicit authorization in the conversation.
Applied at: 2026-11-27 16:05:08 UTC+08:00 (Asia/Taipei)

Executed SQL:

    ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL;

Table: users. New field: address. Type: VARCHAR(255). Nullable: YES. Default: NULL.
The column was appended using the exact approved SQL. The earlier draft's AFTER full_name positioning was not executed.

Verified before deployment: address did not exist; users=7, preferences=2, saved banks=1.
Verified afterward: users=7, preferences=2, saved banks=1; all seven original addresses are NULL.
Every original account field, including existing password values, remains unchanged.

The users table DDL matches the old DDL after removing only the new address definition. Every other schema object is unchanged: no table/index/view/constraint changes. No existing dataset, bank record, logo or Phase 9A evidence changed.

Fresh protected backup: .local-backups/registration_profile/pre_deployment.dpapi.
Backup SHA-256: 2c51253e02a1e8dbbe5addc40ad30354b67d2e42e2df50c71a5ab9361e5137b1
Fresh baseline: pre_deployment_integrity_baseline.json.
Original enhancement baseline: integrity_baseline.json, preserved.
All earlier Phase 9A and phase baselines remain unchanged.

Machine records: authorized_schema_change.json, deployment_state.json, validation/post_deployment_integrity.json.
No full reset, data reimport, address backfill, live test accounts or operational releases were performed.
