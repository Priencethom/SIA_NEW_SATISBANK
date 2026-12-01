# Responsive and browser validation

Completed 2026-11-28 (Asia/Taipei). Edge Edg/158.0.4370.45 and Chrome Chrome/158.0.8127.37 used fresh temporary browser profiles; no user browser session data was reused.

| Viewport | Before | After |
|---|---|---|
| 1920×1080 | Edge | Edge + Chrome |
| 1366×768 | Edge | Edge + Chrome |
| 768×1024 | Edge | Edge + Chrome |
| 390×844 | Edge | Edge + Chrome |
| 360×800 | Edge | Edge + Chrome |

Final before suite: 15 passed / 0 failed. After suite: 100 passed / 0 failed. Native keyboard/navigation suite: 33 passed / 0 failed. [After actual results](validation/after_browser.json), [navigation](validation/navigation_results.json), [screenshots](screenshot_inventory.csv).

At each after combination, checks cover standards document structure, no horizontal overflow, all white main/nested cards, all 16 requirements, eight actual anchor cards, labelled illustration cards, supported icon glyphs, unique IDs and vertical mobile process flow. Actual functional DOM checks also verify metadata/styles are inside head with one DOCTYPE, no page script/forms, source categories, statuses, research dimensions and actual config.

Desktop uses compact multiple-column content grids, four module columns when space permits and six process columns on wide screens. Standard desktop uses three process columns; tablet uses reduced grids; mobile uses a single vertical flow with down arrows. Text/table content wraps rather than forcing document overflow. Full-page captures intentionally include the existing mobile header/sidebar layout; no shared layout redesign was authorized.

The screenshot set contains five before captures, ten after full-page captures and twelve detailed section captures at 1366px, including introduction, getting started, exploration, sources, preferences/research, satisfaction, matching, process, scores, privacy, limitations and disclaimer. Full desktop scores and mobile content were visually reviewed. No actual account or private data appears in screenshots.

## Icon delivery limitation and reproducible fixture

The initial remote-font attempt (validation/before_cdn_attempt.json) had 10 passes and 5 font-delivery failures. Those results are retained. The project already uses a pinned Remix Icon 4.6.0 CSS/font alongside its existing shared icon links. Exact public assets and license were cached solely under test_assets, with verified version header, wOF2 signature and hashes in validation/icon_asset_manifest.json.

During capture only, icon_fixture.py rewrites existing icon URLs in WSGI responses to serve this exact test cache. It does not alter any application source or install a runtime library. All normal external requests are blocked in reproducible tests. The original before UI and final after UI use the same cache. All new classes exist and render with this existing version. These captures certify layout/glyph compatibility, not remote CDN reliability. The unchanged runtime icon URLs still require their existing network delivery.

Initial navigation harness results are retained in validation/navigation_initial_attempt.json. Requiring h1 on the existing Dashboard was incorrect, and :focus-visible must be tested after real Tab input. Corrected native interaction tests pass without changes to Dashboard or shared focus rules.

No physical-device touch study, screen-reader user study or remote provider outage guarantee is claimed. No banking/map/research availability was fabricated to improve screenshots.
