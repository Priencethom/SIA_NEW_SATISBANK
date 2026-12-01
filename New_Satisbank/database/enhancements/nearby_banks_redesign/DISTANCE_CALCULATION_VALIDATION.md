# Distance calculation validation

Completed 2026-11-28 (Asia/Taipei).

Distances use the Haversine formula in static/js/nearby_core.js:

a = sin²((lat2-lat1)/2) + cos(lat1) cos(lat2) sin²((lon2-lon1)/2), with radians.
d = 6371 * 2 * atan2(sqrt(a), sqrt(1-a)) km; clamp a to [0,1] for floating-point stability.

Tests independently check an equatorial degree (R*pi/180), antipodal distance (R*pi), half-degree north/south, symmetry, zero, endpoints and invalid/nonfinite/boolean/string coordinates. Distances below 1 km are formatted in meters; others in km with one decimal. Sorting and radius filtering use the full numeric value, not formatted text.

Fixture GPS refresh changes the nearest branch and updates one user marker. Manual mode never calculates distances from an invented municipal center. All distances are labelled straight-line estimates, not road travel distances.

[29 actual cases](validation/distance_results.json), [browser refresh/radius checks](validation/populated_browser.json).
