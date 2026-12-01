# Modified and new application files

Completed 2026-11-28 (Asia/Taipei).

| Application path | Change | Purpose |
|---|---|---|
| [auth.py](../../../auth.py) | modified | Bookmarks-specific early database failure page only |
| [modules.py](../../../modules.py) | modified | Bookmarks route, owner/input validation and save feedback; other routes preserved |
| [module_data.py](../../../module_data.py) | modified | Reuse saved-bank read with creation timestamp/epoch and recent-first ordering |
| [comparison_store.py](../../../comparison_store.py) | modified | Idempotent duplicate preserving original order/date/name, creation-date ordering |
| [comparison_data.py](../../../comparison_data.py) | modified | Current configuration saved-state detection |
| [dashboard_data.py](../../../dashboard_data.py) | modified | Existing Dashboard action reads the same saved-bank IDs |
| [templates/1-dashboard/dashboard.html](../../../templates/1-dashboard/dashboard.html) | modified | Existing bookmark action saved icon/manage link only |
| [templates/2-comparison/comparison.html](../../../templates/2-comparison/comparison.html) | modified | Existing Save Comparison confirmed state and View Bookmarks link |
| [templates/4-recommendations/recommendations.html](../../../templates/4-recommendations/recommendations.html) | modified | Bookmark tooltip labels only |
| [templates/5-bankInfo/_profile_panel.html](../../../templates/5-bankInfo/_profile_panel.html) | modified | Bookmark labels and action-feedback target only; branch map link preserved |
| [templates/6-general/saveBanks.html](../../../templates/6-general/saveBanks.html) | modified | Main Bookmarks content redesign |
| [static/js/bank_profile.js](../../../static/js/bank_profile.js) | modified | Pending bookmark lock, confirmed feedback and revisit refresh |
| [static/js/comparison.js](../../../static/js/comparison.js) | modified | Pending comparison lock and revisit refresh |
| [static/js/dashboard.js](../../../static/js/dashboard.js) | modified | Existing save-form duplicate guard and revisit refresh |
| [static/js/recommendations.js](../../../static/js/recommendations.js) | modified | Pending bookmark lock, requested feedback and revisit refresh |
| [bookmarks_data.py](../../../bookmarks_data.py) | new | Private view model, timestamps and evidence-gated metadata |
| [templates/6-general/bookmark_unavailable.html](../../../templates/6-general/bookmark_unavailable.html) | new | Clear retained unavailable configuration state |
| [static/js/bookmarks.js](../../../static/js/bookmarks.js) | new | Tabs, own-record search, white native dialog and protected removal |
| [static/css/6-general/bookmarks.css](../../../static/css/6-general/bookmarks.css) | new | Page-scoped white Soft UI |

Actual application files remain in their normal project paths. Before/after SHA-256, sizes and integration reasons are in [modified_file_inventory.csv](modified_file_inventory.csv). This documentation directory does not contain credential files or decrypted backup contents.
