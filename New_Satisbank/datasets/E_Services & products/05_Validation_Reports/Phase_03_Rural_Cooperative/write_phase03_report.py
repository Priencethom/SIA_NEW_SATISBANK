"""Generate Phase 3 report from saved validated research artifacts."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[2];C=R/'datasets/03_Cleaned_Data/Phase_03_Rural_Cooperative'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
s=load(P/'RUN_SUMMARY.json');banks=load(C/'bank_investigation_21.json');products=load(C/'product_catalog.json')
metrics=load(C/'field_completeness.json');issues=load(C/'unresolved_issues.json');checks=load(P/'VALIDATION_RESULTS.json')
text=f"""# PHASE 03 — Rural and Cooperative Banks
Project: SatisBank 2.0  
Completed: 29 November 2026, Asia/Taipei  
Status: Research completion with explicit missing-data and source-reconciliation exceptions. No database import or final dataset release.

## Outcome

Investigated all **20 canonical rural/cooperative banks (18 rural, 2 cooperative)** and the explicitly requested Producers Bank as a supplemental **Thrift Bank**. All 21 institutions initially had zero Product Catalog records, so they received the highest collection priority. Their classifications and master identities remain unchanged.

The staged catalog contains **{s['products']} named product/service/family records**, supported by **{s['claims']} claim-level evidence records**, **{s['variant_rows']} table/variant rows** and **{s['regulatory_rows']} dated regulatory/identity records**. Named product evidence covers **15/20 core banks (75%)**, plus Producers; this is source-evidence coverage, not proof that all terms are complete or current.

There were {s['source_attempts']} direct-source retrieval attempts, {s['successful_downloads']} HTTP200 responses, and 11 error responses. Errors include malformed or obsolete navigation URLs, not eleven entirely inaccessible banks. Three original BSP PDFs from Phase 2 were reused with their original access dates and hashes. No repeat bulk crawl or reset of collected data was performed.

## Resumed checkpoint and nine-file review

The nine files from the interrupted checkpoint were reviewed: seven WEB_001 through WEB_007 archived research transcripts, archive_sources.py and phase03_model.py. Their baseline sizes/hashes and script syntax/function inspection are preserved in NINE_FILE_CHECKPOINT_REVIEW.json. The transcripts are source data, not instructions to execute.

The downloads and raw extraction were already complete at that checkpoint; cleaned products, evidence mapping, workbook and report were pending. Those remaining steps were completed. Valid archived bytes were reused unchanged.

Content review found and corrected:
- A mismatch between original text line numbers and stripped-content line numbers in Mangaldan extraction. Opening/maintaining amounts now follow their source labels; salary documents retain the real checklist, and empty Borrower/Comaker headings do not become requirements.
- FICOnnect is a newsletter archive, not digital banking. It was excluded from the catalog. Its previously reserved PRD-0201 remains reserved and is not reassigned.
- Bare table headings are not treated as substantive disclosed values. FCDU opening US$100 remains separate from the US$200 interest-earning threshold and rate/fee columns.

The existing PRD-0001–PRD-0047 records were not edited. Research IDs span PRD-0048–PRD-0267 with PRD-0201 reserved/excluded; the registry retains stable IDs across continuation. Product IDs are local staged identifiers, not evidence of a live database insertion.

## Official sources and evidence

The requested starting sources were accessed and preserved:
- [Rural Bank of Mangaldan products](https://www.rbmangaldaninc.com/Products), including all 17 detail pages.
- [Pangasinan Bank products and services](https://www.pangasinanbank.com/products-and-services/).
- [CSFirst Bank](https://csfirstbank.com/), including product pages and its dated transaction-fee advisory.
- [Rural Bank of Central Pangasinan](https://rbcentralpangasinan.com/), including its Services page.
- [GM Bank](https://www.gmbank.com.ph/), including deposit/customer variants and separately scoped loan tabs.
- [FICOBank](https://www.ficobank.com/), including deposits, loans and actual payment/remittance services.
- [Producers Bank](https://www.producersbank.com.ph/), including deposit/loan rates explicitly effective 24 February 2026.
- [RBAP Pangasinan directory](https://rbap.org/members/locate-rural-bank/luzon/region-1/pangasinan/) for discovery/identity only.

Additional bank-owned sites include [BHF Bank](https://www.bhfruralbank.com/), [Bayanihan Bank](https://bayanihanbank.com/), [Rural Bank of Angeles](https://rba.com.ph/), [Ilocos Consolidated Cooperative Bank](https://ichooseiccb.com/) and [Rural Bank of Rosario](https://ruralbankofrosariolu.com/). Public JSON driving Bayanihan product modals was parsed as data without executing JavaScript or submitting a form.

The preserved [PDIC directory](https://www.pdic.gov.ph/files/BSDStats/RB%20Bank%20Directory_website.pdf) is explicitly as of 2 January 2024. It supplies historical legal identity/contact evidence, not current products or operating-status certification. RBAP is an industry association, not the regulator. Its directory was not used as a product tariff.

The archived [BSP BDA list](https://www.bsp.gov.ph/Lists/Directories/Attachments/18/BDA.pdf) retains Q2 2026 precision; the [demand-deposit list](https://www.bsp.gov.ph/Lists/Directories/Attachments/6/demand.pdf) retains 30 June 2026; [transfer disclosures](https://www.bsp.gov.ph/PaymentAndSettlement/Fees.pdf) retain 31 October 2026. Reuse access date is 28 November 2026. New bank-page retrieval access date is 29 November 2026, Asia/Taipei.

Every claim records bank/product ID where applicable, URL, original archive path/SHA256, source date metadata when explicit, access date, table/row, content/original-text line, JSON pointer or PDF reference, and an exact excerpt or clearly labelled context occurrence. Source date is not inferred from a copyright year, HTTP Last-Modified or sidebar article.

## Investigation for every institution

Zero records means no qualifying named product evidence in this collection, not that the bank offers no products.

| Bank ID | Canonical institution | Type | Prior catalog | New records | Remaining status |
|---|---|---|---:|---:|---|
"""
for b in banks:
 count=b['New Source-Supported Catalog Records'];status='Source-supported; undisclosed terms / flags require inquiry' if count else 'Not Verified — Requires Direct Bank Inquiry'
 text+=f"| {b['Bank ID']} | {b['Canonical Bank']} | {b['Canonical Type']} | {b['Existing Catalog Records']} | {count} | {status} |\n"
text+="""
ASENSO Rural Bank of Bautista, Banco Sual, Rural Bank of Alaminos, Rural Bank of Bolinao and Summit Bank have historical identity/directory evidence but no qualifying named-product source in this collection. No generic savings/loan products were invented for them.

Camiling, Anda, Balungao and Bayambang have named BDA evidence from the preserved BSP list; their current bank-specific rates, eligibility, fees and requirements remain unconfirmed. These records are explicitly dated regulator-list candidates, not current website-confirmed offers.

A Wix page attributed to Balungao was rejected for financial collection because official ownership was not corroborated. A third-party listing linking Summit (Tublay) to the unrelated JG Summit group was also rejected. Similar names, location, bank classification, remittance destination listings and historical corporate associations were not used to infer a product.

## What the workbook contains

The 18 sheets include the 21-bank investigation register, catalog, claim evidence, loan details, deposit details, services, source tables/variants, a **441-row requirement matrix (21 institutions × 21 requested categories/fields)**, regulatory evidence, source register, field metrics, unresolved issues, responsive-table duplicate log, ID registry, nine-file checkpoint review, integrity and validation.

Product names follow official headings, body wording or clearly labelled official name-only navigation entries. Published families and options remain visible as families/variants; no blank placeholder product is created merely to fill a category. FICOBank Salary Loan and Purchase of Receivables are labelled navigation-only/current-offer unverified because detail links return 404.

The following requested information is represented wherever published: savings, BDA, time deposit, personal/salary/agricultural/business/housing/vehicle/microfinance loans, remittance/digital services, opening deposits, maintaining balances, original interest-rate wording, loan amounts/terms, eligibility, documents and transaction/processing fees. Numeric terms are not inferred from marketing statements such as competitive or higher rates.

### Field presence

| Field | Source wording present / applicable records | Presence |
|---|---:|---:|
"""
for m in metrics:text+=f"| {m['Field']} | {m['Source Wording Present']}/{m['Applicable Products']} | {m['Presence Rate']:.2%} |\n"
text+="""
Presence measures substantive source wording, including qualitative descriptions, not verified current numerical completeness. Each product has a separate field status. Not Publicly Disclosed means absent from the reviewed accessible sources, not a claim that no public disclosure exists anywhere. Not Verified marks unresolved evidence/currentness. Requires Direct Bank Inquiry identifies the action needed. Not Applicable prevents deposit placement periods or opening balances being represented as loan attributes.

Opening-deposit caps are not exact minimums. Maintaining balance is separate from ADB/minimum balance to earn interest. Personal/corporate accounts, principal/interest payment terms, currency, add-on/diminishing/EIR rates, nominal percentages, fees and funding limits remain in source context. Loan funding percentages were not converted into invented currency amounts; rate periods were not annualized unless explicitly published.

## Exceptions requiring reconciliation

"""
for issue in issues:
 if issue['Issue ID'].startswith('ACCESS-'):continue
 text+=f"- **{issue['Issue ID']} ({issue['Bank ID']}):** {issue['Issue']} {issue['Disposition']}\n"
text+="""
Key holds include Mangaldan/Producers BDA maintaining balances versus the BSP category definition, Producers InstaPay PHP25 versus Phase 2 BSP PHP10, differing RBA responsive microfinance/rate-table versions, GM housing copied template text, ICCB placeholder form links and inconsistent ID-photo requirements, FICOBank title/body discrepancies, and Rosario's linked legacy 2011 identification guidance. Original values remain visible; no source was silently chosen as the winner.

Tax-free or rate-guarantee wording is retained only as bank-published wording with its stated conditions; this collection does not validate statutory applicability. ICCB's unlabelled crop-percent graphics and Producers test-property/zero animated counters were not treated as financial facts. Not all image-only brochures or social-media posts were transcribed; no unsupported terms were filled from them.

## Saved locations

All paths are relative to New_Satisbank, each under Phase_03_Rural_Cooperative:
- datasets/01_Official_Sources/: original HTML/PDF/error responses and request manifest.
- datasets/02_Raw_Extracted_Data/: original text, cleaned content with line references, HTML tables, public embedded JSON, PDF extracts and seven discovery transcripts.
- datasets/03_Cleaned_Data/: product/claim/variant/regulatory data, bank register, 441-row matrix, issues and stable ID registry in JSON/CSV.
- datasets/04_Verified_Data/: conservatively labelled unflagged source-supported candidates, with restrictive READ_ME. This is not a final/current product release.
- datasets/05_Validation_Reports/: PHASE_03_RURAL_COOPERATIVE_BANKS.xlsx, PHASE_03_REPORT.md, checks, checkpoint review, integrity, scripts and file inventory.

The original datasets/E_Services & products.xlsx, its existing backup, master reference and all Phase 2 artifacts remain in place. No final dataset, application file, live database record or schema was changed.

## Validation and reproducibility

"""
text+=f"Core validation: **{s['passes']} PASS, {s['failures']} FAIL**. Checks cover all 20 core banks, initial catalog priority, stable/collision-free IDs, canonical foreign keys, claim/source integrity, original input hashes, explicit missing-data statuses, directory-only exclusions, Producers classification, crop-counter exclusion, BDA/fee holds, deposit/loan term separation, full matrix counts, Mangaldan labelled monetary fields/documents, newsletter exclusion, FCDU amount distinction, XLSX CRC/readability, row counts and literal-string formula protection.\n\n"
text+="""
Independent final readback results are in FINAL_VALIDATION.json. FILE_INVENTORY.json/CSV records relative paths, byte sizes and SHA256 for all Phase 3 artifacts, excluding inventory self-hashes. Actual claim excerpts and validation outputs are included, not just this summary.

No application module was initialized and no DB connection or SQL was executed. Database preservation here means this task performed no DB access/mutation; it is not an independently queried live-baseline comparison. The four pre-recorded input files retain exact hashes/bytes. The original E workbook still matches its protected Phase 1 backup.

Run offline, in order: curate_phase03.py; finalize_phase03.py; write_phase03_report.py; validate_phase03.py. Use the preserved archives, not changing same-URL live pages. The PRD registry is persistent; PRD-0201 remains reserved and cannot be recycled. archive_sources.py skips already archived initial URLs; source refresh is not part of reproduction. PDF parsing used the existing isolated temporary PDF tools, without modifying application requirements.

Phase 3 research and documentation stop here. Missing current terms, unresolved identity/site evidence and source contradictions remain explicit inquiry items. No import or subsequent phase was started.
"""
(P/'PHASE_03_REPORT.md').write_text(text,encoding='utf-8')
print('Report saved:',len(text),'characters')
