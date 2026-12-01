# Information accuracy and methodology validation

The actual implementation is authoritative. Source hashes/function lines in validation/source_audit.json reference app/auth/account_profile/modules/onboarding; Analytics readers/statistics; recommendation config/engine; Nearby, Comparison and Bookmarks; plus Phase 4–8 and latest related enhancement reports. No external banking fact or new Phase 9 research was introduced.

| Help content | Source truth and scope |
|---|---|
| Registration/login | auth.registration_form/account_form; required full name/address/email/terms, existing password rules, onboarding redirect |
| Profile and changed email | account_profile.save_personal checks the current password when email changes; no email-link/OTP service |
| Change Password | account_profile.change_password requires current password, different valid confirmed new password; existing hash/session renewal |
| Forgot Password | auth.install_auth enables only configured demo mode/email whitelist and is_demo accounts; no production recovery email |
| Preferences | onboarding existing eight-question schema; Profile review/edit/save and existing return; private wishes are not research |
| Survey ratings | analytics_statistics.eligible/unique/survey_summary/descriptive: evidence/consent/release checks, existing comparable customer responses, matching instrument/population/period/scale, mean for each independent measure |
| Overall vs four dimensions | Overall satisfaction is separately recorded; Service Quality, Trust, Digital Banking, Loyalty are separate; no invented aggregate of four |
| Research availability | analytics_sources.survey/reviews unavailable; module_data.satisfaction returns no eligible metrics; synthetic demos require explicit selection and do not feed live matching |
| Matching | recommendation_engine registry/score_candidate/evaluate; weighted evidence matching, six organizational groups, not six equal scores |
| Match and coverage | Match=100×assessable weighted fit/assessable weight; Coverage=100×assessable weight/applicable weight; unknown excluded from fit, retained as coverage gap |
| Eligibility | DEFAULT coverage70, minimum2assessed, positive match/relevant support plus valid saved preferences, weights, retrieval and operation evidence; current-bank selection gets no automatic bonus/exclusion |
| Unsupported needs | Proximity/ATM/mobile/web access, processing speed and hours remain unassessed; no bank-size/licensing/app-existence substitute for experience |
| Comparison | comparison_data/store/modules: two/three different banks, category filter, real owner-scoped save/duplicate prevention |
| Bookmarks | bookmarks_data/modules: existing saved-bank and saved-comparison records, remove confirmation, reopen current evidence/preferences |
| Nearby | nearby_data/nearby_banks.js: explicit detect/refresh or manual municipality; current eligible branches only; Haversine straight-line km, not route/time |
| GPS privacy | temporary page state, not account/URL; no watchPosition or automatic residential geocoding; displayed-area tile and destination-only directions caveat |
| Navigation/legal | actual url_for endpoints; existing auth/onboarding guards; original legal pages untouched |
| Project identity | SatisBank2.0/SIA academic project; university/campus wording supplied explicitly in the authorized brief, with no independent earlier institutional attribution located |

The current engineering threshold is rendered from DEFAULT, not a shadow threshold. A temporary 95%/three-assessed config patch during an isolated render verifies both FAQ and guide update, and is restored; the source configuration never changes. Existing engine regression tests pass.

FAQ wording distinguishes preferences/expectations from measured existing-customer experience, genuine eligible evidence from synthetic or historical records, unavailable from zero/poor performance, and preference Match Scores from satisfaction. No customer satisfaction formula was invented: the explanation is restricted to the actual survey arithmetic mean and independent overall measure. No real rating or illustrative bank recommendation was created.

Missing contact configuration is disclosed. New/changed password hashing is explained without claiming every historical password was migrated. A valid configured mailto has only a fixed subject, no private account content; no ticket form, chatbot or email service is implied.

The information checks confirm implementation consistency and the authorized project description. They do not establish scientific suitability boundaries, bank safety, university endorsement or production certification. Any future genuine data requires its existing verification/release process.
