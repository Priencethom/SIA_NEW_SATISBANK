# Protected backup reference
Path relative to New_Satisbank: .local-backups/services_products_phase09/pre_integration.dpapi
SHA-256: 30b25feb01bdc85a6012fc3aed456513c23e1ba6cbc4d6cc082418eb123d8e51

Windows DPAPI CurrentUser; checksum and encryption/decryption round-trip verified. Exact schema/data restore was tested in isolated databases. No plaintext SQL dump or private records were written to this review directory. The protected file requires the original Windows profile and is not for external distribution.

Baseline fingerprint metadata: validation/integrity_baseline.json.
Pre-existing record counts: users 8, preferences 2, saved banks 2, saved comparisons 1, bank identities 49. All matched after testing.
Before a later live deployment, refresh the checkpoint if needed; do not overwrite this original pre-integration backup.
