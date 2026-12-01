# Responsive, FAQ search and accordion validation

Browsers: Edg/158.0.4370.45 and Chrome/158.0.8127.37; fresh temporary profiles, no user's browser session reused.

Both browsers: 1920×1080,1366×768,768×1024,390×844,360×800. Before: Edge at the same five sizes. All main/nested data-help-card computed backgrounds are white. Desktop category grid is3columns, tablet2, mobile1. Search/filter/answer/guide content wraps, native focus remains visible and no document overflow was detected, initially or after interactions.

| Interactive subset | Result | Actual artifact |
|---|---|---|
| Search | 200 passed / 0 failed | [Search](validation/search_results.json) |
| Categories | 130 passed / 0 failed | [Categories](validation/category_results.json) |
| Accordion | 50 passed / 0 failed | [Accordion](validation/accordion_results.json) |
| Navigation/focus | 36 passed / 0 failed | [Navigation](validation/navigation_results.json) |
| Responsive | 100 passed / 0 failed | [Responsive](validation/responsive_results.json) |

These are subsets of the516 total assertions in [after_browser.json](validation/after_browser.json), not separate additive suites. Before checks: 15 passed / 0 failed.

Search scenarios cover question/answer/category/keyword, case and whitespace, partial Haversine keyword, empty/whitespace, combined category+minimum, exact counts, no results, clear search preserving category, Clear Filters restoring52, text-only injection and unchanged location URL. All six filters, browse selected states/focus and default All pass. FAQ default/expand/collapse/icon/Enter/Space/after-filter association states pass. Guide details also expand/collapse.

The initial browser result retained in browser_initial_attempt.json had496pass/20fail. The driver sent Enter keyDown/keyUp without carriage-return character data, so native buttons did not activate. A focused keyboard probe confirmed that full native Enter input and Space click activation behave correctly. The corrected driver sends the proper character; no application keyboard shim or duplicate listener was added.

The screenshot set contains28 PNGs:5before,10after full-page,13details/states. It includes intro/search, categories, FAQ, expanded FAQ, filtering, search result, no result, guides, recommendation flow, troubleshooting, missing-support state, About and legal. [All dimensions/hashes](screenshot_inventory.csv). Desktop introduction/filter and full mobile360 captures were visually reviewed. No private account, GPS or banking details are captured.

## Existing icon dependency

Tests cache exactly the already pinned Remix Icon4.6.0 CSS/font and license under test_assets, with original URL/hash manifest. A test-only WSGI fixture replaces existing remote icon references solely in test responses; application templates/URLs are untouched. All used classes/glyphs render under that version. External network is blocked in reproducible captures; these results do not certify live CDN or map-provider delivery. No new runtime dependency/icon library was installed.

There was no physical touch-device or screen-reader user study. JavaScript is needed for FAQ search/filter/custom accordion; the page includes a noscript explanation and native expandable guides/troubleshooting/navigation remain available. No cloud/paid API, browser security bypass or external support service is required.
