# Phase 5 integration guide

## Questionnaire and storage

The existing user_preferences.user_id primary key permits one JSON document per account. The existing updated_at timestamp records a save. users.onboarding_completed records completion. The survey derives ownership exclusively from the authenticated session. Saving the document and completion flag uses one transaction, serialized with a user-row lock.

| Question | Option source | Version 2 storage |
|---|---|---|
| Q1 client type | existing, prospective | onboarding.client_type |
| Q2 banks | sb_bank_identities, alphabetical | onboarding.current_banks, other_bank |
| Q3 services | sb_service_categories, alphabetical | onboarding.services, other_service |
| Q4 priorities | Q4 in sb_onboarding_option_mappings | onboarding.preferences using PREF_01 through PREF_10 |
| Q5 service quality importance | 1 through 5 | onboarding.service_quality integer |
| Q6 trust and security importance | 1 through 5 | onboarding.trust_security integer |
| Q7 digital banking importance | 1 through 5 | onboarding.digital_banking integer |
| Q8 accessibility | four individual channels and No specific preference | onboarding.accessibility |

Other and Not sure yet are survey values. SVC_OTHER remains the separate database category Other Banking Services. Manual text has a 120-character limit. A prospective client saves an empty active current-bank list and empty other_bank text.

The JSON has version=2 and a canonical onboarding object. Existing top-level client_type, current_banks, services, preferences, accessibility and three string importance fields remain available. Top-level services contain readable taxonomy names and priorities contain their original labels. The existing recommendations consumer continues its existing string intersection logic. Its matching logic remains dependent on the older static catalog until a separately approved integration.

## Compatibility

All 127 database mappings are read without modification. There are 91 resolved mappings, five unresolved Q2 mappings and 31 unsupported mappings comprising 30 Q3 options and Q2 Other.

The compatibility reader first checks canonical IDs, then exact onboarding mappings, then reviewed aliases. Explicit unresolved and unsupported mapping decisions take precedence over alias inference. The five unresolved bank identifiers remain family-savings-bank, bank-of-pangasinan, pr-bank, rural-bank-of-pangasinan and rural-bank-of-san-fabian.

A read of version 1 resolves supported choices into a separate view and retains unmatched strings in answers.legacy. An intentional save retains the original version 1 JSON as legacy_original. Previously saved unmatched choices remain in onboarding.legacy and are displayed as history. Digital-only banking and Combination of physical and digital banking remain in this history. New users select the individual channels. There is no automatic migration of stored answers.

The current profile consumer receives readable preference fields. The recommendations consumer continues receiving the original top-level representation and existing matching results.

## Phase 6 retrieval

Use the established connection factory and the authenticated session account identifier.

~~~python
from onboarding import get_user_preferences

conn = get_db_connection()
try:
    view = get_user_preferences(conn, session["user_id"])
finally:
    conn.close()
~~~

The result contains answers with canonical selections, display with readable labels, legacy with unresolved or unsupported strings, importance_weights with integers, completed, and updated_at. Callers must enforce authentication and ownership at their route boundary. Database and unsupported-document errors must be handled with a recoverable error response.

Catalog retrieval queries the identity and service vocabulary tables. This supplies identity and preference labels. Operational eligibility requires its own source evidence and release process.

## Validation and testing

From New_Satisbank run python -B database/phase5/scripts/verify.py. The script restores the existing encrypted backup into a unique disposable database, executes survey and authentication tests, removes the test database, then compares every live table/view fingerprint in a read-only transaction. The browser checks require the installed Edge browser and websocket-client. HTML assertions use the installed Beautiful Soup package. These are test tooling dependencies.

The no-JavaScript form displays all four sections, applies conditional visibility through CSS and posts to a server-generated review. Edit returns submitted answers to the form. Save validates them again. With JavaScript, the existing wizard displays a readable final summary and submits directly after step validation.

