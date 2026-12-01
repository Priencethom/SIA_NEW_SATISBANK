# Local startup and repeatability

Keep the existing local MariaDB/XAMPP and Python configuration. No new requirements, environment file, cloud deployment or paid service is needed. Run from New_Satisbank:

    python app.py

Alternatively the scoped launcher verifies this template and binds loopback without debugger/reloader:

    python database/enhancements/help_center_redesign/scripts/serve_help.py --port 5000

Open /help-support through the unchanged sidebar help action. The existing guest flow can view/search/filter/expand without a personal account. Profile and Bookmarks require sign-in; incomplete onboarding and stale sessions retain their original guards.

Optional support: set SATISBANK_SUPPORT_EMAIL to an actual authorized project email before restarting. It is loaded into app.config SUPPORT_EMAIL. Missing/invalid values show the unavailable message and no button; no fake default is provided. Mailto opens the user's configured email application and does not send email automatically.

Both existing local ports5000/5001 were refreshed only after exact SatisBank source identification; ten actual guest/startup checks pass. Requests emitted an existing dependency compatibility warning but all local HTTP checks succeeded; no dependency versions changed.

Repeat validation in the original Windows user context:

    python database/enhancements/help_center_redesign/scripts/functional_tests.py
    python database/enhancements/help_center_redesign/scripts/browser_tests.py
    python database/enhancements/help_center_redesign/scripts/guide_navigation.py
    python database/enhancements/help_center_redesign/scripts/check_local.py
    python database/enhancements/help_center_redesign/scripts/verify_integrity.py

Run sequentially. Functional tests create/drop only a uniquely named disposable restore using the verified user-scoped protected backup. They cannot decrypt under another elevated Windows identity. Test credentials/config examples are temporary and never real support contacts. Do not print private rows, backup contents, secrets or browser cookies.

Do not recapture the historical pre-edit baseline or before screenshots from the new page. No recleaning/import, verification update, real user mutation or Phase9 work is needed. Browser tests use fresh temporary profiles and a test-only cache of existing pinned icons; the normal app source continues to use its existing icon delivery.

After future legitimate data changes, compare against an appropriately authorized new baseline rather than rewriting this historical one or treating valid new records as defects.
