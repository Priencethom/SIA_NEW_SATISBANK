# Navigation validation

Completed 2026-11-28 (Asia/Taipei). [Functional results](validation/functional_results.json), [actual browser interactions](validation/navigation_results.json).

| Card | Existing endpoint | Native destination | Completed account | Guest |
|---|---|---|---|---|
| Dashboard | dashboard | /dashboard | 200 | 200 |
| Comparison | comparison | /comparison | 200 | 200 |
| Analytics | analytics | /analytics | 200 | 200 |
| Recommendations | recommendations | /recommendations | 200 | 200 |
| Bank Profile | bankProfile | /bank-profile | 200 | 200 |
| Nearby Banks | nearbyBanks | /nearby-banks | 200 | 200 |
| Bookmarks | saveBanks | /save-banks | 200 | Existing login redirect |
| Profile | profile | /profile | 200 | Existing login redirect |

Native anchors are generated with url_for. Edge and Chrome actual clicks passed for all eight destinations. Tab follows card order, keyboard focus is visible and Enter opens Comparison. Privacy Policy, Terms and Conditions and View My Profile native links passed. Public source links are only existing official BSP and OpenStreetMap pages; they open separately with noopener/noreferrer. No fake source link was added for unavailable research.

Anonymous How It Works redirects to login. Incomplete onboarding redirects to the existing survey. No auth/onboarding decorator changed. The page rejects POST. All internal page links return 200 or the correct existing redirect, with no broken internal route. No new endpoint or action handler was needed.

Final native browser suite: 33 passed / 0 failed. Initial harness failures are retained in navigation_initial_attempt.json: Dashboard intentionally has its existing welcome paragraph, and programmatic focus before keyboard use does not trigger :focus-visible. The harness was corrected to check the valid destination/shared header and actual Tab focus; no unrelated module was modified.
