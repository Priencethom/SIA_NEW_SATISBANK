# Map and directory synchronization

Completed 2026-11-28 (Asia/Taipei).

A single filtered branch array feeds both directory cards and branch marker layers. Stable public branch IDs identify multiple branches, including numeric SQL IDs normalized to strings. Selecting a card opens its popup and highlights its marker; selecting a marker highlights and scrolls its card. Filtering away the selection clears popup/highlight. Refresh replaces the branch layer rather than appending duplicates, while preserving one user marker.

Popups use safe DOM textContent for database fields. User location uses a blue circle with white outline/accuracy circle; branches use pins; selection uses teal. Native Leaflet zoom/drag and page-specific fit/recenter/expand controls share one map. ResizeObserver invalidates map size after panel changes. Tile errors expose retry without erasing branches.

[Browser cases](validation/populated_browser.json), [supplemental controls](validation/supplemental_results.json), [SQL coverage](validation/sql_integration.json).
