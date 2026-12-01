"""Build CSS-only task documentation and preservation evidence from actual artifacts."""
import json,csv,hashlib
from pathlib import Path
from PIL import Image
from sidebar_audit import APP,OUT,CSS
V=OUT/"validation"
before=json.loads((V/"before_browser.json").read_text(encoding="utf-8"));after=json.loads((V/"after_browser.json").read_text(encoding="utf-8"));audit=json.loads((V/"integrity_after.json").read_text(encoding="utf-8"))
checks={};geometry=[];screens=[]
for state,b in before["states"].items():
    a=after["states"][state]
    checks[state+" header DOM unchanged"]=b["headerHTML"]==a["headerHTML"]
    checks[state+" sidebar DOM unchanged"]=b["sidebarHTML"]==a["sidebarHTML"]
    checks[state+" navigation order labels routes icons unchanged"]=b["nav"]==a["nav"]
    checks[state+" original logo source and intrinsic dimensions unchanged"]=b["logo"]==a["logo"]
    checks[state+" main x and width unchanged"]=b["main"]["x"]==a["main"]["x"] and b["main"]["width"]==a["main"]["width"]
    checks[state+" original body layout direction unchanged"]=b["bodyDirection"]==a["bodyDirection"]
    checks[state+" header styling unchanged"]=all(b["header"][k]==a["header"][k] for k in ("font","background","display","position","width","height"))
    geometry.append(dict(state=state,sidebar_height_before=b["sidebar"]["height"],sidebar_height_after=a["sidebar"]["height"],main_x_before=b["main"]["x"],main_x_after=a["main"]["x"],main_y_before=b["main"]["y"],main_y_after=a["main"]["y"]))
for p in sorted((OUT/"screenshots").rglob("*.png")):
    with Image.open(p) as im:w,h=im.size;im.verify()
    screens.append(dict(path=p.relative_to(OUT).as_posix(),width=w,height=h,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
for name,items in (("screenshot_inventory.csv",screens),("layout_geometry.csv",geometry)):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(items[0]));writer.writeheader();writer.writerows(items)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    note="Desktop sidebar/main positions and width preserved. Existing <=800px stacked layout preserved; compact sidebar height naturally moves the following header upward by 25.375px at tablet and 26.375px at mobile. No main/header styles or coordinates are overridden.")
(V/"preservation_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
def save(name,text):(OUT/name).write_text(text.strip()+"\n",encoding="utf-8")
save("CSS_MODIFICATION_SUMMARY.md","""
# Sidebar CSS modification summary

Only static/css/components/_sidebar.css changed among application files. All rules are scoped to .sidebar. No HTML, JavaScript, Flask route, main content, notification or data change.

Reused existing classes: .sidebar, .logo-container, .logo-image, .nav-menu, .nav-item/.active, .menu-title, .dropdown-row/.active-parent, .menu-link, .arrow-button, .dropdown-toggle/.open, .arrow, .submenu/.collapsed, .sub-item/.active-submenu, .help-card/.help-top/.help-icon/.help-content/.help-btn, .logout-container/.logout-btn.

Removed duplicate conflicting Help card declarations, gradient/dark backgrounds, broad unscoped selectors, moving hover transforms and the arrow font-size !important. Consolidated palette/shadows as sidebar-local variables; no shared :root variables were available to reuse for this palette.

Added neutral inactive controls, stationary raised white hover/focus, royal-blue active controls with white icons/text, subtle recessed open submenus and existing-class chevrons. Parent current/open state is visually indicated using active-parent and :has(.dropdown-toggle.open), without new JS or state.

Preserved 240px desktop flex basis, original unfiltered image/aspect ratio, navigation order/routes/icons, and existing <=800px wrapped/stacked behavior. Expanded content cannot shrink over the Help card; a thin scrollbar supports short desktop windows. No new drawer, toggle or collapsed-rail mechanism.

Help card is now white, with original centered raised headset, soft-blue circular icon, dark/muted slate copy and royal-blue actual Help link. Logout stays red with a pale-red hover/focus surface, and no solid red fill. Inset focus rings remain visible inside the overflow area. Reduced-motion media rules remove the actual chevron transition at matching specificity.

Spacing: 12px navigation radii, 16px Help card radius, 44px main navigation/parent/Logout minimum heights, 40px submenu minimum, 38px Help button. Main labels14px, submenu13px, original inherited font. Shadows are subtle and inactive links have no heavy raised surface.
""")
save("SIDEBAR_REDESIGN_REPORT.md",f"""
# Task 1 — Sidebar Soft UI redesign

Completed 2026-11-28 (Asia/Taipei). Task1 is complete. Task2 notification redesign/integration has not been started.

## File and result

Actual source: [static/css/components/_sidebar.css](../../../static/css/components/_sidebar.css).

This is the only modified application source file. Original CSS backup: [backup/_sidebar.css.original](backup/_sidebar.css.original). Original SHA-256: {audit['before_sha256']}. Final SHA-256: {audit['after_sha256']}. [Modified file inventory](modified_file_inventory.csv).

The existing structure, logo, icons, labels and routes are preserved. The six main entries remain Dashboard, Comparison, Analytics, Recommendations, Bank Information and General. Bank Information still contains Bank Profile/Nearby Banks; General still contains the actual existing “Save Banks”, Profile and How It Works entries. The Help and Logout actions remain in the bottom section.

## Design

Royal blue #0052CC, canvas #F4F6FA, white #FFFFFF, primary slate #1E293B, muted slate #64748B, soft blue #E8F0FF, border #E2E8F0, Logout #DC2626 and hover #FEF2F2. Original logo green/image is untouched. Sidebar-local variables keep the palette and consistent raised/inset shadows organized.

Inactive navigation remains quiet and transparent. Hover/focus creates a white raised surface with royal-blue text/icons, without moving/resizing the item. Existing active/active-submenu classes use solid royal blue, white text/icons, rounded corners and subtle elevation; no destination is hard-coded active. Current or expanded parents have a subtle soft-blue state. Existing open/collapsed logic and chevron rotation are unchanged; submenu surfaces are recessed and indented.

The duplicate Help-card rules were replaced by one pure-white raised card with original content, centered headset placement, a blue soft-circle icon, slate text and a royal-blue Go to Help Center button. The Logout action uses existing icon/label/route, red text and subtle pale-red hover. Visible inset keyboard rings cannot be clipped by sidebar overflow. Transitions respect reduced motion.

[Selector/rule summary](CSS_MODIFICATION_SUMMARY.md).

## Validation and screenshots

- Browser checks: **{after['passed']} passed, {after['failed']} failed**. [Actual results](validation/after_browser.json).
- Source/database integrity: **{audit['passed']} passed, {audit['failed']} failed**. [Actual fingerprints/checks](validation/integrity_after.json).
- Rendered DOM/layout preservation: **{result['passed']} passed, {result['failed']} failed**. [Actual comparisons](validation/preservation_results.json).

Browsers: {after['versions']['edge']} and {after['versions']['chrome']}. Both tested at1920×1080,1366×768,1280×720,768×1024,390×844,360×800. Edge before screenshots match all six sizes. There are {len(screens)} readable PNGs, including before/after viewport images, expanded/scrolled navigation and pointer-hover state. [Screenshot inventory](screenshot_inventory.csv).

Actual checks cover desktop width, existing mobile stacking, logo aspect/containment, active/neutral colors, white Help card, blue Help action, red Logout, control heights, both submenu expand/collapse and ARIA state, expanded menu labels, no Help overlap, scrolling/Logout reachability, Tab focus, native Enter/Space disclosure, stationary pointer hover, reduced motion and real Help/Logout destinations. Actual active states are checked on Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks and How It Works.

The first browser run had294passes/2failures because the chevron's more-specific transition overrode the reduced-motion rule in each browser. Matching that specificity fixed it; the final296checks pass. The initial JSON remains in validation/browser_initial_attempt.json.

The existing pinned Remix Icon4.6.0 files are cached only for reproducible tests with their original manifest/license. Runtime shared templates still use their original URLs. Layout/glyph compatibility is tested; remote CDN delivery is not certified. No icon library was added to the application.

## Preservation

The fresh baseline and read-only final checks show every original file except _sidebar.css unchanged and no file added outside this authorized documentation directory. _sidebar.html, _header.html, _header.css, base/module templates, app.py/auth.py/modules.py, all JavaScript, logo assets and other screen sources are byte-identical. All database schemas/record fingerprints, datasets, account/preferences/bookmarks and Phase9 research remain unchanged. No private record, credential or protected backup contents were exported.

Header DOM/styles and sidebar DOM/navigation/icon/logo identity match before/after at each recorded size. Desktop sidebar width stays240px and main x/width stay unchanged. Mobile/tablet retain the original stacked layout and wrapped navigation; compact sidebar spacing makes its natural height25.375px shorter at768px and26.375px shorter at390/360px, so the following unchanged header moves upward by that amount. No main/header CSS, positioning rule or layout mechanism was edited. [Actual geometry](layout_geometry.csv).

## Limitations and rollback

Only existing submenu collapse behavior is present; no separate collapsed rail/mobile drawer controller exists in the supplied markup, and none was invented. Protected Profile/Save Banks active styling uses the same preserved active-submenu selector; this CSS-only task did not sign into or mutate a personal account to capture those pages. Existing markup's legacy logo alt wording remains unchanged because HTML changes are prohibited. CSS cannot correct that text.

No physical-device or screen-reader user study was performed. Existing runtime icon delivery remains a network dependency. No notification functionality, Help Center content, authentication, routes, schema or datasets were changed.

[Rollback instructions](ROLLBACK_INSTRUCTIONS.md). Task1 stops here; await the user's approval before Task2.
""")
save("ROLLBACK_INSTRUCTIONS.md","""
# Sidebar CSS rollback

1. Keep any legitimate later sidebar edits before restoring.
2. Verify backup/_sidebar.css.original SHA-256 equals css_sha256 in integrity_baseline.json.
3. Restore only that backup's bytes to static/css/components/_sidebar.css in this project root.
4. Verify the restored checksum equals the original, reload the page (hard refresh if needed), and check original submenu/Help/Logout behavior.

No application restart or database rollback is needed for a static CSS restoration. Do not modify HTML, header styles, JavaScript, routes, datasets or database records. Retain this documentation and screenshots for review.
""")
save("VALIDATION_GUIDE.md","""
# Validation scope and repeatability

All browser actions use the actual existing app and guest session; no test users or database writes are required. The original inline sidebar JS drives disclosure. Test profiles are temporary and do not reuse user browser data.

From New_Satisbank, repeat after checks only:

    python database/enhancements/sidebar_redesign/scripts/browser_sidebar.py after
    python database/enhancements/sidebar_redesign/scripts/sidebar_audit.py after
    python database/enhancements/sidebar_redesign/scripts/build_report.py

Do not recapture the pre-edit baseline or before screenshots from the redesigned source. CSS source can be served by the existing Flask instance without a restart. Browsers use the existing pinned icon test cache, not an application dependency change.

The baseline contains original file digests and aggregate database fingerprints/schema digests only, with no user rows/credentials. The backup is public original CSS only. Full file comparison proves all unrelated original files unchanged; the CSS redraw intentionally affects the shared sidebar wherever it is rendered. Existing main/header styles and module source are preserved. Mobile flow naturally follows the shorter redesigned sidebar; see recorded geometry rather than assuming pixel-identical mobile y coordinates.

No notification implementation is tested or changed as part of this task. No claim of new production/auth/research functionality is made.
""")
print("Sidebar reports built;",len(screens),"readable PNGs;",result["passed"],"preservation checks;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
