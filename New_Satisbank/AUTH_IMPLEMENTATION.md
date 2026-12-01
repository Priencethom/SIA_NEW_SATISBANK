# Authentication and onboarding implementation

Implemented 26 November 2026 in the existing New_Satisbank Flask application.

## Final folders

```text
templates/auth/
  base_auth.html
  forgot_password.html
  login.html
  privacy_policy.html
  register.html
  survey.html
  terms_and_conditions.html
static/css/auth/
  base_auth.css
  forgot_password.css
  legal.css
  login.css
  register.css
  survey.css
```

All seven templates and six stylesheets were populated or replaced. No reset_password template or stylesheet was created. No existing files were removed.

Additional files: auth.py isolates account routes without creating a second database connection configuration; static/js/auth.js centralizes interactive controls; migrate_auth.py safely adds schema fields; requirements.txt lists runtime dependencies; test_auth.py exercises the real database with a temporary dummy account; .gitignore excludes local account backups. Modified app.py integrates auth and guest navigation; base.html displays guest and operation messages; Profile exposes preference editing; Recommendations displays catalog service matches.

## Interface and behavior

Shared Jinja layout follows the supplied screenshot: 52/48 desktop split, dark blue branding, four glass cards, abstract geometry, raised light cards, inset inputs, and blue raised buttons. Existing #075cff blue, logo1.png and Remix Icons are reused. Mobile collapses branding to the identity bar. Labels, keyboard focus, reduced motion, status messages, password toggles, strength feedback, and submission states are included.

Registration validates email, password length, confirmation and agreement on the server. Login checks password hashes and preserves database-assigned roles. Remember me uses Flask permanent signed sessions. Guests access public views while personal endpoints redirect to sign-in with an explanatory message. Incomplete accounts must finish onboarding. Logout clears the session.

The four-step questionnaire validates each step, supports conditional searchable multiple bank selection, preserves answers while navigating, displays progress and review, and stores responses in a separate user_preferences table. Profile links to the same form to update responses. Services come from BANKS, the existing bank_data.py catalog. Recommendations filter catalog banks by selected services without altering rankings. Importance and accessibility are stored but not scored because the existing catalog lacks verified comparable data for these dimensions. Dashboard and analytics algorithms/datasets were preserved, including their pre-existing demonstration placeholders.

## Database migration and existing users

The additive migration was applied successfully to the local satisbank_new database and rerun successfully. Three pre-existing users were preserved. New fields: email (nullable unique), full_name, terms_accepted_at, onboarding_completed, session_version, is_demo, updated_at. user_preferences has a user foreign key, one JSON response record per user and an update timestamp. Existing clear-text passwords were converted to Werkzeug hashes; existing names, roles and IDs were retained.

A recovery snapshot exists at .local-backups/users-before-auth.json. It contains user information with passwords converted to hashes; restrict access and do not publish it. MySQL DDL commits implicitly: back up before running migration on any other database. The migration can be rerun and never deletes user records. It does not assign invented email addresses or fabricate terms acceptance. The operator must assign verified emails to legacy accounts before email sign-in works. Fresh registrations work immediately.

## Security and demonstration recovery

Parameterized SQL, Jinja escaping, CSRF tokens on all POST forms, password hashing, backend option validation, backend guest restrictions, HttpOnly/SameSite cookies and no-store auth responses are implemented. Session versions invalidate prior sessions after password reset. Set SATISBANK_SECRET_KEY to a persistent random secret for stable sessions across restarts; otherwise a random process-local key is used. Set SATISBANK_HTTPS=1 only when serving HTTPS.

Recovery is disabled by default. For dummy accounts only, set SATISBANK_DEMO_MODE=1 and SATISBANK_DEMO_EMAILS to a comma-separated allowlist, AND mark those records is_demo=1 in MySQL. Both the environment allowlist and database flag are required. This reset does not verify ownership and must never be enabled for real accounts. No SMTP, OTP, reset links or verification services are used.

## Run locally (PowerShell)

```powershell
cd New_Satisbank
python -m pip install -r requirements.txt
# Import satisbank_new.sql only for a NEW database; never reimport over existing data.
# Configure the existing DB_CONFIG in app.py for your local MySQL instance.
python migrate_auth.py
$env:SATISBANK_SECRET_KEY = 'replace-with-a-long-random-local-secret'
python app.py
```

Visit http://127.0.0.1:5000/login. The existing debug launch is intended for local development only.

## Validation

Passed Python compilation, JavaScript syntax check, public template rendering and an integration test against local MySQL. The test creates and removes one temporary account and covers guest public routes, protected routes, CSRF rejection, registration, password mismatch, duplicate email, invalid credentials, hashed password storage, Remember me, incomplete onboarding redirect, form rendering, invalid survey, complete survey persistence, profile, and explicitly enabled dummy reset followed by sign-in with the new password. Migration rerun also passed. Recovery-disabled behavior was checked in a separate process with demonstration environment variables unset.

Run: python test_auth.py (requires the migrated local MySQL database). The test does not delete existing users.

Responsive breakpoints were implemented for desktop, tablet and mobile, but browser screenshots, console checks, keyboard interaction and measurements at 1920, 1440, 1366, 1024, 768, 390 and 360 pixels were NOT executed because browser automation is unavailable. These remain manual checks. The external Remix Icon CDN needs internet; the system font stack works offline. This is an academic implementation, not a production security audit or legal compliance assessment.

Decisions: separate auth.py for maintainability; existing catalog for banks/services; profile reuses onboarding for edits; conservative service matching rather than invented ratings; legacy email assignment is left to the operator to avoid changing account identity without evidence.
