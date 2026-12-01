# Local startup and validation

Completed 2026-11-28 (Asia/Taipei).

From New_Satisbank, with the existing XAMPP MariaDB service running and existing protected local configuration:

- Start the application: python database/enhancements/nearby_banks_redesign/scripts/serve_nearby.py --port 5000
- Open http://localhost:5000/login, use guest/sign in, then open /nearby-banks.
- Detect My Location requires browser permission; manual city selection requires none.
- Normal geographic tiles/directions need internet; Leaflet assets are local.
- No paid credentials, cloud deployment or new database schema is required.

Reproducible validation commands (Python uses existing Flask/MySQL dependencies; browser harness additionally uses websocket-client, BeautifulSoup4 and Pillow; Node is needed for the pure JS checks):
python database/enhancements/nearby_banks_redesign/scripts/run_functional.py
python database/enhancements/nearby_banks_redesign/scripts/run_populated.py
python database/enhancements/nearby_banks_redesign/scripts/sql_integration.py
python database/enhancements/nearby_banks_redesign/scripts/run_regressions.py
python -m unittest test_template_encoding -v
python database/enhancements/nearby_banks_redesign/scripts/verify_integrity.py

Use run_nearby.py after only when recapturing responsive evidence is warranted. **Do not run snapshot_nearby.py capture again or overwrite the before evidence.** The original backup is user-scoped DPAPI; run isolated tests in that Windows context. The optional online_map_check.py is a single initial-view diagnostic, not a sweep or load test. Supplemental checks expect the existing local 5000/5001 launchers; adjust only their test target ports if intentionally using another port.

Test scripts that mutate records guard a unique satisbank_rp_test_ database and drop it in finally. No isolated fixture server is a production feature.
