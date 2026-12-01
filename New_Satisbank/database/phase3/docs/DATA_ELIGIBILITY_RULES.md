# Staging and Operational Eligibility Rules

## 4. Actual Manifest Readiness Enforcement

The actual Phase 2 cleaned_dataset_manifest.csv was inspected and fingerprinted before migration. Its counts match the approval:

| Readiness | Entries |
| --- | --- |
| DEMO ONLY | 3 |
| NEEDS VERIFICATION | 19 |
| QUARANTINED | 3 |
| READY FOR IMPORT | 2 |
| REFERENCE ONLY | 26 |
| STAGING ONLY | 4 |

Only service_taxonomy.csv and service_aliases.csv are READY FOR IMPORT, and neither was imported. sb_dataset_registry stores future manifest/hash/classification snapshots. sb_import_batches uses a composite FK to require exact registry readiness/classification and CHECK constraints to enforce routing: READY controlled data → CONTROLLED; eligible banking/secondary data → STAGING; DEMO ONLY synthetic data → DEMO; reference material → REFERENCE metadata only. QUARANTINED batches and direct OPERATIONAL import targets are disallowed.

The schema cannot independently inspect a CSV or establish truth. Phase 4 must load registry metadata only from the approved manifest, recheck hashes, and enforce the separate import approval. Root/DDL-capable operators can bypass controls; no existing credentials or account privileges were changed during this schema-only phase.


## 5. Staging and Operational Boundaries

All staging rows carry source_file, source_row, source_sha256, file identity, dataset/batch, raw_payload JSON, verification status and mapping status. Path/hash composite FKs reject mismatched lineage. Typed subtypes carry normalized bank/product/service/location/financial fields and an entity-type FK; a BANK row cannot silently masquerade as a BRANCH subtype. Raw unsupported categories and source claims remain available even when canonical mappings are NULL.

Canonical bank identity does not mean confirmed operation. sb_bank_identities defaults to UNKNOWN status. sb_operational_banks requires an active identity and VERIFIED CURRENT_BANK_OPERATION evidence for that same bank. Operational products/services/rates/fees require appropriately scoped VERIFIED evidence. Product-to-bank composite FKs enforce ownership in staging and operational layers. Stage IDs also match bank ownership when a release row references its typed source.

Approval/evidence fields express a human-reviewed assertion; SQL cannot determine whether an evidence URL or reviewer claim is genuine. Independent review and appropriately scoped source snapshots remain Phase 4 prerequisites. Deletion/identity updates are restricted by default FK behavior, not automatic cascades into user data.


## 7. Branch and Confirmed Map Eligibility

All 207 candidates can be staged with nullable coordinate pairs. Facility type, locator corroboration, historical closure date, current operating status, coordinate verification, hours and four independent evidence references remain separate. The eight source-correlated EastWest locator listings do not create operational branches. Historical closures do not set permanent current closure automatically.

An operational branch requires independently VERIFIED CURRENT_BRANCH_OPERATION evidence for its own bank. LOCATOR_LISTING and DATED_CLOSURE evidence fail the composite FK when used in that role. Coordinate proof must independently have VERIFIED COORDINATES scope for the same bank. Map approval requires a BRANCH facility, a valid coordinate pair, VERIFIED coordinate status and non-null coordinate proof. Missing coordinates, out-of-range coordinates and attempts to approve a coordinate-less branch were tested.

Confirmed-map reads must use sb_confirmed_map_locations, which also requires currently valid bank, branch and coordinate evidence. Expired evidence removes eligibility even if a stored release flag remains APPROVED. There are no confirmed map rows. This is a database boundary for future integration; the existing map/frontend implementation was not modified.


## 8. Services, Products, Rates and Fees

Future capacity covers 17 service categories, 42 explicit aliases, 1,421 bank-service evidence rows, 47 catalog product IDs, 505 mapping crosswalk rows, 362 rate rows and 96 fee rows. No hard table-size limits or fake rows were added to represent these counts.

Availability uses Available / Not Available / Unknown / Unverified independently of verification status. Broad/unsupported services may have NULL service_id while retaining the original category. Financial scope distinguishes BANK / SERVICE / PRODUCT / UNRESOLVED. Existing valid mappings (27 rate rows, 32 fee rows) are not treated as verified financial terms; 335 rate and 64 fee product relationships remain unresolved in the files.

Raw rate/fee descriptions, units, annual/monthly values, rate ranges, tiers, currency, conditions, dates, disclosure state and nullable numeric amounts have explicit columns or source JSON. No automatic annualization or zero substitution is performed. Undisclosed/missing/unknown fee amounts must remain NULL; inserting zero while those disclosure states apply is rejected. Balances/initial deposits remain nullable, with their original disclosure descriptions in source JSON.

Operational product-scoped rate/fee views also require a currently released product. Evidence and row validity windows control publication; a structurally valid mapping cannot by itself release stale or unverified terms.


## 9. Research, Demo and Secondary Data

sb_demo_responses, sb_demo_metrics and sb_demo_reviews are physically separate tables with mandatory DEMO ONLY/SYNTHETIC/DEMO constraints. They support 150/150/130 future synthetic rows without creating verified research outputs. Demo metrics join only demo respondents. Synthetic batches cannot feed banking staging. All demo tables are empty in Phase 3.

The 430 quarantined customer records were not imported and have no application research storage destination in this schema. Quarantined batch attempts were rejected in isolation. No satisfaction rating table/view derives verified findings from demo or unverified observations. sb_secondary_indicators separately stores national/historical series with geography/unit/year and appropriate evidence, not institution satisfaction scores.
