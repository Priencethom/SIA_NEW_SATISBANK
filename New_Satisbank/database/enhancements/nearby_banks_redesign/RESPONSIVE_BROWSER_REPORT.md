# Responsive and browser validation

Completed 2026-11-28 (Asia/Taipei).

Browsers actually tested: {"edge": "Edg/158.0.4370.45", "chrome": "Chrome/158.0.8127.37"}.

Matched Edge before/after empty states at 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. Populated current/manual fixtures captured at all five viewports in both Edge and Chrome. Main cards are #FFFFFF; desktop has roughly 1:2 directory/map columns; tablet/mobile place the map before the directory; directory scrolls independently. No horizontal overflow in tested states. Mobile map dragging is opt-in and otherwise allows page scrolling.

See [after_browser.json](validation/after_browser.json), [populated_browser.json](validation/populated_browser.json) and [supplemental_results.json](validation/supplemental_results.json). Expand/Escape, focus containment, resize, selection, zoom, fit/recenter and mobile drag toggles passed.

Screenshot folders: [before](screenshots/before/), [after](screenshots/after/), [populated](screenshots/populated/). All populated shots visibly identify fictional branch/rating/GPS fixtures; automated maps use labelled local SVG test tiles. HTTPS is blocked during repeatable browser tests, so the existing remote icon font is absent from these captures. The separate [online live empty screenshot](screenshots/live_online_empty.png) shows real geographic tiles and the existing online shell icons. No user browser profile or location history is reused.

These are desktop Chromium viewport emulations, not physical-device or Safari/Firefox certification.
