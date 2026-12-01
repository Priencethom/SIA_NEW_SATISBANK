# Cross-screen bookmark synchronization

Completed 2026-11-28 (Asia/Taipei).

All supported bank actions share sb_saved_banks; all saved configurations share sb_saved_comparisons.

| Screen | Integration and validation |
|---|---|
| Dashboard | Existing save form retained, canonical saved-ID read added, pending submission guard; saved icon links to Bookmarks for confirmed management. No KPI/chart/design change. |
| Bank Profile | Existing toggle uses same record, outlined/filled state, tooltip and pending/server feedback. |
| Recommendations | Existing toggle uses same record, updated tooltip/messages and pending lock. Existing recommendation engine/filter results unchanged. |
| Comparison | Existing explicit Save control recognizes stored configuration, locks pending saves, offers direct Saved Comparisons link, preserves duplicate configuration. |
| Bookmarks | Owner-only cards/counts/search, Profile navigation, original comparison restoration and confirmed relationship/configuration removal. |

Page load/revisit refresh is sufficient; bookmark-related pageshow handlers reload restored browser-cache pages. Tabs do not require reauthentication. No WebSocket, polling service or extra persistence layer was added.

[Browser integration cases](validation/browser_interactions.json), [functional persistence and logout/login](validation/functional_results.json).
