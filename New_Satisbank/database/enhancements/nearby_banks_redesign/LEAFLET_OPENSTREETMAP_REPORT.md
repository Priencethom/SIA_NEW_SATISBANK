# Leaflet and OpenStreetMap integration

Completed 2026-11-28 (Asia/Taipei).

Leaflet 1.9.4 JS/CSS, five image assets and BSD 2-Clause license are vendored locally under static/vendor/leaflet-1.9.4/. Published JS/CSS integrity hashes were verified; see [leaflet_asset_manifest.json](leaflet_asset_manifest.json). Leaflet has no runtime CDN dependency.

Production tile URL is https://tile.openstreetmap.org/{z}/{x}/{y}.png. Attribution remains visible and linked. Normal browser User-Agent, Referer and HTTP cache behavior are preserved; there is no forced no-cache, offline download, bulk prefetch or tile proxy. Ordinary online use still needs internet and follows the provider's best-effort policy. Provider sees displayed map-area tile requests; the UI discloses this.

One fixed viewport was checked with real tiles, then the same initial viewport was rechecked for full-page paint diagnostics without map pan/zoom/GPS. All repeatable interaction tests use local labelled test tiles. [Online result](validation/online_map.json) records actual loaded tile URLs and outcomes, not mock success. The headless full-page capture showed an offscreen paint artifact; [normal viewport map capture](screenshots/live_online_map_viewport.png) confirms the geographic tiles fill the visible map. Tile failure leaves the directory usable and exposes Retry Map Tiles.

[Leaflet official reference](https://leafletjs.com/reference-1.9.4.html), [OSM tile policy](https://operations.osmfoundation.org/policies/tiles/), [verified province reference point](https://digital.library.unt.edu/explore/locations/p18791/). No paid API or cloud deployment.
