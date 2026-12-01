# Protected backup references

## Fresh pre-deployment snapshot

Path: New_Satisbank/.local-backups/registration_profile/pre_deployment.dpapi
SHA-256: 2c51253e02a1e8dbbe5addc40ad30354b67d2e42e2df50c71a5ab9361e5137b1
Baseline: pre_deployment_integrity_baseline.json
Counts: seven users, two preferences, one saved bank, 49 bank identities, 48 localities.
Created immediately before the approved migration, verified by checksum and successful DPAPI decryption/parsing in memory.

## Original preparation snapshot

Path: New_Satisbank/.local-backups/registration_profile/pre_enhancement.dpapi
Baseline: integrity_baseline.json
Preserved unchanged, along with all earlier phase backups/baselines.

Both snapshots contain private database/application data protected with Windows DPAPI CurrentUser. They require the original Windows profile and are stored outside the review directory. Do not distribute or export their SQL/password contents. Test restores occur only inside unique disposable databases, removed afterward.
