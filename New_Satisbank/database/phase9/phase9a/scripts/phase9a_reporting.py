"""Write the Phase 9A report and review/rollback guides."""
from pathlib import Path
from build_review import OUT,DAY,UNTIL

def table(headers,rows):
    clean=lambda v:str(v).replace("|"," / ").replace("\n"," ")
    return "\n".join(["| "+" | ".join(headers)+" |","| "+" | ".join("---" for _ in headers)+" |"]+
        ["| "+" | ".join(clean(v) for v in row)+" |" for row in rows])

def report(s,banks,legacy,conflicts,after,checks):
    passed=sum(x["passed"] for x in checks);failed=len(checks)-passed
    drift=after.get("unexplained_concurrent_changes",{})
    current_users=after["users"];current_preferences=after["preferences"]
    no_op=", ".join(b["canonical_bank_id"]+" "+b["existing_bank_name"] for b in banks if b["current_operating_status"]!="Verified operating")
    classification=table(["BSP classification","Banks"],s["classifications"].items())
    metrics=table(["Completion measure","Result"],[
        ("Canonical identities reviewed / current BSP classifications supported",f"{s['bank_identities_reviewed']} / {s['classifications_verified']}"),
        ("Supported operating status / insufficient activity evidence",f"{s['supported_operating_status']} / {s['current_operation_insufficient']}"),
        ("Canonical banks confirmed closed / absorbed", "0 / 0"),
        ("Canonical banks with documented historical rename", "1 (Bayanihan; historical 2020 event)"),
        ("External similarly named closed bank / legacy merger successor proposal","1 / 1"),
        ("Official websites attributed / bank website content reviewed",f"{s['official_websites_attributed']} / {s['official_website_content_reviewed']}"),
        ("Substantive official profiles reviewed",s["official_descriptions_reviewed"]),
        ("Pangasinan business-address or branch-listing evidence",s["pangasinan_address_or_branch_supported"]),
        ("Bank-owned Pangasinan branch lists / province-only claims","3 / 2"),
        ("Independently confirmed active local branches / new coordinates","0 / 0"),
        ("Legacy identifiers reviewed / supported research successor / ambiguous","5 / 1 / 4"),
        ("Live legacy mappings added / original live unresolved entries","0 / 5"),
        ("Reviewed supporting official sources / registered source URLs",f"{s['official_documents_reviewed']} / {s['registered_source_urls']}"),
        ("Non-supporting source entries",s["non_supporting_access_attempts"]),
        ("Conflict records / affected canonical banks",f"{s['conflict_records']} / {s['conflicted_canonical_banks']}"),
        ("Missing-information items",s["missing_information_items"]),
        ("Review candidates / held operation / held identity or website review","30 / 15 / 4"),
        ("Validation checks passed / failed",f"{passed} / {failed}"),
        ("Original users / original preferences preserved exactly","5 / 1"),
        ("Current users / current preferences / localities",f"{current_users} / {current_preferences} / 48"),
        ("Human approvals / live operational releases / real recommendations","0 / 0 / 0")])
    sections=[
    ("Executive Summary",f"""Phase 9A research is complete for all **49 canonical bank identities**. Current BSP identity and classification records support all 49; recent scoped activity supports **34 automated operating findings**, while **15 remain insufficiently evidenced**. No bank is declared operating solely because it appears in a directory.

Phase 9A performed no live database or application writes. The original five accounts, original preference and every preexisting project file remain unchanged. Concurrent additions appeared during the review: current users are 6, preferences 2, saved-bank records 1, and three logo files are new. Four exact-baseline checks therefore fail; these additions were preserved and remain unexplained pending user confirmation. Every research finding is **HUMAN_APPROVAL_PENDING**. This report authorizes no operational promotion and does not begin Phase 9B.

Research access date: **27 November 2026, Asia/Taipei**. Proposed research recheck deadline: **27 December 2026**.

{metrics}"""),
    ("Verification Scope","""Research covers canonical legal identity, regulator classification, recent national banking activity, attributable official websites, supported profile facts and coarse Pangasinan presence. Products, rates, fees, service quality, customer satisfaction, current branch activity and coordinates are outside this subphase.

All records are separate files under database/phase9/phase9a/. No staging or operational database records were inserted. No source dataset or recommendation formula was changed.

References reviewed include the dataset audit and cleaning reports; Phase 3 schema/data dictionary; Phase 4 import; Phases 5-8 integration/testing reports; Phase 8 Phase 9 plan; original, processed and cleaned bank/scope data; the bank crosswalk; 44 live alias rows and 44 crosswalk rows; and existing field-scoped evidence/release rules. Exact reference paths and checksums are in [reference_inputs.json](evidence/reference_inputs.json)."""),
    ("Research Methodology","""1. Verify the existing database and file baseline, create a DPAPI protected Phase 9A backup, and preserve previous backups.
2. Retrieve all 49 existing canonical IDs read-only. Match each explicitly to its BSP institution Id; never create a fuzzy automatic identity mapping.
3. Read actual primary sources. The BSP directory HTML exposed an unrendered template, so its own public SharePoint Institutions and Financial Institution lists were retrieved using public GET requests. Only relevant public business fields were retained; no staff/contact records were requested.
4. Join the bank-specific InstitutionTypeID2 to the regulator's category dictionary. The retained bank rows were last maintained on 23 November 2026. This is maintenance metadata, not a bank license issue date or source publication date.
5. For operating activity, require an independently reviewed, explicit bank-activity publication within 90 days, matched to current regulatory identity. October payment-participant lists establish recent participation; PSA account-opening integration and a dated bank premises advisory supply two additional findings. These are documented research inferences, not human-approved live VERIFIED records.
6. Preserve original source as-of dates, actual access date, unknown publication dates, field ownership, conflicts and missing states. Undated pages and old reporting tables do not independently prove current operation.
7. Propose a 30-day research recheck interval only. It does not extend the underlying source date, represent a bank-certified validity period or change existing release rules.

The field-by-field audit trail is [field_claims.csv](evidence/field_claims.csv). Publication, maintenance, event, financial period and access dates have distinct meanings. Historical identity/merger evidence is not reused as current-operating proof."""),
    ("Official Source Assessment",f"""There are **{s['official_documents_reviewed']} reviewed supporting official source documents/endpoints** among **{s['registered_source_urls']} registered source entries**. The other **{s['non_supporting_access_attempts']} entries** document blocked, oversized, JS-only, 404-only, unreadable or ownership-unconfirmed content. These are not counted as verified supporting sources. The registry covers sources used in the review and documented retrieval limitations; repeat requests are not additional sources.

[BSP Institutions endpoint and category dictionary](https://www.bsp.gov.ph/SitePages/FinancialStability/DirBanksFIList.aspx) provide the current regulatory record. Their exact public API URLs, selected JSON response and classification lookup are preserved in the source registry/evidence folder. [InstaPay](https://www.bsp.gov.ph/PaymentAndSettlement/Instapay%20Participants.pdf?grab_external=true) and [PESONet](https://www.bsp.gov.ph/PaymentAndSettlement/PESONet%20Participants.pdf) records were actually read and are dated 31 October 2026. Combined Universal/Commercial and Rural/Cooperative asset groups were not used to infer the narrower category.

BSP's financial tables dated 30 June 2026 and posted 30 September 2026 corroborate reporting/classification only. Older Factbook entries remain historical. PDIC insured-bank PDFs blocked by HTTP 403 were not verified from search snippets. A downloaded 2016 Factbook is retained but its garbled text was not used as merger proof; the readable official Producers history supplies that evidence.

Bank-owned profiles support their own claims; an employer profile on DOLE PhilJobNet is explicitly supporting employer-provided information. ICCB's self-published domain remains ownership-unconfirmed and is excluded from the official website count.

See [official_source_registry.csv](official_source_registry.csv), [source observations](evidence/SOURCE_OBSERVATIONS.md) and [evidence file inventory](file_inventory.csv)."""),
    ("Bank Identity Verification","""All 49 canonical IDs and existing names are preserved. verified_official_legal_name contains the exact current BSP institution title. Some regulator titles include business aliases; this is not represented as an independently checked SEC certificate.

Existing display labels are retained as common/trade-name candidates with an explicit qualification: separate trade-name registration was not verified. The current BSP title for SB-021 is Malayan Savings Bank, Inc.; the existing dataset and one June authority list use the older name. A reviewed change instrument/effective date is still missing.

The main review matrix is [bank_identity_verification.csv](bank_identity_verification.csv). The original inventory and exact regulator Id mapping are retained in evidence/. No legal-title finding has been applied to the live identity table.

"""+table(["Canonical ID","Existing display name","Supported BSP class","Research operating outcome"],
        [(b["canonical_bank_id"],b["existing_bank_name"],b["bank_classification"],b["current_operating_status"]) for b in banks])),
    ("Bank Classification Results",f"""{classification}

All classifications are supported by actual bank-specific regulator codes. **Four existing classifications disagree**: SB-002 Asia United Bank, SB-004 Bank of Commerce, SB-016 EastWest and SB-027 Philtrust are currently Universal Banks in BSP records, while existing values say Commercial Bank. Proposed corrections are retained for review only.

BDO Network Bank is Thrift, distinct from BDO Unibank's Universal classification. A legacy rural-name annotation or parent-site navigation cannot override the subsidiary's own regulator record.

Detailed comparison: [bank_classification_verification.csv](bank_classification_verification.csv)."""),
    ("Operating Status Results",f"""**34 banks have supported recent activity; 15 remain insufficiently evidenced.** Thirty-two have matching 31 October 2026 payment-participant evidence. OFBank has the [PSA account-opening release of 11 September 2026](https://psa.gov.ph/content/psa-integrates-landbank-bank-national-id-streamlines-digital-bank-account-opening); Pangasinan Bank has its [5 October 2026 premises advisory](https://www.pangasinanbank.com/1997-2/). All are matched to the bank's own current BSP identity.

The following need additional recent explicit activity evidence: {no_op}.

No canonical bank was confirmed closed or absorbed in this review. A **historical rename is confirmed for Bayanihan Bank**: PDIC describes the 2020 change from Rural Bank of Atimonan. This does not replace Bayanihan's present operating finding with a misleading 2026 rename event. Malayan's new current title does not establish an effective legal rename date.

[BSP CL-2023-033](https://www.bsp.gov.ph/Regulations/Issuances/2023/CL-2023-033.pdf) concerns **Bangko Pangasinan - A Rural Bank, Inc.**, an external similarly named institution. It must not be applied to canonical SB-024 Pangasinan Bank. Failure to find a closure notice is never treated as proof of operation.

Details: [bank_operating_status.csv](bank_operating_status.csv)."""),
    ("Official Bank Profile Results",f"""**{s['official_websites_attributed']} websites have supported attribution**, including **{s['official_website_content_reviewed']} with reviewed bank-owned content**; the remaining seven are regulator/government-attributed URLs whose current content was not sufficiently reviewed. Attribution and reachability are separate fields. No failed bank homepage is claimed as readable merely because a search snippet exists.

**{s['official_descriptions_reviewed']} substantive institutional descriptions** are supported. Profiles are short paraphrases and do not adopt marketing rankings, rates, branch totals or claims of financial safety. Unknown descriptions remain blank with a follow-up task.

All 49 have a regulator-listed business address. Only the explicitly reviewed BHF head-office label is populated as independently supported head-office information; other regulator addresses are preserved separately without assuming a head-office or customer-facing branch role. The BSP directory's legacy One Network Bank URL and Maybank group-domain URL are retained verbatim alongside separately reviewed current/local bank URLs.

Details: [bank_profile_verification.csv](bank_profile_verification.csv)."""),
    ("Pangasinan Scope Results",f"""**{s['pangasinan_address_or_branch_supported']} banks have a supported Pangasinan business-address or bank branch-listing association.** This includes **three bank-owned branch lists**: BHF, Pangasinan Bank and Producers. The other ten have only a BSP institution address in Pangasinan. None is labeled an independently confirmed active local branch.

Two additional banks have province-only statements: FICOBank's own profile and RBA's employer-published DOLE profile. These are kept separate from supported individual branch addresses. Other national bank registrations do not establish local presence.

Six digital bank licenses are supported. The historical BSP digital framework describes a branchless banking model while permitting head offices and cash agents; GoTyme's site also describes kiosks. Digital licensing is not interpreted as zero physical touchpoints. Available digital channels are recorded only where scoped evidence was reviewed, and Pangasinan resident/customer onboarding eligibility remains unconfirmed.

All 48 locality records remain unchanged. No coordinates or branch records were created. Detailed facility type, active service, address and coordinate verification belong to Phase 9C. See [pangasinan_scope_verification.csv](pangasinan_scope_verification.csv)."""),
    ("Unresolved Identity Review","""All five original identifiers were investigated. **No live mapping or preference value changed.** There is one supported historical successor proposal, two conditional candidates and two generic Pangasinan labels that cannot be uniquely resolved.

"""+table(["Original legacy identifier","Research outcome","Review candidate","Relationship"],
        [(r["legacy_bank_id"],r["research_outcome"],r["proposed_successor_canonical_bank_id"] or "Unknown",r["relationship"]) for r in legacy])+"""

The official Producers history supports Rural Bank of San Fabian, Pangasinan being absorbed into Producers, with SEC merger approval on 23 November 2016. SB-028 is a proposed **successor**, not a claim that the historical bank and current legal entity are identical. Human approval is still required.

BPI's merger notice proves BPI Family Savings Bank's absorption effective 1 January 2022, but cannot conclusively identify the generic original label. UnionBank's issuer disclosure proves PR Savings' merger into City Savings effective 28 February 2019; it does not uniquely identify the generic PR Bank acronym.

The database still has **five unresolved mappings**. “Successfully mapped” means **zero approved/live mappings**; one supported research successor relation must not be reported as an applied mapping. Details: [unresolved_bank_identity_review.csv](unresolved_bank_identity_review.csv)."""),
    ("Evidence Conflicts",f"""**{s['conflict_records']} conflict/risk records** affect **{s['conflicted_canonical_banks']} canonical banks** and two separately recorded legacy labels. These include actual mismatches, same-period source naming conflicts, domain scope differences and identity-collision risks; they do not all assert that an official source is incorrect.

"""+table(["Conflict","Bank or legacy label","Type","Research handling"],
        [(c["conflict_id"],c["canonical_bank_id"],c["conflict_type"],c["research_resolution"]) for c in conflicts])+"""

Every resolution remains human-approval pending. Uncertainty is preserved rather than silently overwriting source values. The BHF/BINHI contact reuse is not treated as evidence that the institutions are the same. See [evidence_conflicts.csv](evidence_conflicts.csv)."""),
    ("Missing Information",f"""[missing_information.csv](missing_information.csv) contains **{s['missing_information_items']} field-specific follow-up items**. These are not {s['missing_information_items']} distinct banks: each bank can have multiple gaps.

Priority gaps include recent operating evidence for 15 institutions; 18 unconfirmed website attributions; 24 substantive profiles; head-office-role confirmation beyond the explicitly reviewed BHF entry; Malayan's legal name-change instrument/date; uncertain digital models/channels; and local branch operation. Unknown, unavailable, not disclosed and unverified meanings are not converted to zero or false.

Unknown publication dates remain blank in the source registry. Maintenance dates are explicitly separate. The manual reviewer checklist is in [MANUAL_VERIFICATION_CHECKLIST.md](MANUAL_VERIFICATION_CHECKLIST.md)."""),
    ("Data Quality Validation",f"""**{passed} validation checks passed; {failed} failed.** Checks cover 49-ID coverage, explicit regulator mappings, exact names, classification code ownership, field-level source attribution, date scope, recent activity evidence, unresolved legacy preservation, output completeness and before/after live integrity.

Results: [validation_results.json](validation_results.json). Read-only evidence: [integrity_after.json](evidence/integrity_after.json) and [sanitized before/after fingerprints](evidence/integrity_before_after.json). The file inventory lists output sizes and SHA-256 checksums and excludes its own checksum.

No application regression suite was rerun because no application code changed. Phase 9A checks parse artifact scripts and validate records/integrity; they do not execute promotion SQL, migrations or a restore. The protected backup was decrypted and parsed in memory only to check readability."""),
    ("Proposed Operational Release Candidates","""[proposed_operational_release.csv](proposed_operational_release.csv) is a **49-row review disposition file**: **30 review candidates**, **15 held for insufficient operation**, and **four held for identity/domain issue review** (BDO Network Bank, Malayan, Maybank Philippines and Pangasinan Bank).

The conservative four-bank hold is a review-priority choice, not a finding that those banks are inactive. Other resolved research classification discrepancies remain visible for human approval. A candidate means there is a supported bank-operation claim worth reviewing; it does not imply a complete profile or recommendation eligibility.

Every row has live_operational_release_authorized=NO, live_schema_eligible_now=NO and live_records_written=0. Human reviewer identity and approval dates are blank. Existing schema rules still require approved scoped evidence, bank ownership, verified/expiry dates and matching confirmed-active identity. No CSV may be imported directly as VERIFIED evidence. Separately authorized isolated release/expiry testing and live release approval remain necessary.

Services, products, rates, fees, customer research and branch coordinates are not verified by Phase 9A, so the recommendation system remains without real eligible bank matches."""),
    ("Existing Database Integrity",f"""The final read-only comparison covers all **36 base tables and six release views**. Structural schema fingerprints match after excluding the users table's changing AUTO_INCREMENT counter. Canonical identities, aliases/crosswalks, all 48 localities, imported data and all seven operational tables/six release views remain unchanged.

The database is **not an exact aggregate match** to the start baseline:

- Users: **5 originally, {current_users} now**. All five original account records remain byte-equivalent in every field.
- Preferences: **1 originally, {current_preferences} now**. The original preference remains byte-equivalent.
- Saved-bank records: **0 originally, 1 now**.
- Canonical identities: **49**, unchanged.
- Localities: **48**, unchanged.
- Unresolved live legacy entries: **5**, unchanged.
- Operational/release records, real recommendations and confirmed map locations: **0**.

The additions appeared during this review and were not written by Phase 9A research scripts. Their origin remains unconfirmed; user clarification was requested. **Four exact-baseline checks remain failed**, rather than being relabeled as passes. Supplemental comparisons against the protected backup confirm the original account/preference records were not modified or deleted. Only aggregate comparison booleans and counts were exported.

Every preexisting project file retains its checksum, including application code, original/cleaned data, prior phase documents, archives and previous backups. New files outside phase9 are the authorized protected backup plus three bank-logo assets: static/images/BankLogo/1_ASENSO.png, 2_AsiaUnitedBank.png and 7_BDOUnibank.png. The logo assets were not created by Phase 9A and were preserved.

See [baseline_differences.json](evidence/baseline_differences.json), [original-record preservation checks](evidence/original_account_preference_preservation.json), [integrity_after.json](evidence/integrity_after.json) and [ROLLBACK.md](ROLLBACK.md). No rollback or account removal was attempted. The backup remains DPAPI protected at .local-backups/phase9a/pre_verification.dpapi."""),
    ("Remaining Limitations","""Four exact-baseline checks fail because of unexplained concurrent additions. This prevents a blanket claim that the entire live database stayed identical, although original accounts/preferences, schema structure, identities and all preexisting files were preserved. Do not remove those additions to manufacture a passing baseline.

Automated research does not confer human approval or regulatory certification. BSP listing supports current identity/classification, while current activity is a separate inference with an explicit date. Payment participation cannot guarantee availability of every service, customer eligibility or uninterrupted operation.

Some official sites failed, exposed only JavaScript, exceeded reader limits or returned 404. These failures are documented and never turned into claims. Only selected public evidence captures and short source observations are retained; most web pages are linked for later reviewer retrieval. Public source pages can change after access.

All sources remain pending human review. Some current naming differences cannot be dated precisely. Historical rename, merger, closure and branch data retain their original scope. Unknown websites/profiles/head-office roles and 15 operating outcomes require further verification. Local branch activity and coordinates remain future Phase 9C work.

The 30-day recheck interval and 90-day activity screen are research choices documented here, not approved release-policy or application changes. A later review must revisit freshness rather than inherit the access date as proof of continuing operation."""),
    ("Readiness for Phase 9B","""**Phase 9A research deliverables are complete, with four documented integrity exceptions requiring review. Phase 9B has not started.**

First review the unexplained concurrent additions and four failed exact-baseline checks. Also review proposed corrections, 30 operation candidates, four held identity/domain issues, five legacy outcomes and 15 missing-operation records. Approve or reject evidence with an actual reviewer and appropriate validity period. Any future operational release requires separate authorization and the existing field-scoped eligibility rules.

No unverified records were promoted and no live operational release was performed by Phase 9A. Original application files/datasets and the original five users/one preference are unchanged; additional records and three new logo files appeared outside the Phase 9A scripts and are documented without overwriting them. Work stops at Phase 9A pending the user's approval.""")]
    text="# BANK IDENTITY VERIFICATION REPORT — SatisBank 2.0 Phase 9A\n\n"
    text+="\n\n".join(f"## {i}. {title}\n\n{content}" for i,(title,content) in enumerate(sections,1))+"\n"
    (OUT/"BANK_IDENTITY_VERIFICATION_REPORT.md").write_text(text,encoding="utf-8")
    rollback="""# Phase 9A rollback instructions

Phase 9A scripts make no application, dataset, identity, preference, operational or schema changes. Concurrent additions are documented in evidence/baseline_differences.json and are not reverted. No database rollback is required or authorized.

Protected backup: New_Satisbank/.local-backups/phase9a/pre_verification.dpapi.
Baseline: database/phase9/phase9a/integrity_baseline.json.
Final comparison: evidence/integrity_after.json and evidence/integrity_before_after.json.

1. Preserve the Phase 9A directory and earlier phase outputs for review.
2. Compare all live table/view and schema fingerprints with integrity_baseline.json. Four exact-baseline checks fail because one user, one preference, one saved bank and three logo files appeared concurrently. The original five accounts/one preference remain byte-equivalent. Do not delete additions or reset the baseline to hide differences. Released operational records remain zero.
3. Compare original/cleaned and all preexisting file checksums. The Phase 9A authorized addition outside phase9 is the protected backup. Three separately created logo files are also present and must be preserved pending clarification.
4. To withdraw the research, archive or remove only database/phase9/phase9a/ after confirming its resolved absolute path. Do not remove other phases, datasets or any .local-backups content. No removal command is executed by this phase.
5. If an unrelated later action changes the live system, stop writes and investigate before restoring. Obtain explicit approval for the concrete restore plan. First preserve a new protected backup of the then-current system; a restore could otherwise erase later accounts or preferences.
6. The backup is Windows DPAPI protected and requires the original Windows user/profile protection context. Verify its SHA-256 against baseline.backup_sha256. snapshot.unpack() can check decryption/parsing in memory; it writes no plaintext dump and restores nothing.
7. Never reset/recreate satisbank_new, reimport Phase 4 data, copy hashes/passwords into review documents, or apply proposed CSVs as a rollback step.

All previous backups are preserved. No restore, schema change or rollback database write was performed.
"""
    (OUT/"ROLLBACK.md").write_text(rollback,encoding="utf-8")
    checklist="""# Manual verification checklist

This is a human-review queue; it is not permission to release or start Phase 9B.

For each bank, inspect bank_identity_verification.csv and evidence/field_claims.csv:
- Confirm exact BSP institution Id/title and classification dictionary match.
- Review each source's ownership, scope, as-of date, publication date when known and access status.
- For the 15 insufficient-operation outcomes, obtain recent explicit bank activity or an authoritative operating-status statement. Do not use directory/locator presence alone.
- Confirm missing domains using authoritative cross-links or signed institutional publications. Separate official attribution from reachable page content.
- Review profile and head-office role without promoting an institution address to an active customer-facing branch.
- Resolve Malayan's older/newer names through a formal SEC/BSP name-change instrument.
- Review all 11 conflict/risk rows, including the four classification mismatches and similarly named Pangasinan institutions.
- Treat Rural Bank of San Fabian to Producers as a successor proposal, not identity equality or an automatic preference replacement.
- Keep the four ambiguous legacy identifiers unresolved until original-label provenance is adequate.
- Verify Pangasinan local eligibility separately from nationwide banking identity and digital license. Defer branch activity/coordinates to Phase 9C.
- Record actual reviewer identity, decision and date; choose justified validity dates. No approvals are prefilled.
- Keep every proposed release withheld until separately authorized and tested under existing scope, ownership and expiry rules.

Resolve the unexplained concurrent additions and four exact-baseline failures before asserting full aggregate integrity. Do not delete new accounts, preferences, saved banks or logos to force a match.

The complete field-level action queue is missing_information.csv. All five live unresolved values and the saved user preference must remain unchanged in Phase 9A.
"""
    (OUT/"MANUAL_VERIFICATION_CHECKLIST.md").write_text(checklist,encoding="utf-8")
