# Phase 7 recommendation inputs

The old recommendation context compared saved service strings against bank_data.py. It displayed static catalog matches without release evidence. Phase 6 removed that execution path and replaced the page with a readiness state. The historical bank_data.py file remains available for audit. There are zero active runtime imports of that file in app.py, auth.py, modules.py or module_data.py.

Phase 7 can call module_data.recommendation_inputs(conn, session["user_id"]). The result includes the Phase 5 preferences view, eligible services, products, rates, fees, satisfaction and a readiness status. It contains no match percentages or rankings.

| Field | Source | Interpretation |
|---|---|---|
| preferences.answers | onboarding.get_user_preferences | Canonical IDs, special selections, manual text and legacy history |
| preferences.display | Phase 5 reader | Readable user-facing selections |
| preferences.importance_weights | Phase 5 reader | Three integer values from 1 to 5 |
| services | sb_public_services | Currently eligible bank-service availability |
| products | sb_public_products | Currently eligible product facts |
| rates | sb_public_rates | Scoped financial disclosures, units, dates, tiers and null values |
| fees | sb_public_fees | Scoped schedules, disclosure states and nullable balances |
| satisfaction | Empty supported response | The approved schema has no verified customer-research fact table |

Identity catalogs and taxonomy define choices. They provide no bank-specific capability or performance proof. Any recommendation process must distinguish user priorities from satisfaction measurements, unresolved choices from canonical identities, missing amounts from numeric zero, bank-scoped from product-scoped disclosures, and expired evidence from current eligibility.

The current live eligible service, product, rate, fee and confirmed-location results are empty. Bank operation and terms require scoped review. Comparable customer research requires an approved schema and verified input process. Distance requires confirmed coordinates and voluntary browser location. No verified service-quality or bank-safety measurements are available.

The service returns at most 200 eligible rows per financial dataset. Phase 7 must add reviewed pagination or batch retrieval before evaluating a larger released corpus. Selection, candidate eligibility, financial comparability, evidence coverage, explainability and ranking behavior require their own approved requirements.

Keep all preference access authenticated. Derive user_id from the session and use the existing connection factory. Do not read synthetic demo tables for recommendations. The demo query path remains confined to Analytics after explicit classification selection.

