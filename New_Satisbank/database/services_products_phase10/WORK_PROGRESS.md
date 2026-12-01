# Phase 10 working checkpoint
User request: C:/Users/Priencethom/.codex/attachments/908bf01d-0d30-4357-935b-a6008085d476/Pasted text.txt.
Phase 10 is read-only on live database/application and must preserve all Phase 9 files/history. Required deliverables are the 11 MD/XLSX/CSV files named in request.
Completed:
- Exact live Phase 9 fingerprint and requested table counts verified; baseline at validation/integrity_baseline.json (4972 file pins).
- Public staging exports under raw/; no user/preferences/password records exported.
- Phase 9 verified post-deployment checkpoint referenced by Phase 10 baseline, without modifying Phase 9.
- Official-source capture: evidence/SOURCE_FETCH_RESULTS.json, 314 URLs, 266 parseable, 19 HTTP403, 6 HTTP404, 13 network/parse failures, 9 insufficient text, 1 scanned PDF. All archives inside evidence/http.
- pypdf 7.2.0 installed only under tools/vendor; application environment/requirements unchanged.
- Current BSP Institutions API and Financial Institution code API both succeeded. Join InstitutionTypeID2 (NOT the combined group or TypeID3) to code 2 Universal Banks. All four disputed bank IDs map to code 2. Fresh records Modified 2026-11-23; access 2026-11-29.
- Primary history sources: BSP CL-2022-077 BankCom (operations UB 2022-11-02); BSP StatRep_2Sem2012 for EastWest (2012-08-01); Factbook2021 confirms AUB/EastWest/Philtrust UB. AUB annual2012 describes approval2012 and IPO2013, not an exact operating date. Philtrust 2026 filing says universal2007-06-05. Do not invent missing dates or make live corrections.
- scripts/mapping_decisions.py produces cleaned/category_mapping_review.json: all61 reviewed, 40 proposed existing-category mappings, 21 left unresolved. Decisions are qualitative High/Medium pending approval, not financial verification.
- CBS new direct product pages recovered for PRD0502/0512/0513; links in evidence/DISCOVERED_OFFICIAL_LINKS.json. PRD0512 employer accreditation documents must not be copied as individual employee borrower documents.
- Additional own-bank BDO Network Kabayan page and parent UnionBank 2024 annual report archived. Parent report explicitly calls UD Loans personal (PRD0710), used for CATEGORY ONLY, never subsidiary financial terms. UD Cash Loans PRD0709 remains ambiguous.
- Original 72 checks copied to scripts/existing72_phase10.py with only OUT rebound to Phase10. Phase9 source unchanged. Initial attempt70+missing backup-reference KeyError archived validation/existing72_attempt01; baseline now references preserved Phase9 postbackup. Rerun final validation/existing72/AUTOMATED_TEST_RESULTS.json =72 PASS/0FAIL.
Important data gaps:
- Native rates: 455 =335 UNRESOLVED+27 EXISTING_VALID+93 EXACT_MATCH. Fees558=64 unresolved+32existing+353exact+109notapplicable (bank/rail fees). Phase8 proposed clean legacy mappings299/362 and77/96 were not applied in Phase9 to preserve old rows; review as proposals, no live updates.
- Stage products605 comprise536 nonnull unique product IDs +69 legacy loan-category placeholders (NULL product IDs). 517 publication versions correspond to517 supported IDs; 19 canonical legacy-only IDs lack new proofs.
- Phase8 catalog545 has9 additional unapproved reference IDs absent live: PRD0049,0093,0113,0128,0259,0260,0261,0262,0416. Do not fabricate or insert missing products.
- 78 stored rate effective dates and25 fee dates exist, but must reverify meaning against explicit source wording; as-of/publication/access dates are NOT effective dates.
- All1956 source evidence records are unverified10/corroborated1946, none operational VERIFIED; all operational/public views currently0. Reviewer/verification/validity fields must stay null in actual candidates.
Pending:
1. Build comprehensive per-record audits for all605products/517versions/455rates/558fees/1615services/251bank/1956sources with legacy/new ownership from sb_sp_import_objects.
2. Build classification4 review, per-record financial/source validity checks against fresh archived context (HTTP200 alone is not verification).
3. Build operational candidates with exact user statuses (Ready for Review, Requires Additional Evidence, Conflicting Information, Historical, Expired, Not Publicly Disclosed, Not Applicable, Rejected). Ready for Review is never approved/VERIFIED. All currently insertable operational counts must reflect missing real reviewer/validity/bank-operation proof; likely0. Do not invent temporal horizons.
4. Recalculate D012-D018: preserve frozen Phase8 fixed field profiles; show native/live mapping denominators separately; Phase10 proposal overlay distinct from unchanged live data. Metrics Phase8 at datasets/05_Validation_Reports/Phase_08_Final_Integration/METRICS.json. Existing final workbook must not change.
5. Generate all required professionally formatted Excel/CSV/MD reports, proposed Phase11 plan (no automatic release), candidate validator/test suite.
6. Run isolated candidate PK/FK/ownership/category/numeric/date/provenance/conflict/duplicate/gate/transaction/rollback tests; native97FKs; validate all outputs/readback/Excel native if possible; verify live fingerprints and every4972 file pin including allPhase9 artifacts at end.
No Phase11, no live DML/DDL, no application source changes.

## Final checkpoint ? Phase 10 complete

The earlier entries are historical investigation checkpoints. Final authoritative outputs are PHASE_10_FINAL_DATASET_AUDIT.md and PHASE_10_VALIDATION_REPORT.md. All 11 requested deliverables are present. Final results: 72 existing integration tests passed; 179 Phase 10 checks passed; six workbooks opened read-only in installed Excel; 97 FK relationships have zero orphans; all 4,972 pinned files and live fingerprints are unchanged. There are 40 category proposals, 21 unresolved mappings, four proposed classification corrections, 54 product plus five rate fact-review packages and zero operationally insertable candidates. Phase 11 has not started. FILE_INVENTORY.csv and ARTIFACT_CHECKSUMS.json provide the final artifact pins.
