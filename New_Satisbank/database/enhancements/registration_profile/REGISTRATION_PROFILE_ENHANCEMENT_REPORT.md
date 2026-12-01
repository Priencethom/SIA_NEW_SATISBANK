# SatisBank 2.0 — Registration and Profile Enhancement Report

## Status

**Successfully deployed and validated after explicit user approval.**

Deployment time: 2026-11-27 16:05:08 UTC+08:00 (Asia/Taipei).

The user explicitly approved the nullable address column and deployment of the eleven tested files. A fresh protected pre-deployment backup was created and successfully decrypted/parsed for verification. The live table was checked before deployment and had no address column.

The approved SQL was executed exactly, without resetting/recreating the database:

    ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL;

All eleven reviewed files were then deployed. The local application is running at http://127.0.0.1:5000 with debugging and automatic reload disabled. A GET-only live smoke check confirmed the updated registration fields in the required order. Data-modifying tests used disposable databases only.

Actual enhancement baseline: **7 users, 2 preference records and 1 saved-bank record**. The previously reported six-user count was already out of date when this separate task began. The new baseline records seven without changing Phase 9A evidence.

## Registration

The form uses the exact requested order and placeholders: Full Name (Juan Dele Cruz), Address (e.g. Macalong, Asingan, Pangasinan), Email Address (e.g. JuanDC@gmail.com), Password and Confirm Password. Existing branding, split layout, input icons, typography, legal links and scrollable form card are retained.

Required name/address/email validation, case-insensitive duplicate email prevention, matching passwords and Terms acceptance are checked server-side. Valid non-password fields and the agreement remain visible after errors; password values are never refilled. Passwords use Werkzeug secure hashing. Existing CSRF protection remains in place. Successful registration starts the existing authenticated onboarding workflow.

New/changed passwords use 15–256 characters, permit Unicode and spaces, and reject a small local set of predictable values. The meter gives length/predictability guidance, not an entropy or breached-password guarantee. Existing account passwords remain accepted by the login flow without forced reset.

## Profile and Edit Profile

Personal Information, Banking Preferences and Account Settings are separate responsive cards. Initials, actual full name, private address, email, client type and current banks are rendered from the authenticated account and saved questionnaire.

Edit Profile updates only name, address and email. Email changes require current-password verification before duplicate-email lookup or update. The email unique index also handles races. Account ownership comes exclusively from session.user_id; posted target IDs and role fields are ignored. The transaction locks the current account and rechecks session_version.

Old accounts with NULL addresses display an invitation to add one; no address is fabricated. Save/Cancel work with native forms and links. Names and addresses remain escaped by Jinja and quoted form attributes.

## Banking preferences and recommendations

All eight saved answer groups are displayed with explicit importance labels. Prospective clients receive a no-current-bank message. Unresolved legacy history is preserved and remains visible.

Update Onboarding Questionnaire reopens the existing prefilled survey. Its existing single-record upsert, legacy preservation and transactional save are reused. Tests prove saved changes appear in Profile/Dashboard and that Recommendations reevaluates with the newest importance weights. No preference is treated as a bank satisfaction score; no recommendation algorithm/configuration or banking dataset was changed.

## Change Password and session handling

The form verifies the current password, validates the new passphrase, checks confirmation and rejects reuse. Only the new secure hash is saved. Passwords never appear in rendered values.

Email/password changes increment session_version atomically. The current session is recreated, its CSRF token is renewed on the next form, remember-session behavior is retained, and other signed-in sessions fail their next protected request. Name/address-only changes update the current display name without replacing banking preferences.

## Approved address storage and migration

The original proposal is retained for history. The actual approved change is recorded in [AUTHORIZED_SCHEMA_CHANGE.md](AUTHORIZED_SCHEMA_CHANGE.md) and [authorized_schema_change.sql](authorized_schema_change.sql):

    ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL;

Both the isolated migration and live deployment preserved every original account field. All seven existing users now have address=NULL. No address was invented, and no existing password, preference, banking record, table, index or release view was changed. The user-approved nullable column is the only schema change.

The fresh pre-deployment snapshot and checksums are documented in [PROTECTED_BACKUP_REFERENCE.md](PROTECTED_BACKUP_REFERENCE.md) and [pre_deployment_integrity_baseline.json](pre_deployment_integrity_baseline.json). The original enhancement and Phase 9A baselines remain untouched. The authorized schema change is separately recorded in [AUTHORIZED_SCHEMA_CHANGE.md](AUTHORIZED_SCHEMA_CHANGE.md) and [authorized_schema_change.json](authorized_schema_change.json).

## Security and privacy

Parameterized SQL, authenticated owner checks, CSRF, server validation, row locks, unique-email enforcement, escaped templates and no-store private responses are maintained. Private addresses are selected only for the current user's Profile and are not put in the signed cookie, URLs, public analytics or recommendation scoring.

Privacy Policy wording now describes address collection, private profile use and correction, and password verification for email changes. No legal-compliance certification is claimed.

The password/session choices were checked against [OWASP authentication guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html). Template escaping and CSRF handling were reviewed against [Flask security documentation](https://flask.palletsprojects.com/en/stable/web-security/), accessed 27 November 2026. These sources inform the implementation, not a claim that the academic application satisfies every production security requirement.

## Files deployed

All eleven files are deployed in the project root with their original relative structure. The tested copies remain in proposed_files/. Exact diffs are in code_changes.patch; original, candidate and deployed hashes/status are in modified_files.csv.

- account_profile.py — new
- auth.py — modified
- modules.py — modified
- static/css/6-general/profile.css — modified
- static/css/auth/register.css — modified
- static/js/auth.js — modified
- templates/6-general/profile.html — modified
- templates/auth/base_auth.html — modified
- templates/auth/privacy_policy.html — modified
- templates/auth/register.html — modified
- test_auth.py — modified

The isolated runnable copy is test_app/ and refuses unconfigured/live database targets. app.py, module_data.py, onboarding.py, system_modules.css and base_auth.css were inspected and do not need modification. Existing bank logos remain untouched.

## Testing results

- Final functional/security/regression tests: **53 passed, 0 failed, 0 skipped**.
- Final browser checks: **59 passed, 0 failed**.
- Post-deployment live integrity/artifact checks: **22 passed, 0 failed**.
- Isolated migration preserved seven complete original account records and left all addresses NULL.
- 24 before/after screenshots use fictional accounts and disposable databases.
- All temporary enhancement databases were removed.

The 53 unique automated cases include 34 enhancement-specific cases, one existing authentication end-to-end regression and 18 recommendation-engine scenarios. They cover every requested registration/profile/password/CSRF/isolation/onboarding synchronization category. The initial test harness had three fixture/setup failures; corrected fixtures were rerun successfully. That initial result is retained as validation/test_results_initial.json. The post-deployment rerun is in validation/post_deployment_test_results.json; preparation results remain available separately.

Browser scope and external-asset limitations are documented in [BROWSER_TESTING_RESULTS.md](BROWSER_TESTING_RESULTS.md).

## Before/after live integrity

Users: **7 → 7**. Preferences: **2 → 2**. Saved banks: **1 → 1**.

All original account/password/preference/saved-bank fields are preserved. Existing users were compared using their original columns against the protected snapshot because the new NULL column necessarily changes their full-row/schema fingerprints. Removing only the address definition from the current users DDL reproduces the prior DDL. Every other schema object and banking-data fingerprint is unchanged across the 36 tables and six views. All other preexisting file checksums match, including 36 Phase 9 files, 143 dataset files, all 12 bank logos and prior protected backups. Compared with the fresh pre-deployment baseline, only ten approved existing application files changed; the new account_profile.py module and fresh protected backup were added. No other existing file changed.

No existing live account action, preference update, password change, operational promotion or banking-data modification was performed by deployment/testing. The approved address-column migration was performed and separately recorded. Phase 9B has not started.

## Remaining limitations and completion

The enhancement is active on /register and the authenticated /profile route. Implementation, approved migration, deployment and post-deployment validation are complete.

A verified email-delivery/ownership-confirmation workflow, MFA, distributed login throttling, a comprehensive breached-password corpus and additional browser engines are outside this request. Email changes use the required current-password verification. Address validation checks format/length, not proof of residency.

Deployment used scripts/apply_after_approval.py --apply-approved after checking the fresh pre-deployment backup/baseline and exact candidate hashes. Do not rerun the already-applied migration. Post-deployment verification is reproducible with scripts/post_deployment_validate.py; the isolated tests use run_isolated.py. The deployed HTTP smoke test performs no live registration or profile change.

[ROLLBACK.md](ROLLBACK.md) preserves account data and normally retains the harmless nullable column rather than dropping any newly entered addresses. No rollback was executed.
