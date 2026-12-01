# Saved comparison restoration validation

Completed 2026-11-28 (Asia/Taipei).

Open Comparison points to the existing /comparison?open=ID route. The route filters by authenticated owner before loading bank_1/2/3 and service ID. It then restores the original ordered repeated bank query parameters and canonical service selection and automatically renders results using current data and the existing recommendation engine/preferences.

Foreign account IDs return opaque 404 responses. Missing or invalid saved canonical selections produce a clear Saved Comparison Unavailable page, list the retained original identifiers, and offer explicit adjustment or return to Bookmarks. No saved bank or service is silently substituted and the saved record is retained. Canonical identities with missing eligible facts remain valid selections with normal unavailable-data panels.

Two-bank, three-bank, All Services, specific-category, saved-button state, post-removal unsaved state and unavailable-selection cases passed.
[Actual route cases](validation/functional_results.json), [actual browser restore](validation/browser_interactions.json).
