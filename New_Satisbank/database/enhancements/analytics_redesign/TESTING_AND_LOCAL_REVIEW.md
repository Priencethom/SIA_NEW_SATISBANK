# Testing and local review

Current local review: http://127.0.0.1:5000/analytics and http://127.0.0.1:5001/analytics. Sign in or use the existing Guest flow. Do not alter live accounts for review. Use the explicit Synthetic Demonstration Mode disclosure to inspect the existing demo cohort; Reset returns to genuine-source defaults.

From the New_Satisbank directory:

    python database/enhancements/analytics_redesign/scripts/run_analytics.py after
    python database/enhancements/analytics_redesign/scripts/run_regressions.py
    python database/enhancements/analytics_redesign/scripts/audit_catalogs.py
    python database/enhancements/analytics_redesign/scripts/audit_sources.py
    python database/enhancements/analytics_redesign/scripts/local_smoke.py
    python database/enhancements/analytics_redesign/scripts/verify_integrity.py
    python database/enhancements/analytics_redesign/scripts/finalize_report.py

The first two runners restore the protected baseline into unique satisbank_rp_test_* databases and drop them in finally blocks. Account registration, profile, password, preferences and recommendation modification tests run there only. Fictional research adapters exist solely in process memory and are visibly labelled in populated screenshots. Neither live research nor cloned original user accounts are modified for screenshot setup; a separate fictional review account is used.

The backup must already exist, the same Windows account must be able to decrypt it, and local MariaDB must permit disposable test databases. snapshot_analytics.py is a one-time capture that refuses to overwrite the existing baseline; do not run it to restart the phase. Existing environment helpers supply the local database settings without embedding credentials in these guides.

Browser checks use installed Microsoft Edge headless, a fresh disposable profile and CDP. Existing browser_dashboard helpers are reused, including cleanup. Five viewport sizes are exercised. External HTTPS font/icon requests are intentionally blocked by the inherited test harness: screenshots use the existing fallback font and may show empty Remix Icon containers. Header/sidebar icon markup was preserved. No Safari, Firefox, assistive-technology lab or physical touch-device execution is claimed; native controls and responsive layout were tested in Edge.

Screenshots: before/ (15 original states), after/ (15 redesigned states), populated/ (5 clearly fictional states). Wide tables scroll inside their card. App reviews and bank series expose all eligible groups by bounded internal scrolling.

server_5000.log and server_5001.log are local runtime logs, not research evidence. The reload helper validates the exact intended checkout path of every listener before restarting its existing local ports. During final review, a stale direct IDE app.py instance also held port 5000; it was verified against this root and replaced with one current launcher per port. This fixed an otherwise stale 500 response. These launchers run with debugger/reloader disabled and hidden windows.

Actual JSON test results and the unmodified legacy regression runner output are in validation/. No requirement file or runtime dependency was changed. The scoped Bootstrap grid excerpt's original MIT license is included.
