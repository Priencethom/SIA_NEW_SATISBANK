# Template encoding fix

Completed 2026-11-27 (Asia/Taipei client date). The visible text above the SatisBank logo and unintended invisible BOM output are removed at their source. Both existing local servers were refreshed and verified; no CSS or JavaScript hiding was used.

## Exact root cause

Line 1, column 1 of templates/1-dashboard/dashboard.html contained literal U+00EF U+00BB U+00BF characters (the displayed mojibake), encoded as C3 AF C2 BB C2 BF. This is the visible text corresponding to a UTF-8 BOM misdecoded as single-byte characters.

Line 1, column 1 of templates/module_base.html contained actual EF BB BF bytes, decoded by Jinja's UTF-8 loader into U+FEFF. Five more child/error templates had the same leading BOM.

Each marker preceded its Jinja extends statement. Jinja treats that prefix as top-level template text and emits it before the parent document. Thus Dashboard rendered the literal triplet plus the shared parent BOM before base.html's DOCTYPE; some other modules rendered two consecutive BOMs. A file saved as plain UTF-8 can still contain literal mojibake, so changing the save encoding alone cannot remove that six-byte Dashboard prefix.

The logo asset and sidebar were not the source. templates/base.html, templates/components/_sidebar.html and templates/components/_header.html were already free of all three requested marker forms and remain byte-identical.

## Affected files and exact modifications

| Live file | Line | Removed leading bytes (hex) | Finding |
|---|---:|---|---|
| templates/1-dashboard/dashboard.html | 1 | C3 AF C2 BB C2 BF | Literal mojibake text |
| templates/4-recommendations/recommendations.html | 1 | EF BB BF | UTF-8 BOM / U+FEFF |
| templates/5-bankInfo/nearbyBanks.html | 1 | EF BB BF | UTF-8 BOM / U+FEFF |
| templates/6-general/saveBanks.html | 1 | EF BB BF | UTF-8 BOM / U+FEFF |
| templates/module_base.html | 1 | EF BB BF | UTF-8 BOM / U+FEFF |
| templates/support/help_center.html | 1 | EF BB BF | UTF-8 BOM / U+FEFF |
| templates/system_error.html | 1 | EF BB BF | UTF-8 BOM / U+FEFF |

Exactly **24 prefix bytes across 7 templates** were removed. Every remaining byte, line ending, template block, tag, class, layout element, header/sidebar control and page content in those files is preserved. All affected files are valid UTF-8 without BOM. No unrelated mojibake punctuation, content, CSS, JavaScript or module behavior was changed.

Additional prevention:
- .editorconfig specifies charset = utf-8 for live HTML templates; compatible editors save without adding a BOM.
- test_template_encoding.py scans every live template for EF BB BF / U+FEFF anywhere and the literal mojibake triplet, rejects unintended output outside inheritance blocks, compiles templates, checks referenced includes/parents and verifies the editor rule.
- Run: python -m unittest test_template_encoding -v. This is a regression guard, not a CSS/JavaScript workaround or runtime output sanitizer. Editors without EditorConfig support still need UTF-8 without BOM selected.

Original affected files are backed up unchanged under .local-backups/template_encoding_fix/templates/. No application rollback or database restoration was performed.

## Inheritance and HTML document validation

The live Flask template loader uses New_Satisbank/templates, not historical test_app/test_app_before/source_files directories. All **25 live HTML templates** were inspected and compiled. The shared chain is child page -> module_base.html -> base.html, with header/sidebar included in the base/body flow. Auth pages use auth/base_auth.html; its macro/comment/whitespace prelude emits no non-whitespace characters before its document.

Before the fix, 48 of 214 rendered/browser checks failed. Browser pages observed outside standards mode: 1366 /dashboard, 1366 /recommendations, 1366 /nearby-banks, 1366 /help-support, 390 /dashboard, 390 /recommendations, 390 /nearby-banks, 390 /help-support.

After the fix, **230 rendered/browser checks passed; zero failed**:
- 13 real HTTP page routes plus Saved Banks, Profile, Survey and system-error renders using in-memory fictional contexts.
- Exactly one DOCTYPE/html/head/body; no non-whitespace prefix before DOCTYPE; UTF-8 metadata and document title/stylesheets correctly in head. SVG title elements correctly remain inside SVG.
- Fresh Microsoft Edge checks for all 8 logo-bearing guest modules at 1366x768 and 390x844 confirm CSS1Compat standards mode, valid document structure, no marker text or stray body text.
- Shared header/sidebar DOM and computed font/background/color remain identical to before at both sizes. Removal of corrupt document prefixes corrects parser mode and any resulting phantom spacing; there is no redesign.
- Dashboard before/after screenshots are in screenshots/. The inherited browser harness blocks external fonts/icons, so those screenshots may show existing fallback fonts/empty icon containers; shared icon markup/assets are unchanged.

**4 automated regression tests pass.** Live HTTP verification on ports 5000 and 5001 adds **48 passing checks, zero failures** across Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, How It Works and Help Support. No backend data-modification test was used. The existing guest activation only sets a signed client-side session cookie.

## Preservation and scope

**36 integrity assertions passed; 0 failed.** All database object/record fingerprints and schema hashes match the pre-fix baseline exactly. All datasets, CSS/JavaScript/assets, backend source, historical research/evidence and unrelated live templates are unchanged. Only the seven source prefixes changed; .editorconfig, the regression test and this review directory are supporting additions.

Inspected additionally: 56 HTML files in historical/proposed/source-copy directories; 19 contain old markers. These are inactive historical artifacts and remain untouched. In particular, the IDE's registration_profile/test_app_before tabs are snapshots, not the running app. Original-source backups intentionally preserve the old bytes as recovery evidence.

Runtime log append exceptions, if any, are listed with original-prefix verification in integrity_results.json. No historical result was rewritten. No live schema, data, account, preference, saved record or dataset change was made.

## Evidence and review

- baseline.json: exact original marker positions/hex, file hashes, schema/record fingerprints and archived-template audit.
- modified_templates.csv: exact changed-file hashes and removed bytes.
- before.json / after.json: raw rendered-prefix checks and browser document/shell observations.
- unit_results.txt: actual repeatable regression output.
- live_results.json: current local-server results.
- integrity_results.json: database/dataset/application preservation and log reconciliation.
- screenshots/before and screenshots/after: matching Dashboard desktop/mobile captures.

The fix changes the source encoding/content only. A cache refresh of the verified intended local app processes ensures running non-debug Jinja caches no longer serve the old templates. No header/sidebar/Dashboard design or other module feature was altered.
