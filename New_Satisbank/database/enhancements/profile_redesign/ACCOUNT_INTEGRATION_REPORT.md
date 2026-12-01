# User account integration

Completed 2026-11-28 (Asia/Taipei).

The existing public_account, save_personal, change_password, password_matches and renew_session services remain authoritative. The public account query exposes only own id/name/email/address/creation metadata to the view, never stored credentials. Account selection always comes from the signed-in session.

Edit Profile normalizes name/email and follows original registration validation, supports Unicode letters, spaces, hyphens and apostrophes, enforces case-insensitive email uniqueness and verifies the current password before changing login email. Successful name/email edits update the existing session account label; Profile's AJAX response refreshes the existing header label as data only, without changing its markup/style.

Minimal account-service change: locked_account now retrieves existing address, and save_personal allows blank address to remain NULL only when the existing address is NULL. Existing non-NULL addresses still follow required-address validation. Registration rules remain unchanged. Email/password changes preserve the original session-version rotation policy and remember-session behavior.

All live account records and addresses are unchanged by this enhancement. Positive tests use disposable accounts and verify actual persistence, logout/login, old/new email/password authentication, other-session invalidation and rollback.

[Functional results](validation/functional_results.json), [browser actions](validation/browser_interactions.json), [source integrity](validation/integrity_after.json).
