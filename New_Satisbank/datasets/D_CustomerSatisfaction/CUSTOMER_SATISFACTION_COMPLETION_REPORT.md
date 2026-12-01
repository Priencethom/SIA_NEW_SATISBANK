# SatisBank 2.0 – Customer Satisfaction Dataset Completion Report

Generated 2026-11-28 · Local academic demonstration (System Integration and Architecture) · Not for commercial deployment

**Headline:** the workbook is complete and internally consistent, but it contains **no verified human-collected data**. All satisfaction scores, rankings and sentiment summaries are **synthetic demonstration output**. 50 of 50 integrity checks pass, and 4 audit findings flag problems in the legacy data.

## 1. Deliverables

| File | Purpose |
|---|---|
| `D_Customer_Satisfaction_Completed.xlsx` | 38 worksheets (12 original + 24 new + Bank Master + Service Taxonomy), 18,963 live formulas, 0 errors |
| `D_Customer_satisfaction_ORIGINAL_BACKUP.xlsx` | Unmodified copy of the upload |
| 21 CSV files (UTF-8) | Listed in section 5; summary CSVs are exported from the recalculated workbook so they reconcile exactly |
| This report | |

The live database was not touched. The original workbook was not overwritten.

## 2. Original workbook investigation and issues found

| # | Severity | Finding | Action |
|---|---|---|---|
| 1 | High | 150 "REAL_HUMAN_RESPONSE" records cannot be authenticated (no protocol, consent log or instrument version) | Reclassified **UNVERIFIED_LEGACY**; IDs RSP-001..150 and values preserved |
| 2 | High | 130 "human" reviews contain only **14 distinct texts** (each repeated 8–14 times) | Moved to Unverified Reviews with per-row flags |
| 3 | High | Source URLs are bank/regulator homepages (43 point to bsp.gov.ph); no source review IDs; generic permission text | Flagged; not treated as evidence |
| 4 | Medium | Review sentiment equals a pure function of star rating in 130/130 rows | Flagged; new synthetic labels are text-based |
| 5 | Medium | Platform/bank anomalies (4 branch listings for digital-only banks; 6 branch-content and 6 app-content mismatches) | Flagged |
| 6 | Medium | Original **Loyalty metric included Overall satisfaction** (differs in 90 of 137 existing rows) | Recalculated as Recommend + Retention; original kept for audit |
| 7 | Medium | 13 prospective records carry experience ratings (65 cells) | Flagged; excluded from metrics |
| 8 | Low | Numbers stored as text ("3.0") | Converted to numeric |
| 9 | Medium | Old synthetic baseline: 130/20 split, 10 municipalities, 6 distinct review texts | Superseded (see decision below) |
| 10 | Medium | Ethics sheet claimed controls "Applied in Real Dataset" without evidence | Statuses revised |

## 3. Improvements made

- **Synthetic respondents: 500** (`SYN-0001..0500`), exactly **350 existing (70%) / 150 prospective (30%)**, generated from persona profiles (students, working students, government employees, teachers, private-sector employees, business owners, farmers, self-employed, freelancers, OFW family members, retirees, homemakers).
  - Profiles are internally consistent: age ↔ occupation ↔ employment; digital use depends on age, tier, occupation and bank class; digital banks have 100% digital users; services respect class-level availability.
  - Ratings use a halo + response-style model, so they are neither uniform nor mechanically patterned. Existing-client ratings span 1–5, and the mean overall satisfaction is about 3.57.
- **Existing clients** have 13 baseline ratings plus 8 documented extended indicators (not in composites). Digital items are blank for non-digital users.
- **Prospective clients** have preferences, 14 importance ratings, 4 expectation ratings and intention to open. All experience fields are blank.
- **Composites** are formulas (spec §10), with the "sufficient answers" rule documented. 13 existing respondents have simulated item non-response (8 single blank items, 3 blank Overall, 2 blank loyalty pairs).
- **392 synthetic reviews** (8 per bank, all unique) in English/Filipino/Taglish. They are labelled `SIMULATED – …`, with no source URLs or IDs, so none can pass as collected.
- **Provenance and separation:** every record carries a data origin (`VERIFIED_RESEARCH` / `UNVERIFIED_LEGACY` / `SYNTHETIC_DEMO`). Verified sheets are empty by design but formula-ready (templates, dropdowns, 300 prefilled metric rows).
- **Added sheets:** Bank Master and Service Taxonomy (beyond the 36 specified) so bank IDs and service availability are explicit.

**Decision for you to confirm:** I replaced the old 150-row `SIM-` baseline and 130 `TEST-` reviews with the new 500/392 sets rather than embedding them, because their structure (130/20 split, 10 LGUs, 6 texts) cannot meet the spec. They remain in the backup file. If you want them kept inside the 500, say so.

## 4. Record counts

| Worksheet | Records | Worksheet | Records |
|---|---:|---|---:|
| Synthetic Responses | 500 | Bank Satisfaction Summary | 98 (49 verified-empty + 49 synthetic) |
| Synthetic Metrics | 500 | Bank Sentiment Summary | 98 |
| Synthetic Reviews | 392 | Service Satisfaction Summary | 56 |
| Unverified Responses | 150 | Bank Rankings | 34 ranked (demo) |
| Unverified Reviews | 130 | Geographic Distribution | 48 LGUs |
| Real Responses / Metrics / Reviews | 0 (verified, empty) | Sentiment prediction log | 698 |
| BSP Secondary Data | 10 | Bank Master / Service Taxonomy | 49 / 15 |
| Questionnaire | 57 | Data Dictionary / Validation | 113 / 54 |

## 5. Distribution, respondent origin, coverage

| Origin | Existing | Prospective | Total |
|---|---:|---:|---:|
| Verified | 0 | 0 | **0** |
| Unverified legacy | 137 | 13 | **150** (91% / 9% – observed, not forced) |
| Synthetic | 350 (70%) | 150 (30%) | **500** |

- **Banks:** all 49 covered (43 original + 6 digital): 114 universal, 58 commercial, 70 thrift, 121 rural, 18 cooperative and 119 digital respondents. Per-bank n ranges from 4 to 36, so 34 banks reach the demo ranking threshold (eligible n ≥ 5) and **15 show "Insufficient Data"**.
- **Geography:** all 48 LGUs covered, each with ≥ 4 respondents. The urbanicity tiers (urban/semi-urban/rural) are a **simulation assumption**, not a PSA classification.
- **CSV files (21):** `verified_/unverified_/synthetic_customer_survey_responses`, `existing_client_responses`, `prospective_client_responses`, `customer_banking_preferences`, `customer_satisfaction_metrics`, `customer_service_quality`, `customer_trust_security`, `customer_digital_banking`, `customer_loyalty`, `customer_reviews_verified/unverified/synthetic`, `bank_satisfaction_summary`, `bank_sentiment_summary`, `bank_rankings`, `service_satisfaction_summary`, `bsp_secondary_data`, `customer_data_provenance`, `customer_data_validation`. The verified response and review CSVs contain headers only.

## 6. Validation results

All results are live formulas in **Data Validation**.

- **50 PASS / 0 FAIL / 4 FINDING.**
- Unique IDs, valid bank IDs/names/classes, 48/48 LGUs, ratings all within 1–5 (no zeros, no decimals), and 0 prospective experience ratings.
- Non-digital users hold 0 digital ratings; 0 prospective or non-digital composites.
- **Composite scores:** sums of all five composites match an independent Python recomputation (eligible responses: 345 of 350 existing).
- Bank summaries reconcile with respondent-level data (350 / 150 / 345), and sentiment counts reconcile with the 392 reviews.
- No synthetic row is marked verified; 0 invented URLs. A regex scan of about 970 texts found no e-mail, URL or long digit sequences.
- **Findings (legacy data):** 14 distinct texts in 130 reviews; 65 prospective rating cells; 90 loyalty mismatches; 130 homepage-only URLs.

**Missing values:** all non-applicable fields are blank (0 stray values). The only missing applicable values are the optional comments (~12%) and the 13 simulated item non-responses.

**Duplicates:** all 837 synthetic texts are unique. However, text is **template-based**, so 358 near-duplicate pairs (token Jaccard ≥ 0.8) exist from shared clauses with different slot values. Replace with human-authored text before any serious language evaluation.

## 7. Sentiment analysis (honest status)

- **Not performed:** FiReCS training (the dataset is not in the uploaded workbook) and evaluation on independently labelled real reviews (none exist).
- **What exists:** a rule-based English/Filipino/Taglish lexicon with negation handling, run on 698 synthetic items. This is a **pipeline smoke test** against designed labels, not an accuracy claim.
- **Smoke-test figures:** accuracy 0.755, macro-F1 0.722 (Positive F1 0.88, Neutral 0.55, Negative 0.73). The workbook also has the confusion matrix, distributions by bank, service and class, and theme tables.
- **Verified sentiment summary:** Insufficient Data.

## 8. Source verification (BSP data)

- **Corroborated:** the 2023 and 2024 digital-payment shares (volume 52.8% → 57.4%; value 55.3% → 59.0%) match the BSP statement as reported by BusinessWorld, Manila Bulletin and Philstar. The 2013 value (1%) matches Statista citing BSP.
- **Not opened or re-verified:** the original BSP PDF was not opened, and 2018–2022 are retained but not re-verified.
- **Title mismatch:** media call the report "2024 Report on the Status of Digital Payments in the Philippines", while the URL reads "…E-payments_Measurement.pdf". Confirm the exact title.
- **Coverage gaps:** financial inclusion, account ownership, complaints, accessibility and consumer-protection indicators are **not yet collected**. Status is Partial.
- National indicators are not converted into bank ratings.

## 9. Database compatibility assessment

- Bank IDs `SB-001..049` and names/classes are unchanged from the original and enforced by validation.
- Existing column names are retained, and the age label `55+` is kept (spec says "55 and above").
- New fields use the unified response schema (73 columns), and ratings are integers with NULL (never 0) for inapplicable.
- Modules can filter by Bank ID, service, client status and city. Every analytical file carries `Data origin`.
- **Not verified:** the live schema itself, which was not provided. Please check the CSV headers against your tables.

## 10. D019–D028 status

| ID | Requirement | Status |
|---|---|---|
| D019 | Questionnaire | **Partial** (v2 extension added; not piloted or approved) |
| D020 | Survey responses | **Pending Collection** (0 verified; 150 unverified; 500 synthetic) |
| D021 | Service quality | **Complete — Synthetic Demonstration Only** |
| D022 | Trust and security | **Complete — Synthetic Demonstration Only** |
| D023 | Digital banking | **Complete — Synthetic Demonstration Only** |
| D024 | Customer loyalty | **Complete — Synthetic Demonstration Only** |
| D025 | BSP reports | **Partial** |
| D026 | Customer reviews | **Pending Collection** |
| D027 | Sentiment analysis | **Partial** |
| D028 | Ethics and privacy | **Partial** |

## 11. Remaining limitations

1. No authenticated human data, so every figure and ranking is demonstration only.
2. Synthetic patterns, including small class "archetype" effects (e.g., rural banks slightly higher responsiveness, digital banks slightly higher app ratings), are documented assumptions and **not evidence** about any named bank. Demo rankings rest on n ≈ 5–11 per bank and are mostly noise.
3. Bank classifications are provisional. Pangasinan branch presence and per-bank service availability are unverified (e.g., "Rural Bank of Angeles" and "Camiling Rural Bank" appear to reference places outside Pangasinan – to be confirmed against the BSP directory).
4. The sentiment model is untrained and unvalidated on real data.
5. Synthetic text is templated, with near-duplicate phrasing.
6. No platform reviews were collected, and platform terms were not reviewed.

## 12. Data still to be collected from actual respondents and sources

1. Consented survey responses from Pangasinan adults (target 70% existing / 30% prospective), with a consent log stored outside the workbook. Use the Real Responses Template.
2. Genuine, permission-checked public reviews (Google Play, App Store, Google Maps – prioritise Pangasinan branches) with permalinks and source IDs.
3. An independently labelled sentiment sample, plus FiReCS for training.
4. Official BSP/PDIC/PSA/Findex indicators checked against the originals.
5. A verified bank master: BSP classification, Pangasinan branch list, service availability per bank.
6. Adviser decisions on retention, the verified-ranking threshold (proposed 30) and ethics approval.
