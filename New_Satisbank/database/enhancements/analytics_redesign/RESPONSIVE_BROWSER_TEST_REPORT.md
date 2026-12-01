# Responsive browser validation

Fresh-profile Microsoft Edge headless completed **122 redesigned-state/interaction assertions** and **35 fictional populated-layout assertions**, all passing.

Five viewports: 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. Every verified/synthetic/BSP screen has all 13 sections, pure white main cards, 44 default bank choices, 18 service choices, keyboard focus and no page-level horizontal overflow. Notification behavior is preserved. Native table/card scrolling handles wide/detailed content.

Interaction checks cover bank alias search, Apply/Reset, retained selection, supported and explained unsupported filters, explicit demo activation/deactivation, prospective actual-rating exclusion, independent review count, metric switching, Back navigation, stale-result hiding, error/retry and duplicate-ID/runtime-error checks.

Fictional populated screenshots exercise distributions, respondent doughnut, bank bars, descriptive/service tables, reviews, sentiment and a compatible multi-year line. Every such screenshot has a prominent FICTIONAL TEST FIXTURES ONLY warning; no fictional research is stored in a database.

There are 15 matching before screenshots, 15 after screenshots and 5 populated screenshots. Header/sidebar source/DOM/style/geometry preservation and explained rendering differences are separately documented in HEADER_SIDEBAR_PRESERVATION.md.

The inherited browser harness blocks external HTTPS font/icon resources. Fallback fonts/empty icon containers may appear in screenshots while the original icon markup is unchanged. No Firefox/Safari, physical mobile or screen-reader execution is claimed.
