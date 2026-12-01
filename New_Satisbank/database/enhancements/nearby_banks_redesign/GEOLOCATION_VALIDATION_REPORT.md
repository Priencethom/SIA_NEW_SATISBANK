# Browser geolocation validation

Completed 2026-11-28 (Asia/Taipei).

Exactly two modes. Default Current Location does not request permission on load. Detect, Refresh and Try Again call getCurrentPosition with enableHighAccuracy=true, timeout=15000, maximumAge=0. Pending requests are locked; stale callbacks after mode switches are ignored. Marker and accuracy circle are updated instead of duplicated. Browser-reported accuracy above 1000 m triggers a caution, not an evidence-eligibility cutoff.

Mock success, denial, timeout, unavailable, unsupported, invalid coordinates, low accuracy, pending duplicates, refresh and manual switching passed in Edge/Chrome. Native browser geolocation with granted CDP permission and virtual coordinates passed on both localhost and 127.0.0.1 in each browser. No physical GPS accuracy claim is made.

Manual mode clears the user marker, accuracy circle, GPS values, distances and radius; distance sorts are disabled and alphabetical order is selected. Returning to Current Location waits for another explicit detection. Reset preserves active mode and the current GPS or manual municipality.

[Populated browser results](validation/populated_browser.json), [supplemental results](validation/supplemental_results.json), [API reference](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/getCurrentPosition).
