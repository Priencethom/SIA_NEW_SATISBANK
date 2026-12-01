# Search, filtering, ordering and pagination

All GET parameters are server-validated: q (trimmed, max 100, no control characters), bank (canonical), service (canonical), rating (blank/4.5/4.0/3.5/3.0), sort (match/coverage/satisfaction/az/za) and positive bounded page. Repeated filter values, invalid IDs/enums/pages and oversized search return 400. Query/form account IDs never select a private preference owner. HTML is autoescaped.

Search is case-insensitive partial matching over qualified result names and the approved directory aliases. The same search narrows the original directory choices; clearing restores them. No unapproved acronym mapping or separate bank list was invented. A selected directory bank cannot bypass engine eligibility.

A temporary service filter requires explicit eligible availability or a released product. Conflicting Available/Not Available claims and unverified observations do not qualify. It never infers service from bank name/classification or silently changes onboarding answers. A concise notice explains why unverified service availability cannot be assumed.

Satisfaction thresholds use only known comparable overall ratings on the supported five-point scale. Unknowns are excluded by an active threshold. Unsupported threshold evaluation is explained, not treated as a successful zero-rating comparison.

Order:
- Highest Preference Match: original engine order unchanged.
- Highest Evidence Coverage: actual coverage, then original rank/ID.
- Highest Customer Satisfaction: comparable known ratings first; unknown afterward, with no assigned zero.
- Bank Name A–Z / Z–A: canonical names, deterministic ID tie handling.

Original personalized rank and tied status are retained under all orders. No first-in-view “best” flag is generated. Filtering/sorting operate on the complete qualified result set before six-card pagination. A page request never renormalizes scores on a displayed subset.

Native GET form/links provide the no-JavaScript fallback. Progressive updates cancel pending requests, reject stale responses, preserve selected values, support Back and hide stale results immediately after filter changes. Reset clears search and restores All Banks, All Categories, All Ratings and Highest Preference Match. A failed fetch shows a visible recoverable error. Bookmarks preserve current filter/pagination state through a whitelisted query dictionary.

Functional and native Edge interaction cases cover each control, combined filters, aliases/case/partial search, rating absence, all orders, page two, reset, Back, error/retry, complete-result filtering and unchanged saved preferences.
