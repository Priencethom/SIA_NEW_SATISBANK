"""Write enhancement review deliverables and read-only live integrity verification."""
import ast,csv,difflib,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
from snapshot_rp import APP,PHASE,BASE,BACKUP,connection,fingerprint,schema_hashes,files,sha
OUT=PHASE
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def finish():
    if (OUT/"deployment_state.json").exists():
        raise SystemExit("Already deployed. Use post_deployment_validate.py; preserve this preparation report generator.")
    baseline=read(BASE);checks=[]
    def check(name,passed,details):checks.append(dict(check=name,passed=bool(passed),details=details))
    with connection() as db:
        db.rollback()
        with db.cursor() as c:c.execute("SET TRANSACTION READ ONLY")
        db.start_transaction(consistent_snapshot=True)
        actual=fingerprint(db);schema=schema_hashes(db)
        with db.cursor() as c:
            c.execute("SHOW COLUMNS FROM users LIKE 'address'");address_exists=bool(c.fetchone())
            c.execute("SELECT COUNT(*) FROM information_schema.SCHEMATA WHERE SCHEMA_NAME LIKE 'satisbank_rp_test_%'");leftovers=c.fetchone()[0]
        db.rollback()
    current=files();modified=[p for p,h in baseline["files"].items() if current.get(p)!=h]
    additions=sorted(set(current)-set(baseline["files"]))
    check("All 36 tables and six release views unchanged",actual==baseline["objects"],"All row/schema aggregate fingerprints match the new enhancement baseline.")
    check("Live database structure unchanged",schema==baseline["schema"],"No approved live migration yet.")
    check("Existing seven users and all fields preserved",actual["users"]==baseline["objects"]["users"] and actual["users"]["records"]==7,"Includes password fields through aggregate fingerprint; no values exported.")
    check("Existing two preferences preserved",actual["user_preferences"]==baseline["objects"]["user_preferences"] and actual["user_preferences"]["records"]==2,"Exact row and schema hash.")
    check("Existing saved bank preserved",actual["sb_saved_banks"]==baseline["objects"]["sb_saved_banks"] and actual["sb_saved_banks"]["records"]==1,"Exact row and schema hash.")
    check("Live address migration not applied",not address_exists,"Approval required; candidate only exercised on isolated databases.")
    check("All preexisting files preserved",not modified,modified)
    check("Only authorized protected backup added outside enhancement",additions==[BACKUP.relative_to(APP).as_posix()],additions)
    phase9=[p for p in baseline["files"] if p.startswith("database/phase9/")]
    check("Phase 9A evidence and earlier phase9 files unchanged",all(current[p]==baseline["files"][p] for p in phase9),f"{len(phase9)} files compared.")
    datasets=[p for p in baseline["files"] if p.startswith("datasets/")]
    check("All original cleaned processed and metadata datasets unchanged",all(current[p]==baseline["files"][p] for p in datasets),f"{len(datasets)} files compared.")
    logos=[p for p in baseline["files"] if p.startswith("static/images/BankLogo/")]
    check("Every existing bank logo preserved",all(current[p]==baseline["files"][p] for p in logos),f"{len(logos)} logos compared.")
    check("Recommendation code and configuration unchanged",all(current[p]==baseline["files"][p] for p in ["recommendation_engine.py","recommendation_config.py","module_data.py","onboarding.py"]),"No algorithm or preference retrieval changes.")
    check("No operational promotion",all(v["records"]==0 for n,v in actual.items() if n.startswith("sb_operational_") or n.startswith("sb_public_") or n=="sb_confirmed_map_locations"),"No unverified records released.")
    check("Protected backup preserved",sha(BACKUP)==baseline["backup_sha256"],"Windows DPAPI CurrentUser; excluded from the review directory.")
    check("Disposable test databases cleaned up",leftovers==0,f"Remaining satisbank_rp_test_* databases: {leftovers}.")
    inventory=[];patch=[]
    for f in sorted((OUT/"proposed_files").rglob("*")):
        if not f.is_file():continue
        relative=f.relative_to(OUT/"proposed_files").as_posix();original=APP/relative
        before=original.read_text(encoding="utf-8-sig").splitlines(True) if original.exists() else []
        after=f.read_text(encoding="utf-8").splitlines(True)
        patch.extend(difflib.unified_diff(before,after,fromfile="a/"+relative,tofile="b/"+relative))
        inventory.append(dict(relative_path=relative,change="modified" if original.exists() else "new",deployment_status="STAGED_NOT_APPLIED",
            before_sha256=sha(original) if original.exists() else "",candidate_sha256=sha(f)))
        if f.suffix==".py":ast.parse(f.read_text(encoding="utf-8"))
    with (OUT/"modified_files.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(inventory[0]));w.writeheader();w.writerows(inventory)
    (OUT/"code_changes.patch").write_text("".join(patch),encoding="utf-8")
    check("Eleven reviewed candidate files",len(inventory)==11,"One new account service module; ten modified existing source/template/style/test files.")
    check("Test application matches proposed files",all(sha(OUT/"test_app"/r["relative_path"])==r["candidate_sha256"] for r in inventory),"Exact candidate bytes used for isolated tests.")
    tests=read(OUT/"validation/test_results.json");browser=read(OUT/"validation/browser_results.json");migration=read(OUT/"validation/isolated_migration.json")
    check("Automated functional security and regression tests",tests["failed"]==0 and tests["skipped"]==0 and tests["tests"]==53,f"{tests['passed']} passed; {tests['failed']} failed; {tests['skipped']} skipped.")
    check("Desktop tablet and phone browser checks",browser["failed"]==0,f"{browser['passed']} passed; {browser['failed']} failed.")
    check("Isolated migration preserves old account fields",migration["all_original_account_fields_preserved"] and migration["existing_users_with_null_address"]==7,"No invented addresses and no old password/account updates.")
    screenshots=list((OUT/"screenshots").rglob("*.png"))
    check("Before and after screenshots preserved",len(screenshots)==24,"Eight before screenshots and sixteen after screenshots. Fictional isolated accounts only.")
    write(OUT/"validation/integrity_after.json",dict(objects=actual,schema=schema,preexisting_file_changes=modified,
        additions_outside_enhancement=additions,live_address_column_exists=address_exists,
        users_before=baseline["objects"]["users"]["records"],users_after=actual["users"]["records"],
        preferences_before=baseline["objects"]["user_preferences"]["records"],preferences_after=actual["user_preferences"]["records"],
        saved_banks_before=1,saved_banks_after=actual["sb_saved_banks"]["records"],phase9_files_compared=len(phase9),
        all_phase9_files_unchanged=True if all(current[p]==baseline["files"][p] for p in phase9) else False))
    validation=dict(status="IMPLEMENTED_AND_VALIDATED_IN_ISOLATION; AWAITING_USER_SCHEMA_APPROVAL",
        generated_at_utc=datetime.now(timezone.utc).isoformat(),live_migration_applied=False,application_changes_applied=False,
        live_users_before=7,live_users_after=actual["users"]["records"],live_preferences_before=2,live_preferences_after=actual["user_preferences"]["records"],
        test_cases_passed=tests["passed"],test_cases_failed=tests["failed"],browser_checks_passed=browser["passed"],browser_checks_failed=browser["failed"],
        integrity_and_artifact_checks_passed=sum(c["passed"] for c in checks),integrity_and_artifact_checks_failed=sum(not c["passed"] for c in checks),
        checks=checks,phase9b_started=False)
    write(OUT/"validation_results.json",validation)
    (OUT/"PROTECTED_BACKUP_REFERENCE.md").write_text(f"""# Protected backup reference

Path relative to New_Satisbank: .local-backups/registration_profile/pre_enhancement.dpapi

SHA-256: {baseline['backup_sha256']}

Created before any candidate implementation. Contains a protected database snapshot and pre-enhancement application bytes. Original Windows user/profile context is required to decrypt it.

Snapshot counts: seven users, two preferences, one saved bank, 49 bank identities, 48 localities; 36 tables and six views. This supersedes no previous baseline; the earlier Phase 9A evidence remains unchanged.

The backup is outside this review directory. Do not distribute it or export its SQL/account/password contents. Tests decrypt in memory and restore only to a uniquely named disposable database. Each isolated database is removed in a finally block.
""",encoding="utf-8")
    (OUT/"ROLLBACK.md").write_text("""# Rollback instructions

Current state: candidate implementation and isolated testing only. No live schema/application change has been applied, so no live rollback is necessary.

Protected snapshot: .local-backups/registration_profile/pre_enhancement.dpapi.
Integrity baseline: integrity_baseline.json.
Candidate file paths and original/candidate checksums: modified_files.csv.

After an explicitly approved deployment, if rollback is needed:
1. Stop the local server and preserve a new protected snapshot of current accounts/preferences and any addresses added after deployment.
2. Compare target-file checksums to the applied inventory. Preserve intervening user edits rather than overwriting them.
3. Restore only the inventoried application files from the protected pre-enhancement application snapshot. Keep bank logos, datasets and Phase 9A research untouched.
4. Normally retain the backward-compatible nullable address column. Do not drop a column that could contain new private addresses; dropping it requires separate approval.
5. Do not restore the entire old database, reset satisbank_new, delete accounts, reimport Phase 4, run migrate_auth.py or overwrite passwords/preferences as a rollback shortcut.
6. Restart the server and compare user/preference/saved-bank counts, existing account fields and release/data fingerprints. Address data stays private even when the old UI is restored.

The isolated test runner restores/drops only its own unique satisbank_rp_test_* database. No rollback, live restore or migration was executed in this enhancement preparation.
""",encoding="utf-8")
    (OUT/"BROWSER_TESTING_RESULTS.md").write_text(f"""# Browser testing results

Microsoft Edge headless with a fresh temporary browser profile. No personal browser session data was used or preserved.

Viewports: 1366×768 desktop, 768×1024 tablet, 390×844 phone, 360×800 small phone.

Final result: {browser['passed']} checks passed, {browser['failed']} failed. The initial before-image pass also passed 16 checks.

Checks cover horizontal overflow, scrollable registration card, field order, password visibility, password confirmation feedback, strength guidance, three profile sections, keyboard focus, email-change password requirements, edit/password forms, an actual profile-save submission, persistence after reopening, and Cancel navigation.

Screenshots: screenshots/before/ (8) and screenshots/after/ (16). Profile screenshots capture full page content; registration captures the viewport to show the split layout and scrollable card.

External HTTPS font/icon resources were blocked in this isolated browser run. Local layout and functionality passed; icons relying on the existing CDN may appear blank in screenshots. Chrome, Firefox, Safari and a dedicated screen-reader audit were not run.

Machine results: validation/browser_results.json and validation/browser_before.json.
""",encoding="utf-8")
    file_listing="\n".join("- "+r["relative_path"]+" — "+r["change"] for r in inventory)
    report=f"""# SatisBank 2.0 — Registration and Profile Enhancement Report

## Status

**Implemented and validated in an isolated copy; live deployment awaits explicit schema approval.**

Your request, section 3, states: “Request my approval before changing the database schema.” The live users table has no address column. The reviewed proposal adds exactly one nullable VARCHAR(255) address column. No live application or schema change has been applied.

Actual enhancement baseline: **7 users, 2 preference records and 1 saved-bank record**. The previously reported six-user count was already out of date when this separate task began. The new baseline records seven without changing Phase 9A evidence.

## Registration

The form uses the exact requested order and placeholders: Full Name (Juan Dele Cruz), Address (e.g. Macalong, Asingan, Pangasinan), Email Address (e.g. JuanDC@gmail.com), Password and Confirm Password. Existing branding, split layout, input icons, typography, legal links and scrollable form card are retained.

Required name/address/email validation, case-insensitive duplicate email prevention, matching passwords and Terms acceptance are checked server-side. Valid non-password fields and the agreement remain visible after errors; password values are never refilled. Passwords use Werkzeug secure hashing. Existing CSRF protection remains in place. Successful registration starts the existing authenticated onboarding workflow.

New/changed passwords use 15–256 characters, permit Unicode and spaces, and reject a small local set of predictable values. The meter gives length/predictability guidance, not an entropy or breached-password guarantee. Existing account passwords remain accepted by the login flow without forced reset.

## Profile and Edit Profile

Personal Information, Banking Preferences and Account Settings are separate responsive cards. Initials, actual full name, private address, email, client type and current banks are rendered from the authenticated account and saved questionnaire.

Edit Profile updates only name, address and email. Email changes require current-password verification before duplicate-email lookup or update. The email unique index also handles races. Account ownership comes exclusively from session.user_id; posted target IDs and role fields are ignored. The transaction locks the current account and rechecks session_version.

Old accounts with NULL addresses display an invitation to add one; no address is fabricated. Save/Cancel work with native forms and links. Names and addresses remain escaped by Jinja and quoted form attributes.

## Banking preferences and recommendations

All eight saved answer groups are displayed with explicit importance labels. Prospective clients receive a no-current-bank message. Unresolved legacy history is preserved and remains visible.

Update Onboarding Questionnaire reopens the existing prefilled survey. Its existing single-record upsert, legacy preservation and transactional save are reused. Tests prove saved changes appear in Profile/Dashboard and that Recommendations reevaluates with the newest importance weights. No preference is treated as a bank satisfaction score; no recommendation algorithm/configuration or banking dataset was changed.

## Change Password and session handling

The form verifies the current password, validates the new passphrase, checks confirmation and rejects reuse. Only the new secure hash is saved. Passwords never appear in rendered values.

Email/password changes increment session_version atomically. The current session is recreated, its CSRF token is renewed on the next form, remember-session behavior is retained, and other signed-in sessions fail their next protected request. Name/address-only changes update the current display name without replacing banking preferences.

## Address storage and migration

See [MIGRATION_PROPOSAL.md](MIGRATION_PROPOSAL.md) and [migration_proposal.sql](migration_proposal.sql):

    ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL AFTER full_name;

The test migration left all seven old accounts with NULL addresses and preserved every original account field. No table, index, release view, password, preference or dataset backfill is proposed. MariaDB DDL can briefly lock the table and commits independently; schema approval is required.

The protected backup reference and initial checksums are in [PROTECTED_BACKUP_REFERENCE.md](PROTECTED_BACKUP_REFERENCE.md) and [integrity_baseline.json](integrity_baseline.json). The live schema remains unchanged.

## Security and privacy

Parameterized SQL, authenticated owner checks, CSRF, server validation, row locks, unique-email enforcement, escaped templates and no-store private responses are maintained. Private addresses are selected only for the current user's Profile and are not put in the signed cookie, URLs, public analytics or recommendation scoring.

Privacy Policy wording now describes address collection, private profile use and correction, and password verification for email changes. No legal-compliance certification is claimed.

The password/session choices were checked against [OWASP authentication guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html). Template escaping and CSRF handling were reviewed against [Flask security documentation](https://flask.palletsprojects.com/en/stable/web-security/), accessed 27 November 2026. These sources inform the implementation, not a claim that the academic application satisfies every production security requirement.

## Files prepared

All files are staged with original relative structure in proposed_files/. Exact diffs are in code_changes.patch; original/candidate hashes are in modified_files.csv.

{file_listing}

The isolated runnable copy is test_app/. app.py, module_data.py, onboarding.py, system_modules.css and base_auth.css were inspected and do not need modification. Existing bank logos remain untouched.

## Testing results

- Final functional/security/regression tests: **{tests['passed']} passed, {tests['failed']} failed, {tests['skipped']} skipped**.
- Final browser checks: **{browser['passed']} passed, {browser['failed']} failed**.
- Live integrity/artifact checks: **{validation['integrity_and_artifact_checks_passed']} passed, {validation['integrity_and_artifact_checks_failed']} failed**.
- Isolated migration preserved seven complete original account records and left all addresses NULL.
- 24 before/after screenshots use fictional accounts and disposable databases.
- All temporary enhancement databases were removed.

The 53 unique automated cases include 34 enhancement-specific cases, one existing authentication end-to-end regression and 18 recommendation-engine scenarios. They cover every requested registration/profile/password/CSRF/isolation/onboarding synchronization category. The initial test harness had three fixture/setup failures; corrected fixtures were rerun successfully. That initial result is retained as validation/test_results_initial.json. Final results are validation/test_results.json.

Browser scope and external-asset limitations are documented in [BROWSER_TESTING_RESULTS.md](BROWSER_TESTING_RESULTS.md).

## Before/after live integrity

Users: **7 → {actual['users']['records']}**. Preferences: **2 → {actual['user_preferences']['records']}**. Saved banks: **1 → {actual['sb_saved_banks']['records']}**.

All existing account/password/preference rows and all 36 tables/six views retain their baseline fingerprints. All preexisting file checksums match, including {len(phase9)} Phase 9 files, {len(datasets)} dataset files, all {len(logos)} bank logos and prior protected backups. The only new file outside this enhancement directory is the authorized protected backup.

No live account action, schema migration, operational promotion or banking-data change was performed. Phase 9B has not started.

## Remaining limitations and approval

The enhancement is not yet active on /register or /profile in the live project. The user must approve the one-column migration before code requiring address is deployed. All implementation/testing preparation is complete and reviewable.

A verified email-delivery/ownership-confirmation workflow, MFA, distributed login throttling, a comprehensive breached-password corpus and additional browser engines are outside this request. Email changes use the required current-password verification. Address validation checks format/length, not proof of residency.

After approval, scripts/apply_after_approval.py --apply-approved verifies the protected backup, unchanged live baseline and exact candidate hashes before applying only this column and the eleven reviewed files. Do not run it without explicit user approval. Restart the local server, run read-only preservation/smoke checks, and update this report with deployment results.

[ROLLBACK.md](ROLLBACK.md) preserves account data and normally retains the harmless nullable column rather than dropping any newly entered addresses. No rollback was executed.
"""
    (OUT/"REGISTRATION_PROFILE_ENHANCEMENT_REPORT.md").write_text(report,encoding="utf-8")
    (OUT/"README.md").write_text("""# Registration and Profile enhancement review

The candidate implementation is complete and tested. Live schema/code are unchanged pending explicit user approval of the nullable address column.

- [Enhancement report](REGISTRATION_PROFILE_ENHANCEMENT_REPORT.md)
- [Migration proposal](MIGRATION_PROPOSAL.md)
- [Validation results](validation_results.json)
- [Browser testing](BROWSER_TESTING_RESULTS.md)
- [Candidate files and hashes](modified_files.csv)
- [Code diff](code_changes.patch)
- [Backup reference](PROTECTED_BACKUP_REFERENCE.md)
- [Rollback](ROLLBACK.md)
- Screenshots: screenshots/before/ and screenshots/after/
- Source candidates: proposed_files/
- Isolated runnable source: test_app/

Only after explicit approval: python database/enhancements/registration_profile/scripts/apply_after_approval.py --apply-approved

Current live counts: seven users, two preferences, one saved bank. No Phase 9A research was edited; Phase 9B has not started.
""",encoding="utf-8")
    print(json.dumps({k:validation[k] for k in ["status","test_cases_passed","test_cases_failed","browser_checks_passed","browser_checks_failed","integrity_and_artifact_checks_passed","integrity_and_artifact_checks_failed","live_users_before","live_users_after"]},indent=2))
    if any(not c["passed"] for c in checks):raise SystemExit(1)
if __name__=="__main__":finish()
