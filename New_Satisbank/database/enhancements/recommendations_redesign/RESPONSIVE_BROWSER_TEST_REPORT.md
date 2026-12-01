# Responsive and browser validation

Microsoft Edge headless completed 120 redesigned-state checks, 75 populated/interaction checks and 40 actual live guest empty-state checks, all passing.

Viewports: 1920x1080, 1366x768, 768x1024, 390x844, 360x800. Measured main-card backgrounds are pure white. No page-level horizontal overflow, bank-name/bookmark overlap or tooltip viewport overflow was found. Existing logo images load. Header/sidebar controls and standards-mode document structure are preserved.

Browser interaction covers approved alias search, case/partial matching, changed-filter stale-result hiding, Apply, service-filter score preservation, sorting, Reset, full-result pagination, Back, AJAX bookmark save/removal with exact feedback, one/two/three comparison selections, maximum enforcement, removal and actual existing Comparison prepopulation. Keyboard and click/touch-style tooltip activation and Escape work; native details expand.

Screenshots total 40: 15 matching before, 15 after (Existing/Prospective/Guest), 5 explicitly fictional populated, and 5 actual live guest empty. Isolated account screenshots reproduce the live zero-eligible-data state without exposing original people's preferences. Every populated screenshot has a prominent fictional warning.

The inherited fresh-profile harness blocks external HTTPS font/icon requests. Fallback font/empty icon containers in screenshots are documented rather than attributed to a design change. No Safari/Firefox, physical touch-device or screen-reader lab execution is claimed.
