# How It Works redesign and informational integration

Completed 2026-11-28, Asia/Taipei. Authorized scope: the existing main How It Works content only. All 16 requirements are implemented and validated. No next enhancement or Phase 9 work was started.

## Outcome and requirements

The page now explains available features, evidence and privacy in ordinary language, with eight working navigation cards. It accurately describes the unchanged recommendation engine rather than promising unsupported ratings or live banking coverage.

| No. | Requirement | Implementation | Evidence |
|---|---|---|---|
| 1 | Page Headline and Description | Complete: Shared How It Works title reused; requested description supplied only by this route. | [Screenshot](screenshots/after/introduction_1366.png) |
| 2 | Banking Information for Your Decisions | Complete: Concise purpose, limitations and four feature highlights. | [Screenshot](screenshots/after/introduction_1366.png) |
| 3 | How to Get Started | Complete: Four numbered steps reuse current registration and eight-question onboarding. | [Screenshot](screenshots/after/getting-started_1366.png) |
| 4 | Explore the System | Complete: Eight actual existing modules and availability-qualified descriptions. | [Screenshot](screenshots/after/explore_1366.png) |
| 5 | Clickable System Navigation Cards | Complete: Whole-card native anchors with url_for, focus states and existing guards. | [Screenshot](screenshots/after/explore_1366.png) |
| 6 | Sources and Verification | Complete: Seven source categories with genuine existing public URLs or honest internal availability links. | [Screenshot](screenshots/after/sources_1366.png) |
| 7 | Data Verification Status Explanation | Complete: Verified, Needs Verification, Demonstration Only and Unavailable; scope and dates explained. | [Screenshot](screenshots/after/sources_1366.png) |
| 8 | Your Preferences and Research | Complete: Separate private wishes/importance from measured research and prospective expectations. | [Screenshot](screenshots/after/preferences-research_1366.png) |
| 9 | Customer Satisfaction Dimensions | Complete: Service Quality, Trust, Digital Banking and Customer Loyalty; overall measure remains separate. | [Screenshot](screenshots/after/satisfaction_1366.png) |
| 10 | Content-Based Bank Matches | Complete: Actual weighted evidence matching; six conceptual groups, true unsupported criteria and current weighting. | [Screenshot](screenshots/after/matching_1366.png) |
| 11 | Recommendation Process Explanation | Complete: Six numbered HTML/CSS stages; grid on desktop, vertical mobile; no new matching logic. | [Screenshot](screenshots/after/process_1366.png) |
| 12 | Match Score Explanation | Complete: Weighted fit among assessable needs; 85% illustration explicitly labelled with no real bank. | [Screenshot](screenshots/after/scores_1366.png) |
| 13 | Evidence Coverage Explanation | Complete: Weighted assessable share; 90% illustration, actual 70% config and other gates; A/B comparison. | [Screenshot](screenshots/after/scores_1366.png) |
| 14 | Data Privacy and Security | Complete: Existing account/session/ownership/hash protection; precise optional location behavior and legal links. | [Screenshot](screenshots/after/privacy_1366.png) |
| 15 | Data Availability and Limitations | Complete: Banking/financial/research/reviews/matching/maps/demo gaps distinguished from poor performance. | [Screenshot](screenshots/after/limitations_1366.png) |
| 16 | Important Banking Disclaimer | Complete: SIA academic course project, not financial advice, bank endorsement or production banking. | [Screenshot](screenshots/after/notice_1366.png) |

The headline is displayed once by the existing shared header. The exact requested supporting description is supplied by the How It Works route. Shared header/sidebar source, arrangement, logo, notification control and profile dropdown were preserved; only this requested page description changes in the rendered header.

## Visual implementation

All main and nested cards have #FFFFFF computed backgrounds at all ten browser/viewport combinations. Scoped CSS uses royal blue #0052CC, canvas #F4F6FA, dark slate #102442, muted slate #556984, subtle slate borders, soft outer shadows, rounded 16px/12px cards and inset icon shadows. Existing palette status colors are green #16A34A and amber #D97706; progress bars remain royal blue. The teal token #0F766E is reserved in the scoped palette; it is not used to imply a rating. Typography inherits the application font.

Spacing, raised surfaces and icons follow the existing Dashboard and Bank Profile design. Main cards have no tinted/gradient backgrounds. Keyboard outlines are visible; source/status information includes words and icons, not color alone. Grids stack at mobile widths and no horizontal overflow was detected. No page-specific JavaScript, simulator, framework, animation library, API or cloud service was added.

## Actual methodology and availability

The current engine remains weighted content-based matching. The six visible groups organize criteria; they are not six equally weighted scores. Saved 1–5 service quality, trust/security and digital importance values weight the respective research criteria. Other applicable needs use the existing default weight; repeated priorities do not multiply the same criterion. Current banks receive neither an automatic score bonus nor exclusion.

Match Score is weighted fit among assessable criteria. Evidence Coverage is the weighted share of applicable criteria that can be assessed. The unchanged minimum is **70%**, read from recommendation_config.DEFAULT through the route, with at least two assessable criteria, positive relevant support, positive match and the existing preference, retrieval and operation-evidence gates. The threshold is an engineering requirement, not an empirically validated suitability boundary. See [method consistency](RECOMMENDATION_METHODOLOGY_VALIDATION.md).

Missing/unsupported criteria remain unassessed. The current reader has no eligible satisfaction measures; genuine survey/review observation feeds are unavailable. Synthetic Analytics material is explicitly a demonstration and does not enter live recommendation evidence. Accessibility matching can assess confirmed physical branch presence, not distance, ATM/mobile/web access; Nearby Haversine distance remains separate. Processing speed and opening hours remain unassessed. These gaps are stated on the page.

The 85%/90% and 95%/40% examples are labelled illustrations with no actual bank. The latter fails coverage despite its high match. Neither illustration is advertised as a real recommendation.

## Validation

| Suite | Result | Evidence |
|---|---|---|
| Content, route, privacy and method assertions | 86 passed / 0 failed | [Actual results](validation/functional_results.json) |
| Native browser navigation and keyboard interaction | 33 passed / 0 failed | [Actual results](validation/navigation_results.json) |
| Responsive browser checks | 100 passed / 0 failed | [Actual results](validation/after_browser.json) |
| Existing engine regression tests | 18 passed / 0 failed | [Actual results](validation/engine_results.json) |
| Existing template/encoding regression tests | 4 passed / 0 failed | [Actual results](validation/encoding_results.json) |
| Live integrity and source preservation | 94 passed / 0 failed | [Actual results](validation/integrity_after.json) |
| Local startup and guest renders | 10 passed / 0 failed | [Actual results](validation/local_startup_results.json) |

Browsers: Edg/158.0.4370.45 and Chrome/158.0.8127.37. Both tested at 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. There are 27 PNGs: five before, ten after full-page captures and twelve section details. [Screenshot inventory](screenshot_inventory.csv). All eight native card links, Tab/Enter, focus, legal links and optional Profile link passed. Signed-in routes, guest restrictions, anonymous login and incomplete-onboarding guards passed. All functional/navigation mutations were confined to unique disposable database restores, which were dropped.

The initial remote font attempt recorded five icon-font delivery failures. Reproducible before/after screenshots use a **test-only cache of the existing pinned Remix Icon 4.6.0 CSS/font**, with license and SHA-256 manifest. Runtime shared source was not modified. All used classes and rendered glyphs passed against that version; this does not certify live CDN availability. See [browser report](RESPONSIVE_BROWSER_REPORT.md). An initial navigation harness also incorrectly required a Dashboard h1 and tested focus before keyboard input; the corrected native-keyboard and destination checks pass in both browsers. Both initial attempts are retained.

## Changed application files

Only these three existing files changed; no application file was added:

- [modules.py](../../../modules.py): existing How It Works route supplies the requested description and existing immutable scoring config; no page-specific SQL or engine evaluation.
- [how_it_works.html](../../../templates/6-general/how_it_works.html): informational structure, actual navigation, labelled examples and accessible HTML/CSS process.
- [how_it_works.css](../../../static/css/6-general/how_it_works.css): page-scoped responsive white Soft UI.

[Modified inventory with before/after hashes](modified_file_inventory.csv). New artifacts are documentation, test scripts, validation JSON/text, screenshots and test-only icon assets inside this enhancement directory. Application code stays in its original directories.

## Integrity and rollback

The independent pre-edit [baseline](integrity_baseline.json) covers 1665 existing files and 43 database tables/views. The protected pre-edit backup at .local-backups/how_it_works_redesign/pre_redesign.dpapi was checksum/decryption verified. It must remain private and is not included in this documentation directory.

All 43 record fingerprints and schema hashes match. All seven live users, two preference rows, two saved-bank rows and the one legitimate existing saved comparison are preserved. No schema or live record change occurred. All datasets, bank logos, Phase 9 evidence, earlier reports, authentication, onboarding, engine/config, Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Bookmarks and Profile sources remain unchanged. No runtime-log integrity exception was needed.

Shared header/sidebar source is identical. Before/after DOM/style comparisons pass after normalizing only the requested page description and allowing natural description wrapping/scrollbar width. [Preservation results](validation/header_sidebar_preservation.json), [database/dataset report](DATABASE_DATASET_INTEGRITY_REPORT.md), [rollback](ROLLBACK_INSTRUCTIONS.md).

Local loopback instances on ports 5000 and 5001 were refreshed only after identifying their exact SatisBank source, without restarting the database. Both serve the current page and 70% config through the existing guest flow.

## Remaining limitations and completion boundary

No missing bank data, research, coordinates, ratings, credentials or source URLs were fabricated. The present live release views contain no eligible operating banks, public products/services/rates/fees or confirmed map locations; staging data is not substituted. Future genuine evidence requires its existing verification/release process, outside this enhancement. The page does not claim full bank coverage, financial suitability guarantees, continuous tracking, regulator endorsement, bank-grade certification or production readiness.

Headless tests cannot certify every assistive technology or remote provider availability; no screen-reader user study or physical touch-device study was performed. Existing shared runtime icon delivery still depends on its CDN. Informational content, route behavior, responsive rendering, keyboard operation, integrity and the local checkout were verified. No additional schema approval or pending implementation is required for this scope. Stop here and await the user's approval.

Final deliverable verification: [actual link, inventory, PNG, encoding, test-result and credential-pattern checks](validation/deliverables_validation.json). All final checks passed.
