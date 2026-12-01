# Local configuration and reproducible tests

Normal runtime uses the existing Flask/MariaDB architecture. Current live persistence is disabled: SATISBANK_NOTIFICATIONS_ENABLED is unset/false and no notifications table exists. Guests see a sign-in prompt; authenticated retrieval is unavailable pending approved storage, not fake empty history.

After explicit schema approval, create/verify a fresh protected backup, apply only the reviewed DDL, verify all pre-existing data/schema, set SATISBANK_NOTIFICATIONS_ENABLED=1 and restart the local app. This flag is deliberate activation, not permission for automatic migration. The five tested account types then queue actual future successful events. No historical welcome backfill or banking-evidence alerts occur.

Existing local ports5000/5001 serve the updated component/assets and retain guest access guards. Scoped launcher scripts/serve_notifications.py uses loopback, no debugger/reloader; refresh_local.py stops only exact recognized SatisBank sources on those ports and leaves DB/unrelated processes running.

In the original Windows user context, from New_Satisbank, run sequentially:

    python database/enhancements/notification_dropdown/scripts/functional_tests.py
    python database/enhancements/notification_dropdown/scripts/run_regressions.py
    python database/enhancements/notification_dropdown/scripts/browser_tests.py
    python database/enhancements/notification_dropdown/scripts/check_local.py
    python database/enhancements/notification_dropdown/scripts/verify_integrity.py

Mutation tests require the user-scoped protected backup and create/drop only uniquely named disposable restores; never use another elevated identity or a live DB as a fixture. Do not rerun snapshot capture or before captures against the redesigned source. Test config patches affect only their process, not the live environment. No password, hash, secret, session cookie, protected SQL or private account rows should be printed.

Keep the confirmed dataset-path reconciliation separate from Task2 edits. Future legitimate data changes require an appropriately new baseline, not rewriting this historical one. No Phase9 work, data promotion, notification screen, external service or paid/cloud deployment is needed.
