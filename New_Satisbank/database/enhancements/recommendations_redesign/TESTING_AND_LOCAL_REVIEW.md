# Reproduce and review

Review http://127.0.0.1:5000/recommendations or http://127.0.0.1:5001/recommendations. Sign in to view your own saved preferences, or use the existing Guest flow. Current live eligible bank/recommendation counts are zero. There is no production synthetic Recommendations mode.

From New_Satisbank:

    python database/enhancements/recommendations_redesign/scripts/run_recommendations.py after
    python database/enhancements/recommendations_redesign/scripts/run_regressions.py
    python database/enhancements/recommendations_redesign/scripts/audit_catalogs.py
    python database/enhancements/recommendations_redesign/scripts/audit_sources.py
    python -m unittest test_template_encoding -v
    python database/enhancements/recommendations_redesign/scripts/local_smoke.py
    python database/enhancements/recommendations_redesign/scripts/verify_integrity.py
    python database/enhancements/recommendations_redesign/scripts/finalize_report.py

The original protected snapshot must already exist and be decryptable by the same Windows identity. snapshot_recommendations.py is a one-time capture that refuses overwrites; do not restart it. Mutating tests restore only to unique satisbank_rp_test_* databases and drop them in finally blocks. They create fictional review accounts, not edits to cloned original people. Research fixtures remain in memory.

Before/after screenshots show the live data-availability state reproduced on an isolated current snapshot, with fictional Existing/Prospective accounts and Guest. Populated screenshots are explicitly fictional; live_empty screenshots use the actual database only as a guest, without account/profile/preference writes. The original records are never exported into screenshots.

Fresh Microsoft Edge headless checks cover 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. The inherited harness blocks external HTTPS font/icon requests, so fallback fonts/empty icon containers may appear. Native controls, keyboard and click/hover tooltip behavior were tested; no physical-device, Safari/Firefox or screen-reader laboratory certification is claimed.

Existing profile/registration/auth/engine test definitions were loaded unchanged in a fresh subprocess, with test database settings supplied through the existing environment. No credential is embedded in these guides. requirements.txt is unchanged. The local Bootstrap grid uses its included MIT license.

Local refresh verifies the exact intended checkout of every listener before stopping it, then starts only its existing ports with debugger/reloader disabled and hidden windows. Logs stay in this new enhancement directory. No historical launcher/report is rewritten. All 31 requested deliverable categories are mapped by the main report, supporting reports, source_files/, screenshots/ and case-level validation results.
