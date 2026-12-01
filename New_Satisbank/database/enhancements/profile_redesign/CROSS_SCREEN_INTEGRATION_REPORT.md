# Cross-screen integration validation

Completed 2026-11-28 (Asia/Taipei).

Registration remains unchanged and Profile reads the same registered name/email/address. Existing login authenticates the updated verified login email and password. Dashboard retrieves the current full name for its dynamic greeting. Current Profile account label data updates from the server response using the unchanged shared header component.

The existing questionnaire edits the same preference row. Profile, Dashboard, Recommendations and Comparison consume the same latest reader/engine inputs; scoring/weights/thresholds are unchanged. The original wizard's conditional/exclusive/review/save flow works in Edge and Chrome and returns to Profile after explicit saving. Abandoning edits preserves prior preferences.

Bookmarks and saved comparisons are independent and preserved. All Bookmarks, Nearby, Bank Profile, Dashboard, Comparison, Analytics and Recommendations design/source files remain unchanged. No real-time service, WebSocket, new table or separate identity store was added.

[Actual browser greeting/wizard checks](validation/browser_interactions.json), [reader/engine integration](validation/functional_results.json), [regressions](validation/regression_cases.json), [preservation](validation/integrity_after.json).
