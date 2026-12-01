# Shared layout preservation and reconciled exceptions

The shared header/sidebar templates, their CSS, base templates/CSS, shared module CSS/JavaScript, logo files and unrelated page assets match their pre-enhancement hashes exactly. Header/sidebar outer DOM matches after normalizing the expressly requested Analytics purpose description. Styles, x position, height, font and color remain unchanged. Notification opening and Escape behavior pass at every viewport.

Three intentional/natural presentation effects are recorded rather than concealed:

1. The Analytics route supplies “Explore customer satisfaction, banking performance and research insights.” to the unchanged shared header. The old generic description is replaced only for this page. Text can wrap differently; it was required by §5.
2. The baseline Analytics template begins with a UTF-8 BOM. Its rendered stray character created an 18px anonymous blank line before the mobile column layout. The new template is UTF-8 without BOM as required by §33. Header/sidebar move upward by precisely 18px on mobile/tablet; their own dimensions/styles are unchanged.
3. Expanded content can introduce a native 15px vertical scrollbar on desktop. Screenshot/DOM viewport widths are therefore compared using the common content boundary, not falsely treated as a header CSS edit.

Matched screenshots cover the same verified, synthetic and BSP states at all five specified viewports. Entire sidebar interiors and notification/profile image regions were compared after accounting for those coordinates. Exact-pixel equality is separately recorded, not universally claimed. A maximum 32/255 per-channel rasterization tolerance is a supplementary image check; the observed largest variation is 28 (tablet sidebar gradient/text rendering), 9 in tablet header controls, at most 1 in narrow-mobile sidebars, and exact equality in other compared regions. This tolerance does not replace mandatory exact file hashes, DOM/style and geometry checks. The requested title/description text region is excluded from the header image check.

See validation/header_sidebar_preservation.json for every viewport/state's raw exact-equality flag, measured maximum channel difference, dimensions, offsets and comparison scope. Diagnostic crops in validation are comparison aids, not independent production screens.

One prior Comparison runtime log appended while its old server was running. Its original byte prefix was hashed and matches the baseline exactly. No historical report, research file or earlier baseline was rewritten. The precise path, prefix length and appended byte count are in validation/runtime_log_exceptions.json.

No protected application/data exception is waived: all database objects/records/schema, all original/cleaned datasets, Phase 9 evidence, bank logos, accounts/preferences/saved items and unrelated application source must retain exact baseline hashes.
