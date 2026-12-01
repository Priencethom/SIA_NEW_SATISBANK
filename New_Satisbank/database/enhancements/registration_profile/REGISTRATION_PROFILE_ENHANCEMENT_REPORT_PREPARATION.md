# SatisBank 2.0 — Registration and Profile Enhancement Report

## Status

**Implemented and validated in an isolated copy; live deployment awaits explicit schema approval.**

Your request, section 3, states: “Request my approval before changing the database schema.” The live users table has no address column. The reviewed proposal adds exactly one nullable VARCHAR(255) address column. No live application or schema change has been applied.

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

## Address storage and migration

See [MIGRATION_PROPOSAL.md](MIGRATION_PROPOSAL.md) and [migration_proposal.sql](migration_proposal.sql):

    ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL AFTER full_name;

The test migration left all seven old accounts with NULL addresses and preserved every original account field. No table, index, release view, password, preference or dataset backfill is proposed. MariaDB DDL can briefly lock the table and commits independently; schema approval is required.

The protected backup reference and initial checksums are in [PROTECTED_BACKUP_REFERENCE.md](PROTECTED_BACKUP_REFERENCE.md) and [integrity_baseline.json](integrity_baseline.json). The live schema remains unchanged.

## Security and privacy

Parameterized SQL, authenticated owner checks, CSRF, server validation, row locks, unique-email enforcement, escaped templates and no-store private responses are maintained. Private addresses are selected only for the current user's Profile and are not put in the signed cookie, URLs, public analytics or recommendation scoring.

Privacy Policy wording now describes address collection, private profile use and correction, and password verification for email changes. No legal-compliance certification is claimed.

The password/session choices were checked against [OWASP authentication guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html). Template escaping and CSRF handling were reviewed against [Flask security documentation](https://flask.palletsprojects.com/en/stable/web-security/), accessed 27 November 2026. These sources inform the implementation, not a claim that the academic application satisfies every production security requirement.

## Files prepared

All files are staged with original relative structure in proposed_files/. Exact diffs are in code_changes.patch; original/candidate hashes are in modified_files.csv.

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

The isolated runnable copy is test_app/. app.py, module_data.py, onboarding.py, system_modules.css and base_auth.css were inspected and do not need modification. Existing bank logos remain untouched.

## Testing results

- Final functional/security/regression tests: **53 passed, 0 failed, 0 skipped**.
- Final browser checks: **59 passed, 0 failed**.
- Live integrity/artifact checks: **21 passed, 0 failed**.
- Isolated migration preserved seven complete original account records and left all addresses NULL.
- 24 before/after screenshots use fictional accounts and disposable databases.
- All temporary enhancement databases were removed.

The 53 unique automated cases include 34 enhancement-specific cases, one existing authentication end-to-end regression and 18 recommendation-engine scenarios. They cover every requested registration/profile/password/CSRF/isolation/onboarding synchronization category. The initial test harness had three fixture/setup failures; corrected fixtures were rerun successfully. That initial result is retained as validation/test_results_initial.json. Final results are validation/test_results.json.

Browser scope and external-asset limitations are documented in [BROWSER_TESTING_RESULTS.md](BROWSER_TESTING_RESULTS.md).

## Before/after live integrity

Users: **7 → 7**. Preferences: **2 → 2**. Saved banks: **1 → 1**.

All existing account/password/preference rows and all 36 tables/six views retain their baseline fingerprints. All preexisting file checksums match, including 36 Phase 9 files, 143 dataset files, all 12 bank logos and prior protected backups. The only new file outside this enhancement directory is the authorized protected backup.

No live account action, schema migration, operational promotion or banking-data change was performed. Phase 9B has not started.

## Remaining limitations and approval

The enhancement is not yet active on /register or /profile in the live project. The user must approve the one-column migration before code requiring address is deployed. All implementation/testing preparation is complete and reviewable.

A verified email-delivery/ownership-confirmation workflow, MFA, distributed login throttling, a comprehensive breached-password corpus and additional browser engines are outside this request. Email changes use the required current-password verification. Address validation checks format/length, not proof of residency.

After approval, scripts/apply_after_approval.py --apply-approved verifies the protected backup, unchanged live baseline and exact candidate hashes before applying only this column and the eleven reviewed files. Do not run it without explicit user approval. Restart the local server, run read-only preservation/smoke checks, and update this report with deployment results.

[ROLLBACK.md](ROLLBACK.md) preserves account data and normally retains the harmless nullable column rather than dropping any newly entered addresses. No rollback was executed.
