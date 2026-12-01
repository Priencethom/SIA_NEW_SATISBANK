# Research source mapping

| Source | Current storage and retrieval | Eligible output |
|---|---|---|
| Bank directory | bank_profile_data.directory; original inventory reconciliation; sb_bank_identities and existing alias mapping | 43 approved directory entries; 49 canonical identities preserved |
| Banking services | sb_service_categories and sb_service_aliases; comparison_data.category_groups | Exact existing 17 canonical categories and 42 aliases |
| Genuine survey | Existing module_data.satisfaction returns no eligible measurements; no approved raw observation store | Honest N/A ratings/counts and empty raw statistics/distributions |
| Genuine app reviews/sentiment | No approved genuine review observation or sentiment-result store | Honest unavailable states; no app-star-to-sentiment inference |
| BSP | sb_secondary_indicators + sb_source_evidence; SECONDARY_INDICATOR, VERIFIED, in-date, official BSP URL | Published indicator/value/unit/year/geography/report/source; currently zero eligible records |
| Demonstration survey | sb_demo_responses + sb_demo_metrics, both SYNTHETIC / DEMO ONLY | Explicit-only synthetic respondent counts and five separate ratings |
| Demonstration app reviews | sb_demo_reviews, SYNTHETIC / DEMO ONLY, selected JSON fields only | Explicit-only app ratings and existing designed sentiment labels |

Operational Analytics uses MariaDB. Original workbooks and cleaned CSVs are inspected only by one-time catalog validation, not on each request. The source audit reads schema/counts and whitelisted demo fields; it does not ingest quarantine files. The original E_Services & products.xlsx archive structure is readable, and all cleaned taxonomy/alias pairs exactly match MariaDB.

The existing 43-row Bank Profile reconciliation is reused, including its checksum, with no new identity mapping. Additional canonical IDs remain valid for existing deep links and appear as an explicitly labelled extra selection only when linked; they are not relabelled as original inventory entries. The default dropdown has 44 choices including All Banks. A directory listing does not establish current operation, local branch presence or verified research coverage.

The genuine-observation adapter contract is documented in RESEARCH_STORAGE_PROPOSAL.md. It is a guarded future integration boundary, not a deployed store or a claim that raw observations currently exist. Existing approved released aggregates can be displayed through the unchanged Dashboard eligibility/weighted-mean helper, but cannot provide raw median, SD or distributions. There are no such eligible aggregate measurements at this baseline.

Private users, user_preferences, saved banks/comparisons, registration addresses and onboarding answers are never Analytics research sources. Legacy private Analytics links redirect to Profile for an account or Login for a guest. No preference values are displayed publicly.
