# Saved bank database integration

Completed 2026-11-28 (Asia/Taipei).

The existing module_data.saved_banks reader and change_saved_bank mutation are reused. The read now returns actual created_at and UNIX_TIMESTAMP(created_at), sorts recent creation first, and keeps identity lookup optional rather than discarding a saved relationship if descriptive identity data is absent. The timestamp epoch provides correct UTC+08:00 formatting independent of the DB session time zone.

Every read/delete binds session user ID. Saving uses the existing unique user-bank key and idempotent SQL; removal deletes the relationship only. Actual timestamps survive duplicates and logout/login. Existing two live saved relationships and all seven accounts remain unchanged.

All original consumers still use these same records. Dashboard's existing save action displays an outlined Save Bank icon when unsaved and a filled Bookmarked management link when saved; the management link opens Bookmarks for confirmed removal. Bank Profile and Recommendations preserve their existing toggle actions with pending locks and server-confirmed feedback. No new bookmark buttons were added to unrelated screens.

[Functional cases](validation/functional_results.json), [parallel requests](validation/concurrency_results.json), [cross-screen browser actions](validation/browser_interactions.json).
