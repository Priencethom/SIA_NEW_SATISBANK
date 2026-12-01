# Local startup and repeatable validation

Use the existing Python/MariaDB environment and project root; requirements and connection configuration are unchanged. Use the existing normal local startup, or the scoped launcher:

    python database/enhancements/how_it_works_redesign/scripts/serve_how.py --port 5000

The launcher verifies the current template and binds loopback only, without debugger/reloader. Ports 5000 and 5001 were refreshed after exact source identification and both passed ten combined checks in validation/local_startup_results.json. Guest access uses the existing CSRF-protected guest route; no user account write is needed. Requests emitted an existing dependency compatibility warning in this environment but all local HTTP checks passed; no dependency versions were changed.

To repeat tests in the original Windows user context:

    python database/enhancements/how_it_works_redesign/scripts/functional_tests.py
    python database/enhancements/how_it_works_redesign/scripts/navigation_tests.py
    python database/enhancements/how_it_works_redesign/scripts/capture_how.py after
    python database/enhancements/how_it_works_redesign/scripts/check_local.py
    python database/enhancements/how_it_works_redesign/scripts/verify_integrity.py

Functional/navigation tests require the user-scoped protected backup and permission to create/drop a unique disposable test database through the already configured local DB connection. They restore and mutate test databases only. Do not execute under a different elevated Windows identity, which cannot decrypt this user's DPAPI backup. Do not recapture the baseline or regenerate before screenshots from the redesigned source. The before artifacts document the actual original UI.

Browser tests use temporary Edge/Chrome profiles and the existing pinned icon asset test cache, with external network blocked. Do not run overlapping instances of scripts which patch global test configuration. Their output contains only checks/counts; do not print backup contents, connection secrets, private rows or browser cookies.

The live integrity script is read-only. After any legitimate future data changes it should compare against a separately authorized later baseline, rather than rewriting this historical baseline or pretending new rows are defects.
