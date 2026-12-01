# Bank Profile layout and integration

The page extends module_base.html and adds only its own scoped Bootstrap grid excerpt, stylesheet and deferred script.

The 25%/75% desktop columns hold the directory and profile panel. The directory's list scrolls independently; its column remains sticky while the user explores the long selected profile. Below 992px the directory appears above the profile. A Return to Bank List anchor supports navigation on small screens.

The initial state contains only the directory and one No Bank Selected card. It selects nothing automatically. A valid canonical deep link selects that identity; even the six additional canonical identities outside the original inventory retain their existing deep-link behavior.

The selected profile presents the seven approved rows. Empty data is explicit N/A or explanatory text. Chart containers remain white, and no unsupported bars/radar shapes are rendered.

## Data path

/ bank-profile GET
→ existing authenticated/guest guard and connection factory
→ consistent read transaction
→ bank_profile_data.directory (imported MariaDB lineage + canonical identity + resolved alias joins)
→ existing bank_profile, satisfaction, released bank, service/product/rate/fee, confirmed-location and saved-bank retrieval
→ bank_profile_data presentation context
→ bankProfile.html and _profile_panel.html

The directory lineage source is cleaned/bank_master_and_scope/bank_master.csv with the existing PHYSICAL_BANK_SOURCE_CLAIM scope value stored in imported JSON. This is an inventory inclusion rule, not a claim of confirmed operation. stage_id plus exact bank_id establishes the canonical mapping. A missing/conflicting mapping becomes an unresolved entry and never acquires someone else's financial information.

Bank-specific requests still validate against the full canonical catalog. Search accepts up to 100 characters; supported classifications are validated. Query values remain SQL parameters.

## Ratings, ranking and feedback

The existing dashboard_data.summarize function is reused unchanged. Its evidence dates, measurement scopes, samples, scale, source and comparability gates apply. For each selected bank, shared summary results supply scale-aware cards. Global incompatible dimension contexts are withheld.

Ranking counts all eligible explicit overall measures, beyond Dashboard's ten-row preview. Competition rank is one plus the number of eligible values strictly greater than the selected value; ties use 1,1,3. It uses the same eligibility and underlying numerical values as Dashboard. Overall satisfaction is never derived from other dimensions.

The radar has exactly service_quality, trust_security, digital_banking and loyalty. All four must exist with a common scale and research context. Overall satisfaction is separate. When only some dimensions exist, the bar chart labels the missing dimensions N/A and the radar explains why no shape is drawn.

A future aggregate feedback_summary may be attached to an eligible explicit overall research measurement, containing summary, positive and concerns aggregate themes. Only this approved aggregate contract is rendered, with the measurement's count/context/source. No raw respondent or synthetic review table is read. The current shared service supplies no such facts.

## Existing banking services

Eligible service names/categories come from the existing 17-category catalog and release joins. Products show only fields present in eligible retrieval output. Product_id associates rates/fees, while the raw basis, currency, disclosure status, conditions and dates remain explicit. Unknown fees stay unknown. The current schema/retrieval does not expose additional approved product descriptions/eligibility fields, so they are not invented.

Safety information uses eligible current-operation evidence/classification where present. It does not infer insurance coverage or the absence of risks/advisories. There is no numerical safety rating. Confirmed branches use the existing confirmed map-release service only. The map action passes bank=canonical_id to Nearby Banks and never requests location permission itself.

## Bookmark and Comparison

POST /bank-profile?bank=canonical_id validates the existing CSRF token, session ownership, selected bank and save/remove action. It calls the existing change_saved_bank service and redirects back to the same profile only after success. Saved Banks reads the same table. Repeated saves remain idempotent.

The asynchronous client parses the returned server-rendered profile after successful persistence. It does not store bookmark state in localStorage or claim success optimistically. Failure retains the old profile and announces an error. The native POST form remains the no-JavaScript fallback.

Add to Comparison uses the existing candidate parameter. Selection of additional banks and the two-/three-bank limit remain the Comparison module's responsibility.

## Progressive updates

Directory cards are ordinary canonical links. JavaScript intercepts ordinary clicks, preserves query/filter controls, fetches the page, replaces only the information panel and updates history. AbortController plus a monotonically increasing request token prevent stale responses from replacing a newer bank. Back/Forward reloads the matching server-rendered profile.

Only the directory's scroll position changes automatically for direct links. The application header/sidebar are not moved by selection initialization. A labelled loading status and aria-busy distinguish loading from unavailable evidence. Errors never leave an indefinite loading state.

## Reproducing checks

From New_Satisbank:
    python database/enhancements/bank_profile_redesign/scripts/run_profile.py after
    python database/enhancements/bank_profile_redesign/scripts/verify_integrity.py
    python database/enhancements/bank_profile_redesign/scripts/finalize_report.py

These use the existing verified protected baseline and disposable restored databases. Do not recapture or overwrite the historical baseline to rerun tests. Existing MariaDB/Python dependencies and Microsoft Edge are required. The scripts preserve historical validation output directories.
