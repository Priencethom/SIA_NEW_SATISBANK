# Sidebar CSS modification summary

Only static/css/components/_sidebar.css changed among application files. All rules are scoped to .sidebar. No HTML, JavaScript, Flask route, main content, notification or data change.

Reused existing classes: .sidebar, .logo-container, .logo-image, .nav-menu, .nav-item/.active, .menu-title, .dropdown-row/.active-parent, .menu-link, .arrow-button, .dropdown-toggle/.open, .arrow, .submenu/.collapsed, .sub-item/.active-submenu, .help-card/.help-top/.help-icon/.help-content/.help-btn, .logout-container/.logout-btn.

Removed duplicate conflicting Help card declarations, gradient/dark backgrounds, broad unscoped selectors, moving hover transforms and the arrow font-size !important. Consolidated palette/shadows as sidebar-local variables; no shared :root variables were available to reuse for this palette.

Added neutral inactive controls, stationary raised white hover/focus, royal-blue active controls with white icons/text, subtle recessed open submenus and existing-class chevrons. Parent current/open state is visually indicated using active-parent and :has(.dropdown-toggle.open), without new JS or state.

Preserved 240px desktop flex basis, original unfiltered image/aspect ratio, navigation order/routes/icons, and existing <=800px wrapped/stacked behavior. Expanded content cannot shrink over the Help card; a thin scrollbar supports short desktop windows. No new drawer, toggle or collapsed-rail mechanism.

Help card is now white, with original centered raised headset, soft-blue circular icon, dark/muted slate copy and royal-blue actual Help link. Logout stays red with a pale-red hover/focus surface, and no solid red fill. Inset focus rings remain visible inside the overflow area. Reduced-motion media rules remove the actual chevron transition at matching specificity.

Spacing: 12px navigation radii, 16px Help card radius, 44px main navigation/parent/Logout minimum heights, 40px submenu minimum, 38px Help button. Main labels14px, submenu13px, original inherited font. Shadows are subtle and inactive links have no heavy raised surface.
