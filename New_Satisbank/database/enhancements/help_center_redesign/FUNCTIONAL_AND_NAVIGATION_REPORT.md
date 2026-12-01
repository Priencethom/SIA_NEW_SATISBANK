# Functional and navigation results

[Functional assertions](validation/functional_results.json): 80 passed / 0 failed; [native guide interactions](validation/guide_navigation_results.json): 22 passed / 0 failed; [interactive navigation/focus subset](validation/navigation_results.json): 36 passed / 0 failed.

Guest Help is200, anonymous Help redirects to Login, incomplete onboarding redirects to the original questionnaire and stale session versions are rejected. The existing helpSupport route/access condition is unchanged. Help rejects POST; neither the content helper nor guest Help requires a new DB query.

All Help-root internal href destinations were checked using a temporary completed account in a unique disposable restored DB: Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Bookmarks, Profile, How It Works, existing registration/login/recovery and both legal pages return successful existing behavior. No duplicate Help/legal route or arbitrary redirect was introduced.

Both Edge and Chrome actually follow all ten guide actions plus the Dashboard troubleshooting link. Profile/Bookmarks correctly send guests to the existing Login gate. The three legal/methodology anchors are also activated natively in both browsers. Completed-account destinations are checked in the isolated route suite. No user data is attached to internal links or contact URLs.

Initial default state has All Topics selected and52 collapsed answers. FAQ IDs/answer associations, exact requested title/description, all19 markers, six categories, seven filters, ten guides and fourteen issues pass. Explicit source-accuracy assertions cover rating mean/separate overall, matching/coverage70, unsupported criteria, demo recovery, current-password email change, real saved comparisons and location privacy.

Support19 assertions are included in the80 functional result, not additional totals. Engine18 and encoding4 existing regression tests also pass, with actual unittest output text retained. All fixture writes stay in disposable DB restores and no live accounts are created. Page/navigation actions preserve restored record fingerprints; unique test DBs are dropped in finally blocks.
