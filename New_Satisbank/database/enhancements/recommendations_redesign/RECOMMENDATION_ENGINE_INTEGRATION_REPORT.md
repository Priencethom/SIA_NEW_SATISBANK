# Phase 7 integration and preservation

recommendation_engine.py, recommendation_config.py and module_data.py are byte-identical to the pre-enhancement baseline. The existing recommend() / evaluate() service and version 7.1 configuration remain the sole scoring implementation. No additional ranking, normalization, weights, coverage bands or eligibility policy was created.

A Recommendations GET runs in the existing repeatable-read snapshot. It reads the authenticated user's current normalized preferences, calls the engine with those preferences, then enriches only the engine's qualified results with existing logos, verified classifications, research summaries and saved-bank state. Catalog membership never forces a recommendation. Complete keyset retrieval of released banks/services/products/rates/fees remains in module_data.recommendation_rows, before any display filtering or six-card pagination.

The default order is the engine order: descending score, coverage and supported criterion count, with canonical ID determinism. The engine's original rank/tied fields are preserved; filtering/pagination do not renumber them. Other sort orders change display order only.

Financial disclosure details reuse the unchanged financial_matches helper over the full eligible candidate set and exact original criterion registry. Only records belonging to the helper's selected comparable group, whose assessed value equals the original criterion value, are displayed. Product name, currency, product scope, effective/expiry dates, annual period or fee frequency/schedule and conditions remain explicit. Different currencies or incompatible terms do not generate a financial comparison. Relative-low financial values are separated from confirmed nonmatches.

Original account/auth/recommendation test definitions passed unchanged in a disposable restored database: 34 profile/registration cases, one complete authentication flow and 18 Phase 7 engine scenarios. New cases compare view scores/coverage/ranks against the unchanged engine and independently expected fixture values. No live recommendation/research fixtures were inserted.
