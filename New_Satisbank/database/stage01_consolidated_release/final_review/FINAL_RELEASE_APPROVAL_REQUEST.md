# Stage 1 — Final Controlled Release Approval Request

**Prepared and tested; no live release has been executed. Final deployment and the material corrections below require your explicit approval.**

Reviewer: **Priencethom**. Actual completed review date supplied by the owner: **2026-11-29**.

Original reviewed package: `1de18b2707ae03fc7217ea6bca2bb3fd70cfa902f6eefaa6a69e6529fa7baf6e`.

Final proposed release manifest: **`7f17a9b8d0018b473e1aac1f59343019a0fbe708df2539a1738501c509df4381`**.

## Exact proposed release
**197 executable decisions**, comprising **153 operational records** and **44 typed corrections**:
- G1: 34 operating banks, including the reviewed UNKNOWN → CONFIRMED_ACTIVE canonical statuses.
- G2: 34 profiles whose classification labels agree with the canonical master after the approved corrections.
- G3: 49 supported products (54 reviewed candidates minus five holds).
- G4: 31 services (33 reviewed candidates minus two unsupported dependencies).
- G5: five Tonik base annual time-deposit rates; Maya rate remains held.
- G6/G7: 32 High + eight Medium category mappings; broad category links only, preserving original raw subtype/eligibility.
- G8: four canonical Commercial Bank → Universal Bank corrections: SB-002, SB-004, SB-016, SB-027.
- G9: HOLD; no Maya effective-date update.

| Dataset | Current live | Proposed after approval |
|---|---:|---:|
| sb_operational_banks | 0 | 34 |
| sb_operational_profiles | 0 | 34 |
| sb_operational_products | 0 | 49 |
| sb_operational_services | 0 | 31 |
| sb_operational_rates | 0 | 5 |
| sb_operational_fees | 0 | 0 |
| sb_source_evidence | 1956 | 2109 |
| sb_source_files | 280 | 335 |

Validity: bank/profile/product/service evidence **through 2026-12-29**, and Tonik rates **through 2026-12-06**, subject to any earlier official expiry or withdrawal. No later official end date is invented. Review dates remain the actual owner-supplied date. Release after those horizons requires renewed approval; the writer refuses expired records.

## Material changes presented for final approval
The workbook **Material Corrections** sheet and manifest contain the exact before/after values for **49 changed decisions**:
1. Nine Metrobank product records now use bounded product-body eligibility/application statements. Shared navigation, general help questions, scripts and serialized page metadata are excluded. PRD-0347 is restricted to the published youth/guardian branch-opening scope; no document list is invented. PRD-0354 is restricted to existing-account settlement and branch placement; indicative rates and contradictory early-withdrawal terms are not approved.
2. All 34 profile classifications use the canonical enum representation. Original BSP labels remain in `regulatory_classification_label`. **BDO Network Bank SB-006 remains Thrift Bank**; no fifth canonical classification change or legal-name rewrite is proposed. The existing official BSP institution 187896 evidence supports this; a fresh BSP API request returned HTTP 403 and is recorded as such.
3. One Metrobank savings-service dependency list/source is narrowed to the five surviving approved savings products: PRD-0345, PRD-0347, PRD-0348, PRD-0350, PRD-0351.
4. Five Tonik records retain unchanged numeric base rates (6 months 4%; 9/12/18/24 months 3.5% annually) and the official 2026-08-24 effective date. A fresh archived official schedule supports continued applicability. The inherited **PHP 100,000 cap is removed from the proposed operational terms because this schedule does not establish it**. The published additional 1% annual bonus is explicitly conditional on PHP 10,000 monthly savings ADB throughout the tenor and payout; it is not added to the numeric base rate. Original staging/raw values remain unchanged. These financial-scope corrections require this final manifest approval.

No new fee record, loan price, branch location or satisfaction rating is approved. The PSBank PRD-0604 **SVC_TIME_DEPOSIT** proposal remains held and nonexecutable; its existing SVC_SAVINGS link is not silently corrected.

## Held records
All **158 previously unsupported scopes** remain pending. These **nine formerly supported decisions** are additionally excluded:
- **A10-PRODUCT-PRD-0004**: Bounded official product body provides application steps but no sufficiently explicit product-specific eligibility; shared Personal Loan/navigation text excluded.
- **A10-PRODUCT-PRD-0281**: Owner HOLD: product-specific eligibility not established; travel-insurance age text was not eligibility.
- **A10-PRODUCT-PRD-0346**: Bounded official product body provides application steps but no sufficiently explicit product-specific eligibility; shared Personal Loan/navigation text excluded.
- **A10-PRODUCT-PRD-0352**: Bounded official product body provides application steps but no sufficiently explicit product-specific eligibility; shared Personal Loan/navigation text excluded.
- **A10-PRODUCT-PRD-0604**: Owner HOLD: existing SVC_SAVINGS category contradicts explicit Time Deposit product; proposed SVC_TIME_DEPOSIT correction needs final approval.
- **A10-SERVICE-A10-SERVICE-SB-004-SVC_CREDIT_CARD**: No remaining approved product dependency; service held.
- **A10-SERVICE-A10-SERVICE-SB-029-SVC_SAVINGS**: No remaining approved product dependency; service held.
- **A10-RATE-REC6-7A16C98A3AEA7FB7**: Owner HOLD: Maya Savings interest-rate release.
- **S1-DATE-MAYA-SAVINGS**: Owner HOLD: separate Maya effective-date correction.

The resulting review workbook has **197 conditionally approved scopes and 167 pending/held scopes**. Actual owner decisions are distinct from final deployment authorization. Original proposal columns remain historical; review the **Final Scope** and **Material Corrections** sheets for the actual executable proposal. Exact identities, sources and changes also appear in `FINAL_RECORD_INVENTORY.csv` and the manifest.

## Validation and preservation
**53 final native checks passed; 0 failed.** Both review workbooks opened read-only in installed Excel, without checksum changes. The earlier 43-check preparation result remains preserved as history and is superseded for execution by this corrected scope.

A fresh CurrentUser-DPAPI checkpoint was created at **2026-11-29T14:23:28.817444+00:00**, restored into a disposable database and matched all **46** schema/data/view fingerprints. All **97** foreign keys passed. Tested maintenance controls acquire both import/release locks before the baseline check and block concurrent account writes using an independent table-read barrier. The prepared live entry also pauses/resumes local Flask processes during authorized maintenance.

The corrected SQL dispatcher completed an isolated release, retrieved the expected data through the existing application service, refused duplicate reimport without an ownership ledger, performed an exact no-op replay with the matching ledger, rejected later edited/dependent-row rollback, and restored every original fingerprint after safe rollback. No unverified fee or incomparable savings/time-deposit value entered the financial matching check.

**All 6,293 pinned prior files**, plus both previously observed external additions, still match their checksums. Live data remains unchanged: 8 users, 2 preferences, 2 saved banks, 1 saved comparison, 49 banks, 17 categories. No application, original dataset, prior phase file or database schema was changed. No Academic Demo Mode or Stage 2 work was activated.

## Requested decision
Approve or withhold **deployment of manifest `7f17a9b8d0018b473e1aac1f59343019a0fbe708df2539a1738501c509df4381`**, including the 49 material corrections described above. This would authorize only its 197 connected decisions and 153 operational records, with the stated holds and validity dates. No final deployment authorization has been prefilled or inferred.

After your explicit approval, the writer must revalidate the pinned inputs and selected restore-tested checkpoint **under both locks and write protection**. Any baseline difference stops deployment; a replacement checkpoint must be restored/tested and its reference presented if the approved packet changes. No permanent database changes are authorized by preparation acceptance alone.
