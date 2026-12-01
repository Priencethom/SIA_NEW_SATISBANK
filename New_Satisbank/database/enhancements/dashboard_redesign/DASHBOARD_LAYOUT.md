# Dashboard layout and integration

The Dashboard extends module_base.html unchanged and adds only its own stylesheet and deferred JavaScript.

| Row | Grid/content | Navigation |
|---|---|---|
| 1 | Account first name, headline and concise description | None required |
| 2 | Five equal-height satisfaction cards | Expand research context when available |
| 3 | Top five banks / digital performance comparison | Bank profiles, existing Analytics page |
| 4 | Up to three shared-engine recommendations | Recommendations, Profile, Save Bank |
| 5 | Two required bank selects and optional third | Existing /comparison?bank=ID&bank=ID |
| 6 | Top ten ranking preview, internal horizontal scroll | Bank profiles, existing Analytics page |
| 7 | Compatible research dimension insights | Source/context descriptions |

Dashboard-specific styles are all scoped under .dashboard-content. No root/body/sidebar/header selectors or shared module overrides were added.

## Research presentation contract

dashboard_data.summarize consumes the existing service's list of measurements. Each eligible measurement must include:

| Field | Meaning |
|---|---|
| bank_id | Canonical bank identity also present in eligible current-operation retrieval |
| dimension | overall_satisfaction, service_quality, trust_security, digital_banking or loyalty |
| value | Finite measurement, within the declared scale |
| scale_min / scale_max | Finite bounds, maximum greater than minimum |
| sample_count | Positive integer count for that bank/dimension estimate |
| comparable | Explicit true |
| instrument / population / period | Nonempty compatible research context |
| evidence_scope | MEASUREMENT_ plus uppercase dimension |
| evidence_status | VERIFIED |
| evidence_id / source_url | Evidence identifier and HTTP(S) source |
| verified_on / valid_until | Current, inclusive evidence validity interval |

These fields extend the recommendation service's existing measurement contract with sample counts and period information required for Dashboard aggregation. The current module_data.satisfaction service returns an empty list because the schema has no eligible research fact table. No CSV fallback or synthetic-data source is introduced.

Within each dimension, facts must share instrument, population, period and scale. Multiple bank/dimension facts are conservatively excluded rather than silently double-counted. Different research signatures make that dimension unavailable. Eligibility filtering precedes aggregation.

Card value = sum(bank value × bank sample count) / sum(bank sample count).
The supporting count is labelled rating samples, not a count of unique people across dimensions.
Scale position = (value − scale minimum) / (scale maximum − scale minimum).
Missing values stay unavailable, not zero.
Overall satisfaction requires its own explicit measure.

Rank by descending explicit overall satisfaction; canonical ID provides deterministic order within ties. Equal underlying values use competition ranks (1,1,3). Display numeric ratings to two decimal places. Missing dimension ratings in the table are dashes.

Digital performance sorts eligible digital ratings descending and limits display to ten. Native horizontal meters provide value/scale semantics and pointer tooltips; textual values, counts and source links remain available to keyboard users.

Highest-/lowest-dimension insights require at least two eligible dimensions with the same research context and scale, and distinct extreme values. Tied dimensions are listed together. No qualitative claims about service strengths, customer feedback or improvement causes are inferred.

## Recommendation integration

No scoring/configuration changes. Existing saved preferences feed recommend inside the established transaction. Results, gates, coverage and matching explanations come from the original service. The Dashboard limits the preview to three and keeps satisfaction ratings separate from match percentages.

The existing Save Bank endpoint and CSRF protection are reused. Classification comes only from a corresponding released identity. Existing numbered BankLogo asset prefixes identify canonical bank IDs; this is presentation asset resolution, not a hardcoded banking dataset. Missing assets use the existing bank icon library.

## Interaction and accessibility

Native select controls support keyboard navigation and type-ahead. JavaScript disables already-selected banks, validates distinctness, requires the first two selections and omits the blank third ID from the redirect. The unchanged Comparison route independently rejects duplicates, unknown IDs, and selection counts outside two or three. There is a no-JavaScript link to the Comparison module.

Visible focus, associated labels, live selection feedback, descriptive empty/error states, reduced-motion support and a keyboard-focusable table scroll region are provided. No rating status depends on color alone. No new network dependency or chart library is required.

## Verification

Run from the project root:
    python database/enhancements/dashboard_redesign/scripts/run_dashboard.py after
    python database/enhancements/dashboard_redesign/scripts/verify_integrity.py

The test runner verifies/decrypts the existing protected baseline, restores a uniquely named disposable test database, runs fictional account changes and in-memory research fixtures, then drops only that disposable database. It never resets the live database. Do not recapture or overwrite the original baseline when repeating tests.

The tests require the project's existing MariaDB/Python dependencies and installed Microsoft Edge. Temporary browser profiles are cleaned up. Historical test definitions and reports remain intact.
