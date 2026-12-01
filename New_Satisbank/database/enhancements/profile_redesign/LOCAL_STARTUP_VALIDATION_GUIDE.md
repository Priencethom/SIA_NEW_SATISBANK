# Local startup and validation

Completed 2026-11-28 (Asia/Taipei).

Existing local Flask processes were refreshed only after verifying exact SatisBank app/launcher paths on loopback ports 5000/5001; see [local_refresh.json](validation/local_refresh.json).

From New_Satisbank with existing XAMPP MariaDB/local configuration:
python database/enhancements/profile_redesign/scripts/serve_profile.py --port 5000
Open http://localhost:5000/login and use the unchanged Profile sidebar link. The content headline is My Profile. Port 5001 is also refreshed. Normal app.py startup uses the same source. Existing session policy may require sign-in again after restart.

Useful validation commands:
python database/enhancements/profile_redesign/scripts/functional_tests.py
python database/enhancements/profile_redesign/scripts/browser_interactions.py
python database/enhancements/profile_redesign/scripts/run_regressions.py
python database/enhancements/profile_redesign/scripts/capture_profile.py after
python database/enhancements/profile_redesign/scripts/supplemental_checks.py
python database/enhancements/profile_redesign/scripts/verify_integrity.py
python database/enhancements/profile_redesign/scripts/verify_deliverables.py

Do not recapture the original baseline or overwrite before evidence. apply_integration.py/adapt_regressions.py are guarded one-time preparation records, not repeated deployment commands. Mutation tests enforce unique disposable databases and temporary accounts; no fixture belongs in the live database. Supplemental checks expect the refreshed local ports and use only anonymous/static live GETs.

No new runtime dependency, paid API, cloud host, external identity/avatar/address service or second database server is required. Browser testing uses the existing websocket-client/BeautifulSoup4 tooling and installed Edge/Chrome.
