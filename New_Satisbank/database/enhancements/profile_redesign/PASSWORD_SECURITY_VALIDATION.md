# Password security and artifact handling

Completed 2026-11-28 (Asia/Taipei).

Existing Werkzeug hashing/verification is reused; the new Profile UI never reads stored password values. The public account whitelist and embedded JSON contain only own name/email/address, not credentials or hash fields. Current-password verification is required for password changes and login-email changes.

Passwords are not placed in localStorage/sessionStorage, URLs, console logs, screenshots or validation JSON. Test credentials are generated in memory; filled/revealed password states are checked by booleans and not captured as screenshots. After requests/close, sensitive fields reset to hidden/empty. Error responses never refill them.

Validation reports contain aggregate outcomes and hashes of entire DB records/objects, not credential hashes or private user rows. Protected pre-change backup contents remain encrypted outside the report directory. Artifact scanning found no stored credential hash values in validation text/JSON.

The historical regression source is preserved. Its old public test constants are not live credentials; no real account password is modified or exported. Real-record integrity is checked separately against the protected baseline.
[Password cases](validation/functional_results.json), [browser checks](validation/browser_interactions.json), [artifact checks](validation/supplemental_results.json).
