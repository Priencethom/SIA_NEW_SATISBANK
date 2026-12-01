# Google Maps Directions validation

Completed 2026-11-28 (Asia/Taipei).

Get Directions generates https://www.google.com/maps/dir/?api=1&destination=latitude%2Clongitude for the selected eligible branch. No user origin, API key, routing request or registered address is added. Links open a new tab with noopener noreferrer. Invalid coordinates yield no directions URL in the helper and cannot pass branch release eligibility.

The destination/encoding and per-branch link behavior passed Node, route and browser checks. External Google routing and actual travel time were not measured. [Actual helper checks](validation/distance_results.json), [browser checks](validation/populated_browser.json), [official Google Maps URL documentation](https://developers.google.com/maps/documentation/urls/get-started).
