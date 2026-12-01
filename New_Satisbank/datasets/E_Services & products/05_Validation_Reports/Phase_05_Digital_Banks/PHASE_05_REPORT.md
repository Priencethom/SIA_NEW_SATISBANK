# Phase 05 — Digital Banks Dataset Completion

Review date: **29 November 2026, Asia/Taipei**.

Phase 5 research and artifact validation are complete. Unresolved official-source conflicts, undisclosed fields and conditional offers remain identified for review. This research package has not been imported into the live database.

## Deliverables

- [PHASE_05_DIGITAL_BANKS.xlsx](PHASE_05_DIGITAL_BANKS.xlsx)
- This report, source archives, normalized JSON/CSV records, identity verification, ID mappings and actual validation results.
- 6 banks; 32 products; 92 product facts; 107 rate records; 54 fee records; 40 service records.
- 68 regular-rate research candidates; 101 source capture/attempt records; 18 conflict issues; 114 missing or unresolved product-field/date items.

The scope is the six existing canonical digital-bank identities, SB-044 through SB-049. Canonical IDs and original datasets were preserved.

## Coverage

| Bank ID | Canonical bank | Products | Rates | Fees | Evidence topics /15 |
|---|---|---:|---:|---:|---:|
| SB-044 | GoTyme Bank Corporation | 4 | 2 | 6 | 10/15 |
| SB-045 | Maya Bank, Inc. | 9 | 26 | 9 | 14/15 |
| SB-046 | Overseas Filipino Bank, Inc. | 3 | 10 | 11 | 9/15 |
| SB-047 | Tonik Digital Bank, Inc. | 6 | 18 | 11 | 15/15 |
| SB-048 | Union Digital Bank | 6 | 31 | 7 | 12/15 |
| SB-049 | UNObank, Inc. | 4 | 20 | 10 | 14/15 |


The requirement matrix has 90 cells: six banks × 15 research topics. “Evidence captured” can include a conditional, historical or conflicting disclosure; it is **not a completeness or verification percentage**. Product_Field_Gaps identifies missing or unresolved product-specific fields. Missing numeric values are blank, never assumed to be zero.

All six banks have sourced product, rate and fee records. An OFBank-owned time deposit or active digital loan was not established in the reviewed sources. This does not prove the bank offers neither service.

## Regulatory identity and operating status

The [BSP RTGS participant directory](https://www.bsp.gov.ph/PaymentAndSettlement/PhilPaSSParticipants.pdf), cover dated **31 October 2026**, lists all six requested identities under **Digital Banks** on PDF page 7. That page was extracted and visually inspected; its rendered image is retained. A duplicated older footer does not replace the cover date.

The [BSP Payments Bulletin](https://www.bsp.gov.ph/PaymentAndSettlement/PPDD_Payments_Bulletin.pdf), cover data as of August 2026, also lists the names on PDF page 17. It says six authorized banks while enumerating seven. The October participant directory likewise includes an additional MariBank entry with a rural-bank legal-name parenthetical. This discrepancy is documented; no additional institution or classification change was introduced into the canonical master.

The [PDIC directory](https://www.pdic.gov.ph/files/BSDStats/Bank%20Directory_DB%20_website.pdf), dated **15 April 2026**, supplies supplementary identity evidence. BSP listings and current bank publications support the recorded status, but do not constitute a newly issued license certificate or prove uninterrupted availability of every channel.

Maya Bank, Inc. is independently identified as the bank. Maya Philippines, Inc. appears separately as an EMI-NBFI in BSP evidence. Wallets and distribution platforms, including GCash, are not treated as independently licensed digital banks.

## Findings by bank

### SB-044 — GoTyme Bank Corporation

[GoalSave help](https://www.gotyme.com.ph/help/goalsave/how-to-start-saving-with-goalsave) supports 3% p.a., no minimum deposit or maintaining balance, and no savings limit to earn interest. The transaction Deposit Account is separately non-interest-bearing. The old Go Save record remains a legacy reference because explicit rename continuity was not established. FAQ daily crediting conflicts with monthly wording in account terms.

[Transfer help](https://www.gotyme.com.ph/help/send-transfer/fees-free-transfers) states 20 free InstaPay transfers per calendar month, then PHP9; PESONet is free. Older weekly and POFO schemes were not adopted as current.

[Multi-Currency Time Deposit](https://www.gotyme.com.ph/save-and-invest/) starts at USD1; public help says USD is currently the only currency. Current tenor-specific rates require the app. A worked 2.5% example is not treated as an offered rate. MoreTyme is recorded as selected-user early access, with personalized limits and fees.

### SB-045 — Maya Bank, Inc.

The [high-interest page](https://www.mayabank.ph/highinterestsavings/) supports a 3% base rate with a disclosed 1 April 2026 start. Advertised higher totals depend on activity or targeted offers, with a PHP100,000 bonus-balance limit. Undated offers are flagged. Stale 3.5% calculator copy and the different date in the original dataset are retained as discrepancies.

[Time Deposit Plus](https://www.mayabank.ph/time-deposit-plus/) publishes conflicting boosted maxima and tenor figures. Its 3.5% base is separate; contradictory boosted rates are excluded from regular-rate candidates. PHP5,000 is a boost-goal threshold, not a minimum opening deposit.

The bank’s [Personal Goals campaign link](https://www.mayabank.ph/TieredPersonalGoals) resolves to official mechanics for **1 October–31 December 2026**. Eligible newly opened goals earn marginal rates of 4%, 4.5%, 5%, 6.5% and 8% on successive PHP20,000 portions, up to PHP100,000 per goal. This is not permanent 8% interest on the full balance. Older generic/Annex terms remain flagged.

Savings and TD pages disagree on InstaPay PHP15 versus PHP10; the linked support page returns a loading/CSS-error shell. A [loan-linked bonus](https://www.maya.ph/deals/mplboostedinterest) also has inconsistent notification dates and duration.

Business Deposit, Flexi Loan, consumer credit and merchant installment offers have separate customer and eligibility scopes. Monthly add-on rates, monthly EIR and service fees are not represented as annual savings rates.

### SB-046 — Overseas Filipino Bank, Inc.

[Visa savings](https://www.ofbank.com.ph/products-services/deposits/ofbank-visa-debit-card) and regular minor-beneficiary accounts publish 0.05% p.a., PHP500 to earn interest, no initial/maintaining balance and InstaPay PHP15. The BSP’s August zero-fee summary also lists OFBank; exact waiver scope and current fees require reconciliation. Adult Visa beneficiaries are distinguished from minor regular-account beneficiaries.

YaniSaver is a flexible premium savings account with published ADB brackets up to 4%, not a time deposit. Its first PHP50,000 interest bracket is not assumed to be the opening minimum. The precise tier calculation method, opening minimum and other unresolved terms remain in the gap register.

The own multi-purpose-loan page says the offering will launch soon and refers customers to parent LANDBANK products meanwhile. No active OFBank-originated loan was invented. PESONet availability is supported; its precise sending fee was not established.

### SB-047 — Tonik Digital Bank, Inc.

The [rate schedule](https://tonikbank.com/deposit-interest-rates/) publishes account 0.1%, Solo Stash 3.25%, and Group Stash 3.25% base/3.75% conditional rates.

New TD bookings from **24 August 2026** earn 4% base at six months and 3.5% at 9/12/18/24 months. An additional one percentage point requires PHP10,000 ADB in the **main account every month throughout the tenor**, paid at maturity. This is not unconditional 5%. The February 6% FAQ is classified as superseded.

[Fees](https://tonikbank.com/fees-and-charges) show outgoing InstaPay and PESONet at PHP8; incoming charges depend on the sender. Current account FAQs support PHP5,000 minimum, PHP100,000 maximum per TD and five placements. Early-withdrawal wording requires contract confirmation.

Credit Builder and Shop Installment retain their original product IDs. Loan ages and requirements are separate from savings onboarding and limited-KYC restrictions.

### SB-048 — Union Digital Bank

Public Next.js payloads contain the [rates and fees](https://uniondigitalbank.io/en/product-rates-fees), even when static HTML appears empty. Individual savings rates are 3%/3.25%, effective **25 February 2026**. Individual TD records preserve all 16 published tenor/balance cells, effective **5 September 2025**. Corporate savings and TD tables have distinct August 2026 dates and customer scopes.

The bank transfer table lists InstaPay PHP10 and PESONet free. BSP waiver evidence and differing loan-processing schedules remain flagged. Loan-repayment channel charges are not substituted for deposit-transfer fees.

The official advisory describes a proposed UnionBank integration **subject to BSP and other approvals**, with no immediate service impact. It is not treated as a completed merger or closure. UD Cash Loans’ 7.5% monthly rate is separate from UD Loans’ published 29–72% annual range. SSS Loan Lite is identified as an SSS program offered through the platform.

### SB-049 — UNObank, Inc.

[UNOready](https://www.uno.bank/savings-account/) publishes 3%, 3.5% and 1% for balances below PHP5,000, PHP5,000–below PHP5 million, and PHP5 million upward. The selected rate applies to the **whole end-of-day savings balance** and is credited daily. No opening or maintaining minimum is required. PHP500 is a separate virtual-card activation deposit effective 5 July 2026; that date is not assigned to savings rates.

[TD records](https://www.uno.bank/time-deposit/) preserve UNOboost’s 5%/5.25%/5.5% tenor bands and UNOearn’s 5.25%/5.5% at 12/24 months. The PHP5,000 minimum is supported; product-page PHP1 million versus FAQ PHP500,000 maximum remains unresolved.

The [FAQ](https://www.uno.bank/FAQs/) lists InstaPay PHP5, while the [March 2025 fee schedule](https://www.uno.bank/wp-content/uploads/2025/02/ScheduleOfFeesAndCharges_March2025.pdf) lists PHP8. Both are flagged; PESONet free agrees. Cash-in through in-app/OTC channels and Get Cash are separately marked temporarily unavailable.

The [October bonus](https://www.uno.bank/1-percent-bonus/) expired on 31 October 2026 and is excluded from regular-rate candidates. [UNOnow](https://www.uno.bank/loans/) retains monthly add-on versus annual APR/EIR distinctions, lending eligibility and explicit fees. Inconsistent illustrative repayment arithmetic is not used as a calculator.

## Records, IDs and evidence

Products, facts, rates, fees and services have unique IDs and canonical bank/product references. Exact original products reuse existing IDs. New IDs are allocated above PRD-0690. Prior registry reservations are preserved in a separate extended copy; original aggregate products and unproven renames are retained as references.

Each claim has a source ID, official URL and evidence locator. The Sources sheet records request/redirect URLs, disclosed dates where established, access date/timezone, capture status, archived file, byte count and SHA256. Public help lookups retain their read-only request payloads.

Full direct-download archives are distinguished from partial official-browser excerpts. HTTP200 alone does not verify content; inaccessible pages and loading shells are recorded. Raw published tables can contain historical or contradictory material and are not automatically validated current records.

| Folder under datasets/ | Contents |
|---|---|
| 01_Official_Sources/Phase_05_Digital_Banks/ | Original public source archives and capture manifests |
| 02_Raw_Extracted_Data/Phase_05_Digital_Banks/ | Numbered text, PDF pages, tables, JSON payload extraction, browser evidence and BSP image |
| 03_Cleaned_Data/Phase_05_Digital_Banks/ | Normalized CSV/JSON tables, extended ID registry and complete model |
| 04_Verified_Data/Phase_05_Digital_Banks/ | Bank-identity verification and regular-rate research candidates |
| 05_Validation_Reports/Phase_05_Digital_Banks/ | Workbook, report, scripts, tests and integrity results |

## Validation and preservation

**29/29 builder checks passed.** Actual results are in [JSON](VALIDATION_RESULTS.json), [CSV](VALIDATION_RESULTS.csv) and the workbook. They cover identity matches, IDs and references, source hashes, promo expiry, rate semantics, planned/suspended services, XLSX archive validity, row counts and absence of executable formulas. Independent source-table and workbook checks are documented below.

All five protected input hashes match the pre-existing baseline: original services workbook, canonical master reference, Phase 4 registry, Phase 4 workbook and Phase 4 report. [Before-and-after results](INPUT_INTEGRITY_RESULTS.json) are retained.

This work created research artifacts in the five Phase 5 folders. It did not edit application files, replace existing datasets, or issue database/schema/import commands. The live database was not queried; no fresh live-database snapshot is claimed.

## Remaining limitations

Conflicting fees/rates, undisclosed effective dates, individualized offers and missing product-specific fields require bank confirmation before import. Digital/national publication does not confirm a physical Pangasinan branch, universal customer eligibility or uninterrupted channel access.

Regular_Rate_Candidates is a research view, not a guarantee of currently bookable offers. Read each row’s basis, customer, balance, tenor and conditions. Promotions, bonus increments, examples and expired offers remain separate.

No following phase or live import was started.


## Independent evidence checks

23/23 additional checks passed against archived official table cells and the final workbook. See [actual JSON results](INDEPENDENT_VALIDATION_RESULTS.json), [CSV](INDEPENDENT_VALIDATION_RESULTS.csv) and workbook Independent_Validation. These include independent extraction of UnionDigital rate matrices, Tonik transfer fees and TD base rates, Maya’s fourth marginal tier, UNO card-versus-account requirements, and every model cell’s XLSX round-trip. Both the original 29 builder checks and these independent results are retained.

To reproduce from retained evidence without new network requests: run python -B datasets/05_Validation_Reports/Phase_05_Digital_Banks/build_phase05.py, then python -B datasets/05_Validation_Reports/Phase_05_Digital_Banks/validate_phase05.py from the project root. The model is a research artifact and no application integration/import is performed.

A rebuild from the retained evidence reproduced the complete model and product-ID registry byte for byte. See [reproducibility results](REPRODUCIBILITY_RESULTS.json). The [file inventory](FILE_INVENTORY.csv) lists Phase 5 research files and SHA256 checksums; the inventory excludes itself to avoid self-referential hashes.
