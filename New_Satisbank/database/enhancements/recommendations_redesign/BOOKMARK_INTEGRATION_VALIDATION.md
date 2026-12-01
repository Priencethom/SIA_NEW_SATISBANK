# Bookmarks and Saved Banks

Cards use the existing sb_saved_banks structure through module_data.saved_banks and change_saved_bank. No new table or browser-only bookmark store exists. Recommendations POST validates one canonical bank and save/remove action; owner comes only from the authenticated session. Existing global CSRF/session/version protections remain active.

Save is idempotent through the existing unique-key UPSERT. Remove deletes only the current account/bank pair. Query/form-supplied user IDs do not select an owner. A guest cannot modify bookmarks. Invalid bank/action and missing CSRF are rejected.

The upper-right control reflects the actual database state with outline/filled icon and aria-pressed. Native POST/redirect remains the fallback; progressive fetch refreshes current cards and provides the exact requested feedback:
“Bank added to Saved Banks.”
“Bank removed from Saved Banks.”

The browser integration uncovered a native HTML form pitfall: the hidden input named action shadows form.action. JavaScript now reads getAttribute("action") for the submission URL. The storage field and backend action semantics are preserved.

Tests cover save twice/one row, remove, restored button state, Saved Banks/Profile integration, cross-account attempts, CSRF and native/AJAX submissions. All writes use disposable restored databases. Existing live saved records remain unchanged.
