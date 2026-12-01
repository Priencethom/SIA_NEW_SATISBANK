# SatisBank 2.0 — Phase 5 onboarding integration

## 1. Executive Summary

Phase 5 integrates 49 bank identities and 17 service categories with the existing eight-question, four-step survey. Isolated testing passed all 10 automated test methods, including the authentication regression flow. Desktop and mobile browser checks passed 20 assertions. Seven live integrity checks and a JavaScript syntax check passed. Live counts remain five users and one preference record.

## 2. Scope of Phase 5

Registration onboarding, catalog access, validation, preference storage and backward-compatible retrieval were completed. The approved existing database and schema were used. Application changes are listed in validation/modified_files.csv.

## 3. Existing Onboarding Architecture

auth.py installs authentication routes using app.py's connection factory. A request guard sends incomplete accounts to /survey. Existing completion flags allow completed accounts to continue. The original survey built bank and service choices from bank_data.py and saved one JSON preference document. Profile and recommendations consume preference data through the auth context processor. Dashboard currently depends on account access checks.

## 4. Database Integration Architecture

onboarding.py provides canonical_banks, canonical_services, compatibility_mappings, Catalog.resolve_bank, Catalog.resolve_service, load_catalog and get_user_preferences. These query MariaDB through the existing connection factory. Catalog queries execute per request without CSV parsing. Empty or failed catalog retrieval produces a recoverable error. Identity catalogs come from the imported identity and taxonomy tables.

## 5. Final Questionnaire Structure

Step 1 contains Q1 client type and conditional Q2 bank selections. Step 2 contains Q3 services and Q4 ten bank priorities. Step 3 contains Q5–Q7 importance controls from 1 to 5. Step 4 contains Q8 individual access channels plus exclusive No specific preference and the readable answer review. The questionnaire-to-storage mapping is in INTEGRATION_GUIDE.md.

## 6. Bank Catalog Integration

Q2 uses all 49 canonical SB identifiers, sorted by official name, with bank search and multiple selection. Other requires manual text. Prospective clients hide and disable the bank section and clear active bank selections and manual bank text before saving. Existing unresolved bank choices remain visible as saved history. A clarification accompanies the catalog.

## 7. Service Taxonomy Integration

Q3 uses the actual 17 SVC identifiers. Other and Not sure yet are additional survey choices. Other Banking Services (SVC_OTHER) remains distinct from manual Other. Not sure yet is exclusive. Reviewed aliases and exact compatibility mappings interpret earlier saved choices conservatively. Source category membership provides a preference vocabulary.

## 8. User Preference Storage

The existing user_id primary key maintains one logical preference document per user. Version 2 adds an onboarding object with canonical selections, manual text, integer weights and preserved legacy strings. Original top-level fields remain for existing consumers. An intentional edit of a version 1 document archives it as legacy_original. Completion uses users.onboarding_completed and the existing preference updated_at timestamp. Preference save and account completion commit together.

## 9. Legacy Compatibility

All 127 compatibility rows remain intact. They include 91 resolved mappings, five unresolved bank mappings, 30 unsupported service mappings and the unsupported Q2 Other mapping. The five unresolved identifiers and all unsupported labels are preserved by the compatibility reader. Legacy Digital-only banking and Combination of physical and digital banking remain available as saved history. No existing live document was migrated.

## 10. Frontend Implementation

survey.html retains the existing branding, split layout, card, progress, steps, choices and importance controls. auth.js adds conditional controls, bank filtering, exclusive selections, step validation and readable review. Text uses escaped template output or textContent. Minimal survey.css additions handle conditional visibility and long text. The original shared password and submit helpers remain available. No-JavaScript users receive all steps and a server-generated review with Edit and Save.

## 11. Backend Validation

The server checks client type, catalog identifiers, priority IDs, access channels, duplicates, required answers, scalar multiplicity, manual text length, exclusive choices and all three importance weights. Valid selections remain on a 422 response. Prospective clients discard stale active bank selections. Historical unsupported values come from the saved document rather than submitted identifiers.

## 12. Authentication and Security

Existing CSRF checks and session authentication protect submissions. User ownership is derived from session.user_id. A user-row lock serializes saves and the primary key prevents duplicate preference rows. SQL values are parameterized. Tests verify CSRF rejection, guest restrictions, tampered account ID isolation, escaped manual text and transaction rollback. A failure before commit rolls back preferences and completion together.

## 13. Registration Workflow

Registration establishes the session and directs incomplete accounts to the survey. Successful validation saves preferences and redirects to Dashboard. The existing test_auth flow passed registration, login, logout, duplicate registration, recovery for designated demo accounts, survey completion and authenticated pages in isolation. Existing users retain their completion status and saved choices.

## 14. Dashboard Integration Preparation

get_user_preferences(conn, session['user_id']) returns canonical answers, readable display fields, legacy values, integer importance_weights, completed and updated_at. INTEGRATION_GUIDE.md documents use and ownership requirements. The profile context uses this reader. The existing recommendation string-matching code retains its current behavior and static catalog dependency.

## 15. Automated Testing Results

38 validation units passed with zero failures. This total counts 10 test methods, 20 browser assertions, seven read-only integrity checks and one JavaScript syntax check. The validation test method additionally exercises 18 invalid submission cases. Browser checks cover 1366×768 and 390×844 viewports, search, required answers, conditional Other, prospective clearing, exclusivity, readable review, Previous navigation and real form submission to Dashboard. Test accounts and preferences exist only in a restored temporary database, which is removed on exit. Results are stored in validation/test_results.json, browser_results.json and live_read_only.json.

## 16. Existing User and Preference Integrity

Every live table and view retains its baseline row and schema fingerprints. Five accounts and one saved preference row remain unchanged. All original and cleaned data files, Phase 4 imported rows, previous backups and earlier baselines retain their checksums. Operational release rows remain unchanged and synthetic data retains its existing demo separation. Database checks ran in a read-only transaction after isolated tests.

## 17. Files Created or Modified

Existing changes are auth.py, templates/auth/survey.html, static/css/auth/survey.css, static/js/auth.js and test_auth.py. New onboarding.py contains catalog, validation and preference services. Phase 5 scripts, results, this report, INTEGRATION_GUIDE.md and ROLLBACK.md are recorded in validation/files.csv. Protected backup bytes are at .local-backups/phase5/pre_integration.dpapi.

## 18. Remaining Limitations

Browser automation used installed Edge at two viewport sizes and blocked external HTTPS assets. The tests cover no-JavaScript server review and submission through the Flask client. Full assistive-technology testing and other browser engines remain outside the performed checks. Historical unsupported choices remain saved history until reviewed. Existing recommendation matching still uses the static bank catalog. Windows DPAPI decryption requires the creating security context. An elevated process under a different context could not decrypt the backup, while restoration in the original execution context passed.

## 19. Rollback Procedure

ROLLBACK.md describes exact pre-edit file restoration from the encrypted archive and preference compatibility review before reopening the older form. Previous backups were preserved. Restoration tests rebuild only a uniquely named disposable database. Any later database recovery must preserve accounts and preferences created after the snapshot.

## 20. Readiness for Phase 6

Database-driven survey choices, transactional preference storage, legacy interpretation and the reusable retrieval service are ready for review. Phase 5 is complete. Phase 6 requires the user's separate approval.
