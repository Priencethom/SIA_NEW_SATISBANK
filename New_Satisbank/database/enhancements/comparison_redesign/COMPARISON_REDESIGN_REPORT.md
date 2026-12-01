# SatisBank 2.0 — Comparison Redesign Report

Date: 27 November 2026 (Asia/Taipei)  
Scope: separately authorized Comparison UI/UX and functionality enhancement. No Phase 9 subphase.

The Comparison content follows the supplied initial and selected-bank layout references, using the existing Bank Profile white Soft UI styling. Placeholder claims, reference-image flags and sample scores are not copied into live results.

## Requirements and status

| # | Requirement | Implementation |
|---|---|---|
| 1 | Bank selection | Three searchable native selects, first two required; distinct canonical IDs, optional third, duplicate disabling, validation and reset. |
| 2 | Service category | Actual 17-category MariaDB taxonomy, All Categories default and visual optgroups; consistent dynamic/server filtering. |
| 3 | Bank identity | Existing logos/fallbacks, canonical names/classifications, eligible overview/operation information, rank and Bank Profile links. |
| 4 | Recommendation flags | User-approved 75%/60% presentation bands applied only to existing eligible engine results; ties and insufficient evidence handled. |
| 5 | Personalized match | Original Phase 7 score and evidence coverage, separate labels/meters, matching/nonmatching/missing criteria. |
| 6 | Overall satisfaction | Aligned verified scale/sample-aware research values; N/A for missing data. |
| 7 | Service quality | Separate aligned service-quality research values. |
| 8 | Trust | Perceived trust/security research, not objective bank safety. |
| 9 | Digital banking | Separate verified digital-banking satisfaction research. |
| 10 | Customer loyalty | Separate verified loyalty research values. |
| 11 | Satisfaction chart | Grouped native horizontal meters, legend and numerical values; shared scales only, no zero-valued missing-data chart. |
| 12 | Customer feedback | Aggregate-only eligible summaries/themes/counts/context; no synthetic reviews or respondent records. |
| 13 | Service Explorer | Aligned services, products, supported requirements, rates, fees/opening deposits/balances with source terms and conditions. |
| 14 | Top Banks by Service | Category-specific section and existing-engine comparable financial groups, shown unranked until a suitable approved service-ranking method exists. |
| 15 | Saved Comparisons | Approved permanent authenticated storage, save/open/delete, confirmed deletion, duplicate prevention, display-order preservation and fresh recalculation. |

All main cards are #FFFFFF. The initial state has the selection panel and one clean empty-state card. Two/three selected banks use equal desktop columns; rating and disclosure tables align corresponding rows. Tablet/mobile layouts stack cards and keep wide tables within labelled, keyboard-focusable scroll regions.

## Directory and taxonomy

The approved Bank Profile directory and reconciliation are reused unchanged:
- 43 original inventory entries
- 43 resolved/selectable canonical identities
- No unresolved directory associations
- All 49 canonical database identities retained
- 17 actual canonical service categories, plus All Categories = 18 dropdown options
- 42 service aliases

There is no second hardcoded bank or category list. Direct links to additional canonical identities remain supported in a labelled extra option group; they do not alter the standard 43-entry inventory scope. Catalog listing/classification is not presented as verified current Pangasinan operation.

validation/catalog_validation.json compares current MariaDB taxonomy/aliases with the existing cleaned sources and reuses the Bank Profile reconciliation hash. Word/Excel/CSV sources are not read on requests.

## Recommendation approval and behavior

The user explicitly approved both the new saved-comparison table and the 75%/60% flag proposal in the recorded replies. See approval_record.json and APPROVAL_PROPOSALS.md.

The Phase 7 weighted content-based engine, recommendation_config.py, weights, minimum 70% coverage, minimum assessable criteria, relevance and other evidence gates are unchanged.

Only engine-qualified results receive colored flags:
- Best Recommended: score at least 75% and highest eligible score among the selected banks; highest-score ties share the flag.
- Good Alternative: eligible score at least 60%, excluding Best Recommended.
- Less Suitable: eligible reliable score below 60%.
- Insufficient Data: missing preferences, unavailable score, failed coverage or another eligibility gate.

No bank is forced into a color category. An eligible lowest-ranked bank may remain Good Alternative. If all scores are below 75%, no Best Recommended is assigned. Missing evidence is never treated as a negative match. These approved presentation bands are engineering boundaries, not empirically validated financial suitability guarantees.

Tooltips support hover, focus, Escape and mobile tap, use compact white panels and are constrained within the viewport. They draw explanations only from actual engine matching criteria. Flags occupy their own row above names and do not overlap long bank names. They never imply a bank is safe/unsafe.

## Service Explorer and research

Changing category filters all selected banks' services/products/rates/fees using actual canonical IDs. Product-linked disclosures with no direct service ID can use the eligible product's approved service mapping; contradictory direct category assignments are not reassigned. General satisfaction and overall personal scores remain unchanged by category selection.

The existing financial comparability helper is reused for unranked comparable disclosure groups. Currency, annual/monthly basis, unit, tier, dates, promotional conditions and product scope remain explicit. There is no rate conversion or invented overall service ranking.

The existing Bank Profile/Dashboard research helper is reused unchanged. Five dimensions retain their actual scales, samples and evidence/comparability checks. Grouped charts are withheld when dimensions cannot share a consistent scale. Unknown ratings/fees/balances are never replaced by zero.

## Saved storage and approved deployment

The new sb_saved_comparisons table stores account ID, two/three canonical bank IDs in display order, optional service ID/name and UTC timestamps. Foreign keys reference existing catalogs/accounts. A generated sorted bank-set key plus normalized category key enforces per-account duplicate prevention independent of selection order. Resaving preserves created_at, updates display order/name and records updated_at.

All operations use session ownership, parameterized SQL and existing CSRF protection. No password, personal address, score snapshot or browser-local substitute is stored. Opening redirects to a canonical bank/category URL and recomputes current preferences, ratings and evidence. Deleting the saved entry does not break an already-open canonical comparison's history.

The exact approved migration is migrations/001_saved_comparisons.proposed.sql. The deployment script requires all validation suites to pass, verifies the live baseline/table absence, captures/verifies a fresh protected pre-deployment backup, applies only the new table, then verifies all original objects/records/schemas are unchanged. Actual results are in validation/deployment_results.json. The authorized new table is recorded separately from all earlier integrity baselines.

## Validation and preservation

Actual suite counts are in validation/test_summary.json. Detailed assertion results, original regression case results, storage proposal checks, catalog reconciliation and deployment verification are included.

| Final suite | Passed | Failed |
|---|---:|---:|
| Functional/security/evidence assertions | 78 | 0 |
| Original authentication/Profile/recommendation regression cases | 53 | 0 |
| Responsive/interaction browser assertions | 134 | 0 |
| Fictional populated browser checks | 18 | 0 |
| Catalog reconciliation checks | 7 | 0 |
| Isolated storage proposal checks | 9 | 0 |
| Approved deployment checks | 5 | 0 |
| Live guest-only HTTP checks | 9 | 0 |
| Final integrity/preservation assertions | 98 | 0 |

Required viewports: 1920×1080, 1366×768, 768×1024, 390×844, 360×800. Matching initial/two-/three-bank before and after screenshots, service-filter and tooltip captures, and visibly labelled fictional populated screenshots are provided.

Mutation tests use a unique disposable database restored from the protected baseline. All fictional research/product facts remain in memory; none are inserted into live operational storage. Original authentication, Registration/Profile and recommendation tests run unchanged. All new source HTML/CSS/JavaScript is UTF-8 without BOM.

Fresh-profile Microsoft Edge is used. External HTTPS fonts/Remix Icon resources are blocked in reproducible captures, so external glyphs are absent there. Existing icon/font references remain intact. This is not a claim of testing other browser engines or completing a full assistive-technology audit.

Header/sidebar and all Dashboard/Bank Profile source hashes are preserved. Header/sidebar markup, colors, fonts, height and position remain unchanged. In the compact 1366px initial view, removal of the old content scrollbar naturally increases header width by 15px; this is documented separately from header styling. Matched screenshot comparisons are retained.

The pre-enhancement live baseline includes 7 users, 2 preference records and 2 saved-bank records, reflecting legitimate additions since earlier phases. All are preserved, along with all 49 bank identities, datasets, logos and Phase 9 research. Only the explicitly approved saved-comparison table is added.

## Design system and changed files

The page reuses Bank Profile's #0052CC royal blue, #F4F6FA canvas, #FFFFFF cards, #102442 text, #556984 muted text and #CCD7E7 rules. Chart series reuse existing primary blue, secondary #073283 and slate; no undocumented teal is invented. Green/amber/red are reserved for the requested recommendation statuses, with dark readable labels.

Bootstrap's already-vendored grid excerpt is copied and scoped to .comparison-content; there is no global reset or additional runtime dependency. Typography, rounded corners, inset inputs, raised surfaces and focus indicators follow the established system.

Modified application files:
- modules.py
- templates/2-comparison/comparison.html
- static/css/2-comparison/comparison.css

New application files:
- comparison_data.py
- comparison_policy.py
- comparison_store.py
- static/css/2-comparison/bootstrap-grid.scoped.css
- static/js/comparison.js

Exact hashes and review source copies are included. Shared header/sidebar/base templates, authentication, onboarding, recommendation engine/configuration, Dashboard and Bank Profile are not redesigned.

## Data limitations and completion

The validated checkout is running at http://127.0.0.1:5001/comparison. Initial, two-bank and category-filtered three-bank live HTTP states return 200. Guest smoke checks keep cookies in memory and do not create or modify live records.

To start later from New_Satisbank:
    python database/enhancements/comparison_redesign/scripts/serve_comparison.py --port 5001

The approved table deployment is complete. A fresh .local-backups/comparison_redesign/pre_deployment.dpapi backup was captured and successfully decrypted for verification before the migration. All original objects/records/schema definitions were preserved; the only new schema object is sb_saved_comparisons, initially empty. Its actual normalized definition is checked against the deployment record during final integrity validation.

Current operational release views and genuine research remain empty. Live scores, ratings, qualitative feedback and service rankings therefore display truthful limited-data states. Fictional populated layouts are test evidence only. No reference-image banking values or fabricated claims were introduced.

All fifteen requirements are accounted for; service rankings remain explicitly unranked/data-limited as allowed by the request. Saved storage and flag thresholds use the user's explicit approvals. No unauthorized schema or scoring change occurred.

See ROLLBACK.md for a scoped rollback that preserves later legitimate user data. Work stops after this Comparison enhancement and awaits approval before further phases.
