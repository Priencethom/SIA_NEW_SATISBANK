# Information accuracy and privacy validation

Reviewed against actual Python/JS readers, gates and presentation, plus Phase 4/5/6/7/8 and latest Nearby Banks, Bookmarks and Profile reports. validation/source_audit.json records paths, hashes and relevant lines. Functional checks assert the rendered statements; this is implementation consistency validation, not new external banking research or empirical validation of financial suitability.

## Sources and verification

| Category shown | Actual use and restriction |
|---|---|
| BSP | Existing source registry/research includes official classifications, listings and dated secondary indicators; a listing is not proof of a current local branch or satisfaction |
| Official bank websites | Collected descriptions, services and contact claims need scope/date verification and release |
| Official bank documents | Rates, fees, balances and terms depend on eligible dated disclosures and comparability |
| Customer satisfaction surveys | Genuine instruments are required; current genuine observation source is unavailable |
| Mobile app reviews | Eligible genuine feedback is required; present demo uses supplied synthetic labels, not a live feed/new sentiment model |
| Official branch locators | Collected branch addresses are candidates; map publication needs valid operation and coordinate evidence |
| OpenStreetMap | Map visualization and attribution; tiles do not verify operating status |

External URLs independently opened during review: [official BSP directory](https://www.bsp.gov.ph/SitePages/FinancialStability/DirBanksFIList.aspx) and [OpenStreetMap copyright](https://www.openstreetmap.org/copyright). The UI uses those exact pre-existing primary destinations. No new individual bank/source URLs or real-time bank-count claims were invented. Other categories use existing internal availability pages instead of fabricated external links. BSP's dynamic listing was not used to assert new current counts.

“Verified” is an explanation of sufficient fact-specific evidence, not a claim all imported rows are eligible. Operational evidence also needs the proper scope and effective dates; release views apply their own gates. “Needs Verification” describes staged information awaiting confirmation, not an added database enum. “Demonstration Only” describes synthetic/demo material, which is excluded from genuine/live results. “Unavailable” is an availability state, not a poor-performance rating. Historical, real and eligible are separate concepts.

## Preferences, research and actual functionality

The eight-question onboarding remains unchanged. Its personal wishes/current banks/services/priorities/access and three 1–5 importance answers are private matching inputs. Prospective expectations are not measured banking experiences. Customer Satisfaction Dimensions are Service Quality, Trust, Digital Banking and Customer Loyalty. Overall satisfaction is separate; it is not fabricated by averaging those dimensions. Loyalty is not an added onboarding importance question.

The latest source behavior was prioritized over historical reports. Bookmarks can persist actual two-/three-bank comparisons; Profile has existing Edit Profile, Change Password and questionnaire return. Nearby's optional current location and manual municipality selection are already implemented, but eligible map locations are currently absent. Analytics genuine survey/review feeds are unavailable; explicitly selected synthetic demonstrations remain separate. Service matching/ratings are described only when evidence is eligible. See recommendation methodology validation for exact scoring and limitations.

## Privacy implementation mapping

| Page explanation | Actual source behavior |
|---|---|
| Existing account/session and ownership protections | auth.py/app.py decorators, CSRF/session validation; signed-in IDs control Profile, preferences, saved banks/comparisons |
| New/changed passwords use existing secure hashing | existing registration/change-password hash and verification functions; no claim every historical row was cryptographically migrated |
| Preferences remain private and separate from public statistics | onboarding and module_data.user_preferences, owner-scoped Profile/Bookmarks; no new survey research from user answers |
| Location only after explicit detect/refresh, decline allowed | nearby_banks.js getCurrentPosition from user actions; no automatic watchPosition |
| Precise detected coordinates temporary, not saved to account/URL | Nearby uses page state; no local/session storage or account write for detected coordinates |
| Map/directions provider qualification | displayed-area OSM tile requests; Google Maps link includes branch destination, no automatically supplied user origin |
| Registered address is not current location | Nearby does not infer GPS from stored address |
| Haversine distance approximate, not travel route | existing JS straight-line calculation, no invented routing service |

The account page is not bank-grade certification. The application does not access bank balances/transactions or execute financial advice. There is no new location request on How It Works. Existing Privacy Policy/Terms content is untouched and actual links work.

## Limitations accurately disclosed

Current public release and confirmed map views are empty; staging candidates are not released. No approved genuine survey/review observation source or live sentiment feed exists. Missing evidence does not imply bad service. Product terms can change and eligible research has date/scope limits. Synthetic content is demonstration only and cannot fill matching gaps. No ratings, coordinates, verified-bank counts, source URLs or recommendations were fabricated. The exact requested academic SIA banking disclaimer is present.

The audit introduces no new research decision or Phase 9 subphase. It does not certify bank safety, investigate private records or empirically validate the existing engineering threshold.
