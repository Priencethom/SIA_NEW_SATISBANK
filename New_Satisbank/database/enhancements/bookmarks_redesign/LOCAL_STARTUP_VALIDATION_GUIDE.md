# Local startup and repeatable validation

Completed 2026-11-28 (Asia/Taipei).

The verified local Flask checkout was refreshed on ports 5000/5001 after identifying the exact SatisBank app/launcher command paths. See [local_refresh.json](validation/local_refresh.json). No unrelated service or database service was stopped.

Start from New_Satisbank with existing XAMPP MariaDB/configuration:
python database/enhancements/bookmarks_redesign/scripts/serve_bookmarks.py --port 5000
Open http://localhost:5000/login, sign in with an existing account, then use the unchanged Save Banks sidebar item. The content headline is Bookmarks. The alternate verified port is 5001. A normal app.py start also uses the same updated source.

No paid API, cloud hosting, external bookmark service, extra database or new runtime dependency is required. Use the existing Python/Flask/MySQL environment. Browser validation additionally uses existing websocket-client/BeautifulSoup4 and installed Edge/Chrome; Node is used for syntax checks.

Repeat only checks needed after changes:
python database/enhancements/bookmarks_redesign/scripts/functional_tests.py
python database/enhancements/bookmarks_redesign/scripts/browser_interactions.py
python database/enhancements/bookmarks_redesign/scripts/concurrency_checks.py
python database/enhancements/bookmarks_redesign/scripts/run_regressions.py
python database/enhancements/bookmarks_redesign/scripts/capture_bookmarks.py after
python database/enhancements/bookmarks_redesign/scripts/verify_integrity.py
python database/enhancements/bookmarks_redesign/scripts/verify_deliverables.py

Do not rerun the fresh-baseline capture or overwrite before evidence. Do not rerun apply_integration.py/apply_cross_screen.py against already modified source; they are recorded one-time guarded edit scripts. Data mutation scripts enforce a unique disposable restored database; no test fixture belongs in the live database. Supplemental checks expect the two verified local ports and use only anonymous/static live GETs.
