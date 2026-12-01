# Service Explorer mapping and comparability

Operational input is MariaDB only. The existing Bank Profile directory supplies the original 43-entry scope; aliases and IDs are not copied into an independent list.

Categories come from sb_service_categories, with 17 existing IDs/names. UI optgroups are display organization only. sb_service_aliases retains its 42 mappings. No Agricultural/Salary/OFW loan category is invented; only supported existing service/product mappings are used.

| Display | Existing service |
|---|---|
| Canonical identities and aliases | bank_profile_data.directory; sb_bank_identities; RESOLVED sb_bank_aliases |
| Bank overview/website | module_data.bank_profile and eligible operational profile evidence |
| Satisfaction/ranking | module_data.satisfaction; unchanged bank_profile_data.research |
| Aggregate feedback | unchanged bank_profile_data.feedback contract |
| Available/unavailable services | module_data.eligible_services; sb_public_services |
| Product name/category | module_data.products; sb_public_products |
| Rate/unit/period/tier/conditions/dates | module_data.interest_rates; sb_public_rates |
| Fee/opening deposit/maintaining balance | module_data.fees; sb_public_fees |
| Overall personalized score | unchanged recommendation_engine.recommend, full saved preference scope |
| Comparable disclosures, no service rank | unchanged recommendation_engine.financial_matches |

Services filter directly by selected category. Products filter by their approved category. A disclosure filters by its own category; when that is absent and scope is PRODUCT, an eligible associated product supplies the category. A conflicting direct category is never overridden.

Only returned eligible fields are displayed. The current public product view does not expose additional approved descriptions, eligibility details, collateral, loan terms or rewards; these are omitted until supported through an authorized retrieval contract. Unknown financial values remain unknown. Not applicable and confirmed unavailable are not interpreted as missing or zero.

Existing comparability checks retain product association, service, currency, disclosure status, effective/expiry dates, conditions, annual period/unit/tier or fee frequency/schedule. Monthly/annual conversion, currency conversion, promotional equivalence and maturity equivalence are not invented.

No approved general service-ranking methodology exists. Top Banks by Service therefore provides an explicit limited-data/unranked state, optionally showing comparable financial evidence groups without positions. It never ranks banks by service count or reuses personal flags as a service rank.

General ratings and personal recommendation scores do not depend on the Service Category UI filter. Service/category URLs preserve the selected banks and use server validation. Reopened saved comparisons recompute all current information.
