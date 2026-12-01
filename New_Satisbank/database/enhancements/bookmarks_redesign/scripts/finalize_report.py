"""Review documentation from actual current validation and unchanged live fingerprints."""
import csv,json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
def read(name):return json.loads((OUT/"validation"/name).read_text(encoding="utf-8"))
def doc(name,title,text):(OUT/name).write_text("# "+title+"\n\nCompleted 2026-11-28 (Asia/Taipei).\n\n"+text.strip()+"\n",encoding="utf-8")
groups=[("Functional persistence / ownership / failure / restoration","functional_results.json"),
("Responsive Edge and Chrome","after_browser.json"),("Browser actions and cross-screen synchronization","browser_interactions.json"),
("Concurrent duplicate saves","concurrency_results.json"),("Back-navigation saved-state refresh","revisit_results.json"),("Preserved authentication/profile/Phase 7 regressions","regression_cases.json"),
("Encoding/template regressions","encoding_results.json"),("Localhost, source syntax and live anonymous/static smoke checks","supplemental_results.json"),
("Live database/dataset/source preservation","integrity_after.json")]
table="| Validation | Passed | Failed | Actual results |\n|---|---:|---:|---|\n"
for label,name in groups:
    result=read(name);assert result["failed"]==0,(name,result)
    table+=f"| {label} | {result['passed']} | {result['failed']} | [JSON](validation/{name}) |\n"
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8") as f:files=list(csv.DictReader(f))
filetable="| Application path | Change | Purpose |\n|---|---|---|\n"+"\n".join(f"| [{r['path']}](../../../{r['path']}) | {r['status']} | {r['reason']} |" for r in files)
counts=read("integrity_after.json")["counts"]
requirements=[
("Bookmarks headline","Complete; shared header context uses Bookmarks and the exact requested description; no duplicate headline."),
("Saved Banks empty state","Complete; actual zero only, Browse Banks opens the existing profile selector."),
("Saved Comparisons empty state","Complete; independent of saved banks, Compare Banks opens the existing comparison selector."),
("Total Saved Banks","Complete; authenticated account's complete stored relationships; errors show N/A."),
("Total Saved Comparisons","Complete; authenticated account's stored configurations; errors show N/A."),
("Saved Banks tab","Complete; default tab, accessible selected state and keyboard navigation."),
("Saved Comparisons tab","Complete; direct ?tab=comparisons, selection retained after removal/refresh."),
("Saved favorite banks","Complete; complete own-account read, creation date descending, stable tie-break."),
("Saved bank comparisons","Complete; same existing table, two/three distinct banks, creation date descending."),
("Search Saved Banks","Complete; partial/case-insensitive own bank name, available classification and approved aliases; totals unaffected."),
("Bank logo and name","Complete; existing canonical IDs/names/logo mapping; neutral fallback if absent."),
("Bank classification","Complete with unavailable-data state; eligible released classification only; live missing fields N/A."),
("Overall satisfaction","Complete with unavailable-data state; same evidence-gated research reader, actual scale/count, otherwise N/A."),
("Selected comparison banks","Complete; actual two/three original ordered members, no placeholder third bank."),
("Selected service category","Complete; actual canonical taxonomy or NULL for All Services; restored without substitution."),
("Date Saved","Complete; actual creation timestamps, UTC+08:00 presentation, missing dates unavailable."),
("View Saved Bank Profile","Complete; existing canonical route and eligibility rules, no silent bookmark removal."),
("Open Saved Comparison","Complete; ownership checked, original order/category restored, current data/preferences/engine reused."),
("Remove Saved Bank","Complete; protected POST deletes only current user's selected relationship."),
("Remove Saved Comparison","Complete; protected POST deletes only owned configuration; bank bookmarks remain."),
("Remove confirmation dialog","Complete; pure white native modal, cancel/close/Escape/focus handling and pending lock."),
("Browse Banks button","Complete; profile route only, no automatic selection/save."),
("Compare Banks button","Complete; comparison route only, no automatic persistence.")]
reqtable="| # | Requirement | Status |\n|---:|---|---|\n"+"\n".join(f"| {i} | {name} | {status} |" for i,(name,status) in enumerate(requirements,1))
limitations="""Verified customer satisfaction is unavailable in the existing approved runtime source, so live cards show N/A. No synthetic research, onboarding importance or recommendation percentage is used as satisfaction. Classification is withheld unless an eligible released bank record supplies it; the live released-bank view currently has zero rows. This does not prevent saving canonical identities.

Logo mappings are reused unchanged; absent assets use the existing Remix bank icon, not an invented logo. Canonical identities without eligible operational/profile/product data remain bookmarkable and open the existing unavailable-data profile state.

Responsive tests use installed desktop Chrome/Edge with viewport emulation, not physical mobile hardware or Safari/Firefox certification. Repeatable browser tests block third-party HTTPS, including the pre-existing remote icon font, so offline screenshots may show empty icon containers. The application reuses the same existing Remix Icon source and does not add a library. Main cards, text, logo assets and controls were exercised locally.

Saved configuration restoration retrieves current eligible information, not a historical rates/ratings/flags snapshot. No real-time synchronization service is used; fresh page loads and revisits read current account state. The existing sidebar/mobile arrangement is intentionally preserved.

JavaScript is required for client-side search and confirmed removal dialogs. Tabs, bank profiles and comparison links still navigate without it. Local Flask restart changes the existing randomly generated signing key when no fixed key is configured, so sign-in may be required again; no account/password is changed."""
doc("SCHEMA_INSPECTION_REPORT.md","Existing schema and migration decision","""Both required persistence tables already exist. The actual inspected CREATE TABLE definitions are retained in [schema_inspection.json](schema_inspection.json).

sb_saved_banks: existing composite primary key (user_id, bank_id), user/canonical-bank foreign keys, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP. No new timestamp was assigned to historical records.
sb_saved_comparisons: existing comparison ID/owner, two required and one optional bank FK, service FK, optional name, created_at/updated_at UTC DATETIME, generated canonical bank set/category key, unique (user_id, canonical_bank_set, category_key), distinct-bank CHECK and owner FK. Ordered bank_1/2/3 fields already store original order. No separate membership table is necessary.

**No migration is required, proposed or executed.** The already approved Comparison table is reused. No duplicate table, new server or service taxonomy was created. Read-only schema fingerprints remain exactly unchanged. This enhancement therefore needs no additional schema approval.""")
doc("SAVED_BANK_DATABASE_INTEGRATION_REPORT.md","Saved bank database integration","""The existing module_data.saved_banks reader and change_saved_bank mutation are reused. The read now returns actual created_at and UNIX_TIMESTAMP(created_at), sorts recent creation first, and keeps identity lookup optional rather than discarding a saved relationship if descriptive identity data is absent. The timestamp epoch provides correct UTC+08:00 formatting independent of the DB session time zone.

Every read/delete binds session user ID. Saving uses the existing unique user-bank key and idempotent SQL; removal deletes the relationship only. Actual timestamps survive duplicates and logout/login. Existing two live saved relationships and all seven accounts remain unchanged.

All original consumers still use these same records. Dashboard's existing save action displays an outlined Save Bank icon when unsaved and a filled Bookmarked management link when saved; the management link opens Bookmarks for confirmed removal. Bank Profile and Recommendations preserve their existing toggle actions with pending locks and server-confirmed feedback. No new bookmark buttons were added to unrelated screens.

[Functional cases](validation/functional_results.json), [parallel requests](validation/concurrency_results.json), [cross-screen browser actions](validation/browser_interactions.json).""")
doc("SAVED_COMPARISON_DATABASE_INTEGRATION_REPORT.md","Saved comparison database integration","""The already deployed sb_saved_comparisons table and comparison_store functions are reused. Save validates exactly two or three distinct canonical banks and the existing canonical service taxonomy, stores the original selected order and actual UTC creation date, and commits one atomic configuration INSERT. All Services remains NULL.

The generated bank-set/category uniqueness handles permutations and repeated concurrent saves. Duplicate saves now return the original ID without changing original order, name, creation date or updated date. This is the required behavior for this enhancement; older immutable Comparison documentation described updating order on duplicate saves and remains historical evidence, not the current contract.

Lists sort by created_at descending, not latest duplicate submission. Dates shown are creation dates. Current selection saved state is computed on Comparison loads; the existing Save button is locked while pending and becomes Comparison Saved only after server confirmation. Explicit Save is still required; browsing/comparing does not persist anything.

Deletion is ownership-filtered, transactional and removes only the configuration row. Existing FK/check/unique constraints are unchanged. There are zero live saved comparisons; all positive persistence tests use temporary accounts in disposable databases.

[Schema](SCHEMA_INSPECTION_REPORT.md), [functional results](validation/functional_results.json), [concurrency](validation/concurrency_results.json).""")
doc("DUPLICATE_PREVENTION_VALIDATION.md","Duplicate prevention validation","""Saved banks are unique by existing (user_id, bank_id). Repeated saves preserve actual original creation time. Saved comparisons are unique by current owner, sorted canonical bank set and category key; reversed order is a duplicate, while a different valid category is distinct. The first successful configuration remains unchanged.

Actual concurrency: eight simultaneous bank saves produce one relationship. Eight simultaneous comparison saves with opposite bank orders and different names produce one comparison, one new result and seven duplicate outcomes; all responses return the same ID and the winning original order/name remain intact.

UI guards disable pending mutation buttons and prevent repeated client requests. The database remains authoritative if a request is forged or repeated.
[Five real concurrency checks](validation/concurrency_results.json), [functional cases](validation/functional_results.json), [pending browser checks](validation/browser_interactions.json).""")
doc("SEARCH_VALIDATION_REPORT.md","Search functionality validation","""The browser filters only cards already authorized and returned for the signed-in account. Search indexes actual bank names, eligible released classifications and existing RESOLVED aliases. No whole-directory search or additional account records are serialized. Matching is case-insensitive and partial.

Clear Search restores all cards. A separate matching count changes while total summary/tab counts remain constant. No Matching Saved Banks is distinct from the actual zero-account empty state. The search field is omitted when no saved banks exist. Dialog replacement retains the current search where the account still has saved banks.

Real browser tests cover bank name, partial/case matching, an eligible classification contract, clearing and no matches. Approved aliases are sourced from the existing alias registry; the input never interpolates into SQL.
[Browser results](validation/browser_interactions.json), [functional privacy/escape checks](validation/functional_results.json).""")
doc("BANK_PROFILE_INTEGRATION_VALIDATION.md","Bank Profile integration validation","""Bookmarks links use /bank-profile?bank=canonical_id, selecting the existing canonical identity and retrieving current available facts. Missing operational data does not remove a saved relationship. Invalid identifiers remain rejected.

Existing Bank Profile save/remove forms use the same table, retain the existing layout and Nearby branch-aware links, prevent duplicate pending posts and show actual server-confirmed bookmark feedback. Tooltips are Save Bank / Remove from Bookmarks, with outlined/filled icons and accessible saved state. Removing in Bookmarks then opening Profile shows unsaved; saving in Profile then returning shows the same saved relationship.

Only the existing bookmark form labels, tooltip, status target and its existing JS listener changed. Profile CSS and all other information panels remain unchanged.
[Functional results](validation/functional_results.json), [browser synchronization](validation/browser_interactions.json), [preservation](validation/integrity_after.json).""")
doc("COMPARISON_RESTORATION_VALIDATION.md","Saved comparison restoration validation","""Open Comparison points to the existing /comparison?open=ID route. The route filters by authenticated owner before loading bank_1/2/3 and service ID. It then restores the original ordered repeated bank query parameters and canonical service selection and automatically renders results using current data and the existing recommendation engine/preferences.

Foreign account IDs return opaque 404 responses. Missing or invalid saved canonical selections produce a clear Saved Comparison Unavailable page, list the retained original identifiers, and offer explicit adjustment or return to Bookmarks. No saved bank or service is silently substituted and the saved record is retained. Canonical identities with missing eligible facts remain valid selections with normal unavailable-data panels.

Two-bank, three-bank, All Services, specific-category, saved-button state, post-removal unsaved state and unavailable-selection cases passed.
[Actual route cases](validation/functional_results.json), [actual browser restore](validation/browser_interactions.json).""")
doc("CROSS_SCREEN_SYNCHRONIZATION_REPORT.md","Cross-screen bookmark synchronization","""All supported bank actions share sb_saved_banks; all saved configurations share sb_saved_comparisons.

| Screen | Integration and validation |
|---|---|
| Dashboard | Existing save form retained, canonical saved-ID read added, pending submission guard; saved icon links to Bookmarks for confirmed management. No KPI/chart/design change. |
| Bank Profile | Existing toggle uses same record, outlined/filled state, tooltip and pending/server feedback. |
| Recommendations | Existing toggle uses same record, updated tooltip/messages and pending lock. Existing recommendation engine/filter results unchanged. |
| Comparison | Existing explicit Save control recognizes stored configuration, locks pending saves, offers direct Saved Comparisons link, preserves duplicate configuration. |
| Bookmarks | Owner-only cards/counts/search, Profile navigation, original comparison restoration and confirmed relationship/configuration removal. |

Page load/revisit refresh is sufficient; bookmark-related pageshow handlers reload restored browser-cache pages. Tabs do not require reauthentication. No WebSocket, polling service or extra persistence layer was added.

[Browser integration cases](validation/browser_interactions.json), [functional persistence and logout/login](validation/functional_results.json).""")
doc("ACCOUNT_OWNERSHIP_SECURITY_REPORT.md","Account ownership and security validation","""Session user ID owns all reads and mutations. Submitted owner/user IDs are rejected on bookmark-related mutation routes; unrelated Profile behavior is preserved. Bank removal binds user+bank; comparison retrieval/deletion binds user+comparison ID. User B cannot list, open or delete User A's saved records. Guests/anonymous users follow the existing login flow. Existing onboarding/session-version checks remain intact.

CSRF is required by the existing auth guard. Mutations use POST. Canonical banks/categories, action enums, confirmation flags, single values and comparison numeric bounds are validated server-side. GET cannot delete. SQL uses parameters. HTML/data attributes use Jinja escaping; dialog names use textContent. Duplicate/pending controls are backed by primary/unique constraints.

Forced commit failures roll back actual bank/comparison inserts in disposable databases. Generic unavailable/error states expose no internal errors or false success. A database retrieval failure shows Unable to Load Bookmarks and N/A totals, not zero or an empty account. Native white dialogs require explicit confirmation; Cancel, Close and Escape do not mutate records; failed removals stay retryable. Native modal focus containment and focus restoration were browser tested.

[Functional isolation/security/rollback cases](validation/functional_results.json), [browser failure/pending cases](validation/browser_interactions.json), [original security-related regressions](validation/regression_cases.json).""")
doc("FUNCTIONAL_TEST_REPORT.md","Functional and regression test results",table+"""

Actual check names/outcomes are retained in the linked JSON. Original preserved regression console output is in [regression_output.txt](validation/regression_output.txt); encoding output is in [encoding_output.txt](validation/encoding_output.txt). The historical before capture passed 40 checks and is kept separately.

Every data-modifying test runs against a uniquely named satisbank_rp_test_ disposable restore and temporary accounts; cleanup drops that database in finally. Browser fixture research/classification is in memory only. No fictional account, bookmark, comparison or research was inserted live. Live endpoint smoke checks use only anonymous login redirects and static GETs.

Validation found and resolved a DOM form-action name collision in the new removal fetch and an overly broad target-owner rejection that affected existing Profile tests. Fetch now reads the form action attribute; owner-field rejection is limited to bookmark-related routes. All existing 53 regression tests pass after these corrections. A browser test assumption that Dashboard must always show both saved and unsaved recommendation cards was corrected to check each actual eligible card against the account's saved records.""")
doc("RESPONSIVE_BROWSER_REPORT.md","Responsive browser validation","""Five required viewports: 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. Installed Edge and Chrome were used with fresh temporary browser profiles.

80 screenshots: 20 historical before; 40 after empty/populated bank/comparison states; 20 after white removal dialogs. All after populated fixtures have an explicit isolated-test footer. Before images also use isolated accounts, identified as Bookmark Test Account. Screenshots are references for layout, not public banking/research evidence.

Desktop summary cards sit side by side. Bank grid uses three columns where width permits, two at smaller desktop/tablet widths and one on mobile; comparison cards use two columns or one as needed. Tabs remain accessible, long names wrap, actions align at card bottoms, main surfaces are pure white and no horizontal overflow occurs. Native white dialogs fit tested viewports and support Cancel/Close/Escape/focus handling.

[360 responsive checks](validation/after_browser.json), [50 browser interactions](validation/browser_interactions.json), [browser versions/local origins](validation/supplemental_results.json), [screenshot inventory](screenshot_inventory.csv). Third-party icon font is blocked in repeatable offline captures; existing local logos and main styling are loaded. No physical-device claims are made.""")
doc("HEADER_SIDEBAR_PRESERVATION_REPORT.md","Header and sidebar preservation","""Shared header/sidebar templates, logo, CSS, shared base/module templates and shared JS retain exact baseline hashes. Sidebar label and /save-banks route remain unchanged; only the route-supplied page title and requested supporting sentence change.

Twenty matched Edge viewport/tab/data states compare both header and sidebar DOM/styles/geometry. All forty comparisons pass after normalizing only the authorized title/description. Natural description wrapping and 15px scrollbar adaptation are allowed explicitly; shared source/style hashes remain mandatory. No pixel-identity claim is made.

[DOM/geometry details](validation/header_sidebar_preservation.json), [source/function integrity](validation/integrity_after.json). Dashboard, Profile, Comparison and Recommendations changes are limited to the enumerated bookmark integration points; no layout/styles were redesigned. All Nearby sources and the unrelated nested route functions are unchanged.""")
doc("DATABASE_DATASET_INTEGRITY_REPORT.md","Database, dataset and application integrity",f"""A fresh protected pre-change backup was created and checksum/decryption verified at .local-backups/bookmarks_redesign/pre_redesign.dpapi. The independent original [integrity_baseline.json](integrity_baseline.json) was not overwritten.

Final live record/schema fingerprints match every original object. No table, view, live relationship, account, preference, bank fact or schema changed. Aggregate preserved counts: users={counts['users']}, user_preferences={counts['user_preferences']}, saved banks={counts['sb_saved_banks']}, saved comparisons={counts['sb_saved_comparisons']}, canonical identities={counts['sb_bank_identities']}. These totals are audit aggregates, not the count shown to every account; the UI always counts the current owner only.

All datasets, original/cleaned files, logos, historical reports/review packages, Nearby enhancement artifacts and Phase 9 research remain byte-identical. Exactly fifteen existing application files and four new paths are enumerated in [modified_file_inventory.csv](modified_file_inventory.csv). No unexpected file-integrity exceptions were found; see [runtime_log_exceptions.json](validation/runtime_log_exceptions.json).

Unrelated route/auth function AST checks and exact hashes protect original behavior. App startup, onboarding, recommendation engine/config, shared templates/styles/scripts and module styles are unchanged. [106 actual integrity checks](validation/integrity_after.json) contain aggregate hashes/counts only, never private rows, session secrets, passwords or dumps.""")
doc("SOURCE_FILE_REFERENCES.md","Modified and new application files",filetable+"\n\nActual application files remain in their normal project paths. Before/after SHA-256, sizes and integration reasons are in [modified_file_inventory.csv](modified_file_inventory.csv). This documentation directory does not contain credential files or decrypted backup contents.")
doc("LIMITATIONS.md","Verified-data and environment limitations",limitations)
doc("ROLLBACK_INSTRUCTIONS.md","Application rollback instructions","""No live schema/data migration was executed. Rollback is application-only.

1. Stop only verified SatisBank Flask listeners at the selected local port; preserve the XAMPP database service.
2. In the original Windows user context, import scripts/snapshot_bookmarks.py and call snapshot.unpack(). This verifies and decrypts the protected pre-change backup. Never print/export its SQL or private contents.
3. Restore only the fifteen modified application paths in modified_file_inventory.csv from the backup application mapping (base64 decode). Merge carefully if legitimate later changes exist.
4. Remove only the four new application paths in that inventory after resolving/confirming every absolute target remains inside New_Satisbank. Retain this documentation, integrity baseline and protected backup.
5. Restart the app with its existing configuration and verify original source/database/dataset hashes. Re-run required preserved checks in an isolated database.

Do not restore pre-enhancement SQL over the live database. It is unnecessary and could erase legitimate later saved records/accounts. Do not reset/recreate the database, delete original saved records or expose .local-backups.""")
doc("LOCAL_STARTUP_VALIDATION_GUIDE.md","Local startup and repeatable validation","""The verified local Flask checkout was refreshed on ports 5000/5001 after identifying the exact SatisBank app/launcher command paths. See [local_refresh.json](validation/local_refresh.json). No unrelated service or database service was stopped.

Start from New_Satisbank with existing XAMPP MariaDB/configuration:
python database/enhancements/bookmarks_redesign/scripts/serve_bookmarks.py --port 5000
Open http://localhost:5000/login, sign in with an existing account, then use the unchanged Save Banks sidebar item. The content headline is Bookmarks. The alternate verified port is 5001. A normal app.py start also uses the same updated source.

No paid API, cloud hosting, external bookmark service, extra database or new runtime dependency is required. Use the existing Python/Flask/MySQL environment. Browser validation additionally uses existing websocket-client/BeautifulSoup4 and installed Edge/Chrome; Node is used for syntax checks.

Repeat only checks needed after changes:
python database/enhancements/bookmarks_redesign/scripts/functional_tests.py
python database/enhancements/bookmarks_redesign/scripts/browser_interactions.py
python database/enhancements/bookmarks_redesign/scripts/concurrency_checks.py
python database/enhancements/bookmarks_redesign/scripts/run_regressions.py
python database/enhancements/bookmarks_redesign/scripts/capture_bookmarks.py after
python database/enhancements/bookmarks_redesign/scripts/verify_integrity.py
python database/enhancements/bookmarks_redesign/scripts/verify_deliverables.py

Do not rerun the fresh-baseline capture or overwrite before evidence. Do not rerun apply_integration.py/apply_cross_screen.py against already modified source; they are recorded one-time guarded edit scripts. Data mutation scripts enforce a unique disposable restored database; no test fixture belongs in the live database. Supplemental checks expect the two verified local ports and use only anonymous/static live GETs.""")
doc("BOOKMARKS_REDESIGN_REPORT.md","SatisBank 2.0 Bookmarks UI/UX redesign and functional integration",f"""The authorized Bookmarks implementation is complete and validated. No schema change was needed. No additional Phase 9 subphase or unrelated enhancement was started.

## All 23 requirements

{reqtable}

## Design and page behavior

Pure white #FFFFFF main, summary, bank, comparison, empty and confirmation surfaces. Royal blue #0052CC, canvas #F4F6FA, dark slate #102442, muted slate #556984, existing teal #0F766E and red #DC2626 for destructive/error states. Existing Dashboard and Bank Profile typography, spacing, icon library, rounded corners and soft raised/recessed shadows inform the page. No new icon library, decorative gradients or animation framework.

Two compact summary cards precede accessible Saved Banks / Saved Comparisons tabs. Saved Banks is default. Independent empty states provide Browse Banks / Compare Banks. Search only appears for a nonempty owned bank collection and does not change total counts. Lists use actual original creation timestamps, and missing metadata/date/rating has an honest unavailable state. Native white dialogs confirm only selected Bookmarks removals.

The existing shared header/sidebar/logo/navigation are unchanged; the route provides the required Bookmarks headline and description. Minimal integration changes are limited to existing bookmark actions on Dashboard, Profile, Recommendations and Comparison, with every changed path listed below. Dashboard's filled saved link opens Bookmarks for confirmed management; existing Profile/Recommendations toggles remain in place.

## Persistence and data outcome

Existing sb_saved_banks and sb_saved_comparisons tables support all required fields/constraints. No migration was proposed or applied. Canonical identity, category and owner validations remain server-authoritative.

The original live database remains at {counts['users']} accounts, {counts['user_preferences']} preference records, {counts['sb_saved_banks']} saved banks and {counts['sb_saved_comparisons']} saved comparisons across accounts. The UI shows each authenticated owner's own totals. All existing records, datasets, bank logos and Phase 9 research remain unchanged. The 43 original inventory entries and 49 canonical identities are preserved.

Comparison saves are explicit, order-insensitive duplicates preserve the first configuration/date/name, distinct categories can coexist, and reopening reuses current eligible facts and the unchanged engine/preferences. A saved comparison stores configuration, not ratings/rates/fees/flags/HTML.

## Actual validation results

{table}

80 before/after/empty/populated/dialog screenshots cover all required sizes and both installed browsers. Detailed test case names, actual results and original regression output are retained under validation/. Data-modifying tests use temporary accounts and unique disposable restored databases only.

## Modified and added application files

Fifteen existing application files changed; four paths were added. All are UTF-8 without BOM. Source paths remain in their correct application folders; the report directory contains documentation, validation and references.

{filetable}

## Preservation and remaining limitations

Shared header/sidebar/base/module source hashes are unchanged. Forty matched shell comparisons pass. Unrelated nested route/auth functions remain structurally identical. Other module styles, all Nearby implementation files, datasets, evidence and historical reports are preserved. The fifteen enumerated edits are necessary bookmark integration changes permitted by the prompt.

{limitations}

## Review evidence

- [Schema inspection / no migration](SCHEMA_INSPECTION_REPORT.md), [actual CREATE TABLE definitions](schema_inspection.json).
- [Saved banks integration](SAVED_BANK_DATABASE_INTEGRATION_REPORT.md), [saved comparisons integration](SAVED_COMPARISON_DATABASE_INTEGRATION_REPORT.md), [duplicate prevention](DUPLICATE_PREVENTION_VALIDATION.md).
- [Search](SEARCH_VALIDATION_REPORT.md), [Profile integration](BANK_PROFILE_INTEGRATION_VALIDATION.md), [comparison restoration](COMPARISON_RESTORATION_VALIDATION.md), [cross-screen synchronization](CROSS_SCREEN_SYNCHRONIZATION_REPORT.md).
- [Ownership and security](ACCOUNT_OWNERSHIP_SECURITY_REPORT.md), [functional results](FUNCTIONAL_TEST_REPORT.md), [responsive browser testing](RESPONSIVE_BROWSER_REPORT.md).
- [Header/sidebar preservation](HEADER_SIDEBAR_PRESERVATION_REPORT.md), [database/dataset integrity](DATABASE_DATASET_INTEGRITY_REPORT.md), [modified-file hashes](modified_file_inventory.csv).
- [Source references](SOURCE_FILE_REFERENCES.md), [screenshot inventory](screenshot_inventory.csv), [local startup/validation](LOCAL_STARTUP_VALIDATION_GUIDE.md), [rollback](ROLLBACK_INSTRUCTIONS.md), [deliverables index](DELIVERABLES_INDEX.md).

No unresolved implementation defect remains in the tested scope. Stop here for user review and approval before further work.""")
shots=sorted((OUT/"screenshots").rglob("*.png"))
with (OUT/"screenshot_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["relative_path","bytes","scope"])
    for p in shots:w.writerow([p.relative_to(OUT).as_posix(),p.stat().st_size,"Disposable account only; demonstration bookmarks. After images have explicit isolated-test footer."])
doc("DELIVERABLES_INDEX.md","Required deliverables index","""1. BOOKMARKS_REDESIGN_REPORT.md.
2. modified_file_inventory.csv and SOURCE_FILE_REFERENCES.md.
3. screenshots/before/ and screenshots/after/ with matching viewport/state filenames.
4-6. after/*empty*banks.png and after/*empty*comparisons.png.
7-8. after/*populated*banks.png and after/*populated*comparisons.png.
9-10. after/*populated*banks-dialog.png and after/*populated*comparisons-dialog.png.
11-13. Filenames containing 1920, 1366, 768, 390 and 360; full list in screenshot_inventory.csv.
14. SAVED_BANK_DATABASE_INTEGRATION_REPORT.md.
15. SAVED_COMPARISON_DATABASE_INTEGRATION_REPORT.md.
16. No proposed migration required; decision and actual schema in SCHEMA_INSPECTION_REPORT.md / schema_inspection.json.
17. DUPLICATE_PREVENTION_VALIDATION.md.
18. SEARCH_VALIDATION_REPORT.md.
19. BANK_PROFILE_INTEGRATION_VALIDATION.md.
20. COMPARISON_RESTORATION_VALIDATION.md.
21. CROSS_SCREEN_SYNCHRONIZATION_REPORT.md.
22. ACCOUNT_OWNERSHIP_SECURITY_REPORT.md.
23. FUNCTIONAL_TEST_REPORT.md and actual validation JSON/text.
24. RESPONSIVE_BROWSER_REPORT.md and actual browser JSON/screenshots.
25. HEADER_SIDEBAR_PRESERVATION_REPORT.md and validation/header_sidebar_preservation.json.
26. DATABASE_DATASET_INTEGRITY_REPORT.md, integrity_baseline.json and validation/integrity_after.json.
27. ROLLBACK_INSTRUCTIONS.md.

Additional: executable validation scripts, LOCAL_STARTUP_VALIDATION_GUIDE.md and LIMITATIONS.md. Protected backup contents remain outside this documentation directory and are never exported here.""")
print("Bookmarks documentation complete;",len(files),"application paths;",len(shots),"screenshots")
