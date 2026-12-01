# Responsive and component validation

Edg/158.0.4370.45 and Chrome/158.0.8127.37;1920×1080,1366×768,1280×720,768×1024,390×844,360×800. Fresh temporary profiles, no user browser sessions reused. [Actual checks](validation/browser_results.json): 334 passed / 0 failed.

Real persisted isolated events drive all counts/items. Tests cover page/open retrieval, default closed/no focusable panel, viewport fit/white surfaces, exact stable header/bell/avatar/main geometry on open, actual timestamp labels, icons, explicit read words/dots, All/Unread without side effects, individual POST/navigation/persistent read_at, Mark all global count, zero badge/action disabled, caught-up state, refresh persistence, native Enter/Tab/Escape from inside/outside component and outside click.

Large history uses105actual profile updates plus registration/onboarding; global badge99+ is independent of20/40visible entries. Load more appends unique older records and list scrolls while title/filters stay fixed. Error/retry performs a real blocked/unblocked GET. A delayed actual isolated endpoint demonstrates loading. An empty account created while the feature was disabled remains empty without historical backfill. Disabled storage shows an unavailable error.

Panel overlays only:400pxdesktop, width constrained by24pxviewport margin, list maximum400px/available-height cap; it flips above the low mobile bell when needed. Header88pxheight and sidebar/main positions remain exact. No mobile header/sidebar redesign.

First harness result309/13 is retained. It compared intended bell background changes as geometry and used a stale107count after an actual prior read. Correct geometry fields/current independent DB count passed322; the additional Escape focus test yields334. Actual desktop/mobile images were visually reviewed.

Existing pinned Remix4.6.0CSS/font is cached only in test_assets with manifest/license. Normal application CDN URLs remain unchanged; remote CDN uptime is not certified. No physical-device or screen-reader study was performed.
