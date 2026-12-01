# Validation scope and repeatability

All browser actions use the actual existing app and guest session; no test users or database writes are required. The original inline sidebar JS drives disclosure. Test profiles are temporary and do not reuse user browser data.

From New_Satisbank, repeat after checks only:

    python database/enhancements/sidebar_redesign/scripts/browser_sidebar.py after
    python database/enhancements/sidebar_redesign/scripts/sidebar_audit.py after
    python database/enhancements/sidebar_redesign/scripts/build_report.py

Do not recapture the pre-edit baseline or before screenshots from the redesigned source. CSS source can be served by the existing Flask instance without a restart. Browsers use the existing pinned icon test cache, not an application dependency change.

The baseline contains original file digests and aggregate database fingerprints/schema digests only, with no user rows/credentials. The backup is public original CSS only. Full file comparison proves all unrelated original files unchanged; the CSS redraw intentionally affects the shared sidebar wherever it is rendered. Existing main/header styles and module source are preserved. Mobile flow naturally follows the shorter redesigned sidebar; see recorded geometry rather than assuming pixel-identical mobile y coordinates.

No notification implementation is tested or changed as part of this task. No claim of new production/auth/research functionality is made.
