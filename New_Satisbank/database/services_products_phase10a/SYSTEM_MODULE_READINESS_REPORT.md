# System Module and Academic Demonstration Readiness
**Assessment/proposal only; no application or mode change.**

## Current source inventory
- Canonical bank master49, service taxonomy17, localities48: already integrated for identities, choices and relationships.
- Synthetic response/metric tables150 each and synthetic reviews130: already in separate DEMO ONLY tables, all 49 bank IDs represented. Existing Analytics exposes an explicit synthetic classification.
- Clean source files: 1datasets/datasets/cleaned/customer_satisfaction/synthetic_demo/Synthetic_Responses.csv, Synthetic_Metrics.csv and Synthetic_Reviews.csv. Original D_Customer satisfaction.xlsx also has “Real”/template worksheets; their names do not prove real research. Imported counterparts are explicitly QUARANTINED and must not be relabeled as genuine observations.
- Service/product staging605 products,517versions,455 rates,558 fees: present but no public operational release. Phase 10A narrows useful review packages without importing more.
- Branch candidates207 across43 bank identities: addresses exist, coordinates0, confirmed map points0.
- BSP_Secondary_Data.csv:10 secondary observations; released sb_secondary_indicators0. National statistics are not bank- or Pangasinan-specific customer satisfaction.
- Bank Safety Insights: BSP identities/classifications and dated PDIC membership support sourced factual notes only. No approved safety/solvency or trust-score dataset was established.

Read-only probes and source paths are recorded in validation/MODULE_DATA_AVAILABILITY.json, ACADEMIC_MODE_FEASIBILITY.json, DEMO_APPLICABILITY_COUNTS.json and DEMO_DIMENSION_BANK_COVERAGE.json.

## Module assessment
| Module | Available now | Remaining integration / limitation |
| --- | --- | --- |
| Dashboard | Canonical49 identities, stored preferences, separate synthetic metric cohort | Stage3 demo aggregate/ranking adapter and visible synthetic labels; verified satisfaction reader currently empty. |
| Comparison | Current2–3 bank selection and public-data readers;59 targeted products,31 rates,75 fee/balance disclosures in this review package | Release approved records; add separate demo rating data adapter. Do not score incompatible rates or undated fees. |
| Analytics | Existing explicit synthetic classification reads150 responses/150 metrics/130 reviews; bank/respondent filters supported | Service/year linkage absent for synthetic cohort; review sentiment has no respondent relationship. BSP10 rows need scoped integration. |
| Recommendations | Existing preferences/taxonomy/evidence-gated engine and explanation paths | Verified financial comparative groups incomplete. Demo illustration needs explicitly separate provenance-aware adapter, not fake VERIFIED inputs. |
| Bank Profile | Canonical identity, public profile/product/service/financial readers;34 conditional bank profiles | Release actual records and add clearly labelled demo satisfaction/feedback summaries; safety facts cannot become a solvency score. |
| Nearby Banks | 207 staged branch candidates across43 bank IDs;48 localities | No staged coordinates and zero confirmed map points. No real branch map/distance demo until genuine coordinates and branch evidence are integrated. |
| Saved Banks / comparisons | Existing per-user saves and ownership handling;2 saved banks/1 saved comparison preserved | Continue canonical-ID saving; mode context may be display/filter state and must never alter saved ownership. |
| Profile / Onboarding | Existing8 users/2 preferences;49 bank and17 service choices | No UI/auth/profile changes required; show which data mode informs explanations after Stage3 approval. |
| How It Works | Existing process and evidence explanations | Stage3 copy can explain academic versus verified modes without redesign or fabricated guarantees. |

## Two-mode implementation proposal
**Verified Data Mode** should retain the current default and existing sb_public_* views, confirmed-map view, source scopes and recommendation checks. Never fall back to synthetic, historical, conflicting or unreviewed data to fill empty verified panels. module_data.satisfaction currently returns[] because the schema has no eligible genuine customer-research fact adapter.

**Academic Demo Mode** should be a deliberate, clearly named display/data context approved for Stage3. Reuse sb_demo_responses/metrics/reviews and their DEMO ONLY/SYNTHETIC labels, rather than creating parallel tables or promoting them into operational evidence. Every affected chart, bank rank, feedback panel, score, explanation and export must retain a visible “Synthetic academic demonstration” label. The current Analytics synthetic option is an existing feature, not a newly activated global mode.

An explicit per-request/session mode selection can route to existing verified readers or separate demo readers. Validate allowed mode values; cache/filter results by mode and canonical bank IDs; do not mix provenance within one score. Keep the header/sidebar/navigation/layout intact. A minimal existing-content control plus card-level labels may be proposed later; none is implemented now.

Demo satisfaction summaries/rankings should be dynamically aggregated from stored metrics with dimension-specific sample counts, documented tie handling and missing values preserved.130 Existing responses have service/trust/loyalty measurements; digital has95.20 Prospective rows have no experience ratings and must not be treated as customer-experience data.35 Existing digital scores are missing. Bank coverage is49 for service/trust/loyalty and48 for digital. Small synthetic samples imply no claim of statistical or real-world bank ranking validity.

Bank/respondent filters exist for synthetic responses. There is no supported synthetic service/year relationship, and review sentiment has no respondent-type relation; keep explanatory unavailable states instead of inventing joins. Existing sentiment labels are demonstration data, not verified app-store/customer research. Do not invent text, coordinates or financial prices for real banks.

For demo recommendation illustrations, reuse existing configuration/math where appropriate through a **separate, explicitly demo-labeled input/result adapter**. Never manufacture VERIFIED measurement rows to trick the production evidence gate. Preserve the current verified engine and thresholds. Display provenance-aware explanations. Financial comparisons/scoring should still require supported real terms and compatible groups; published but undated prices can be shown separately with limitations, not silently scored. The six reviewable rates currently span savings and time deposits, so two banks do not imply a valid shared financial comparison group.

## Readiness conclusion
The academic data sources are available and the existing Analytics demo read path works. Dashboard/comparison/rankings/recommendation/profile demo integration remains proposed Stage3 work. The system is **not yet a fully populated end-to-end academic demonstration**. Authentication/preferences/saved records remain functional, while genuine research/financial/map panels retain their availability gates.

A real Nearby Banks map remains blocked by absent coordinates. No all-module readiness or fabricated satisfaction/financial release is claimed. Consolidate review and integration into the four-stage plan, rather than adding verification subphases.
