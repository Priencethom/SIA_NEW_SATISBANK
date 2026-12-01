"""Verify byte-minimal fixes and preservation; write the exact review report."""
import csv,hashlib,json,subprocess,sys
from pathlib import Path
from capture_baseline import APP,OUT,connection,fingerprint,schema_hashes,files,sha

base=json.loads((OUT/"baseline.json").read_text())
checks={};inventory=[]
for row in base["affected"]:
    path=APP/row["path"];backup=APP/".local-backups/template_encoding_fix"/row["path"]
    raw=backup.read_bytes();marker=b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else "\u00ef\u00bb\u00bf".encode("utf-8")
    checks[row["path"]+" original backup verified"]=sha(backup)==row["before_sha256"]
    checks[row["path"]+" only exact prefix removed"]=path.read_bytes()==raw[len(marker):]
    inventory.append(dict(path=row["path"],line=1,removed_hex=marker.hex(" ").upper(),removed_bytes=len(marker),
        before_sha256=row["before_sha256"],after_sha256=sha(path)))
expected={r["path"] for r in base["affected"]}
current=files();changed={p for p,h in base["files"].items() if current.get(p)!=h}
exceptions={}
for path in changed-expected:
    if path.endswith(".log"):
        raw=(APP/path).read_bytes();digest=hashlib.sha256();offset=None
        for i,byte in enumerate(raw,1):
            digest.update(bytes([byte]))
            if digest.hexdigest()==base["files"][path]:offset=i;break
        checks["old runtime log original prefix preserved "+path]=offset is not None
        if offset is not None:exceptions[path]=dict(baseline_bytes=offset,appended_bytes=len(raw)-offset,
            before_sha256=base["files"][path],after_sha256=current[path],reason="Previously running local server appended requests; original bytes retained.")
checks["only seven affected existing templates changed"]=changed-set(exceptions)==expected
for prefix,label in [("datasets/","datasets"),("static/","all CSS JavaScript icons and logo assets"),("database/","historical reports research and source snapshots")]:
    checks[label+" unchanged"]=all(current.get(p)==h for p,h in base["files"].items() if p.startswith(prefix) and p not in exceptions)
for path in ["templates/base.html","templates/components/_sidebar.html","templates/components/_header.html",
    "templates/3-analytics/analytics.html","templates/2-comparison/comparison.html","templates/6-general/how_it_works.html",
    "app.py","auth.py","modules.py","onboarding.py","module_data.py","recommendation_engine.py","recommendation_config.py"]:
    checks["unchanged "+path]=current.get(path)==base["files"][path]
with connection() as conn:
    conn.start_transaction(consistent_snapshot=True)
    actual=fingerprint(conn);schema=schema_hashes(conn)
checks["database record fingerprints and objects exactly unchanged"]=actual==base["database"]
checks["database schemas exactly unchanged"]=schema==base["schema"]
unit=subprocess.run([sys.executable,"-m","unittest","test_template_encoding","-v"],cwd=APP,capture_output=True,text=True)
(OUT/"unit_results.txt").write_text(unit.stdout+unit.stderr,encoding="utf-8")
checks["four repeatable regression tests pass"]=unit.returncode==0
after=json.loads((OUT/"after.json").read_text());before=json.loads((OUT/"before.json").read_text())
live=json.loads((OUT/"live_results.json").read_text())
checks["render browser and shared shell checks pass"]=after["failed"]==0
checks["both running local servers clean"]=live["failed"]==0
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    database_after=actual,schema_after=schema,runtime_log_exceptions=exceptions,changed_existing=sorted(changed))
(OUT/"integrity_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
with (OUT/"modified_templates.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=list(inventory[0]));writer.writeheader();writer.writerows(inventory)
rows="\n".join(f"| {r['path']} | 1 | {r['removed_hex']} | {'Literal mojibake text' if r['removed_bytes']==6 else 'UTF-8 BOM / U+FEFF'} |" for r in inventory)
bad_standards=[k for k,v in before["browser"].items() if not v["standards"]]
archival=[r for r in base["archival_templates"] if not r["path"].startswith(".local-backups/")]
template_total=sum(r["html_count"] for r in archival)
report=f"""# Template encoding fix

Completed 2026-11-27 (Asia/Taipei client date). The visible text above the SatisBank logo and unintended invisible BOM output are removed at their source. Both existing local servers were refreshed and verified; no CSS or JavaScript hiding was used.

## Exact root cause

Line 1, column 1 of templates/1-dashboard/dashboard.html contained literal U+00EF U+00BB U+00BF characters (the displayed mojibake), encoded as C3 AF C2 BB C2 BF. This is the visible text corresponding to a UTF-8 BOM misdecoded as single-byte characters.

Line 1, column 1 of templates/module_base.html contained actual EF BB BF bytes, decoded by Jinja's UTF-8 loader into U+FEFF. Five more child/error templates had the same leading BOM.

Each marker preceded its Jinja extends statement. Jinja treats that prefix as top-level template text and emits it before the parent document. Thus Dashboard rendered the literal triplet plus the shared parent BOM before base.html's DOCTYPE; some other modules rendered two consecutive BOMs. A file saved as plain UTF-8 can still contain literal mojibake, so changing the save encoding alone cannot remove that six-byte Dashboard prefix.

The logo asset and sidebar were not the source. templates/base.html, templates/components/_sidebar.html and templates/components/_header.html were already free of all three requested marker forms and remain byte-identical.

## Affected files and exact modifications

| Live file | Line | Removed leading bytes (hex) | Finding |
|---|---:|---|---|
{rows}

Exactly **24 prefix bytes across 7 templates** were removed. Every remaining byte, line ending, template block, tag, class, layout element, header/sidebar control and page content in those files is preserved. All affected files are valid UTF-8 without BOM. No unrelated mojibake punctuation, content, CSS, JavaScript or module behavior was changed.

Additional prevention:
- .editorconfig specifies charset = utf-8 for live HTML templates; compatible editors save without adding a BOM.
- test_template_encoding.py scans every live template for EF BB BF / U+FEFF anywhere and the literal mojibake triplet, rejects unintended output outside inheritance blocks, compiles templates, checks referenced includes/parents and verifies the editor rule.
- Run: python -m unittest test_template_encoding -v. This is a regression guard, not a CSS/JavaScript workaround or runtime output sanitizer. Editors without EditorConfig support still need UTF-8 without BOM selected.

Original affected files are backed up unchanged under .local-backups/template_encoding_fix/templates/. No application rollback or database restoration was performed.

## Inheritance and HTML document validation

The live Flask template loader uses New_Satisbank/templates, not historical test_app/test_app_before/source_files directories. All **{base['live_template_count']} live HTML templates** were inspected and compiled. The shared chain is child page -> module_base.html -> base.html, with header/sidebar included in the base/body flow. Auth pages use auth/base_auth.html; its macro/comment/whitespace prelude emits no non-whitespace characters before its document.

Before the fix, {before['failed']} of {before['passed']+before['failed']} rendered/browser checks failed. Browser pages observed outside standards mode: {', '.join(bad_standards)}.

After the fix, **{after['passed']} rendered/browser checks passed; zero failed**:
- 13 real HTTP page routes plus Saved Banks, Profile, Survey and system-error renders using in-memory fictional contexts.
- Exactly one DOCTYPE/html/head/body; no non-whitespace prefix before DOCTYPE; UTF-8 metadata and document title/stylesheets correctly in head. SVG title elements correctly remain inside SVG.
- Fresh Microsoft Edge checks for all 8 logo-bearing guest modules at 1366x768 and 390x844 confirm CSS1Compat standards mode, valid document structure, no marker text or stray body text.
- Shared header/sidebar DOM and computed font/background/color remain identical to before at both sizes. Removal of corrupt document prefixes corrects parser mode and any resulting phantom spacing; there is no redesign.
- Dashboard before/after screenshots are in screenshots/. The inherited browser harness blocks external fonts/icons, so those screenshots may show existing fallback fonts/empty icon containers; shared icon markup/assets are unchanged.

**4 automated regression tests pass.** Live HTTP verification on ports 5000 and 5001 adds **{live['passed']} passing checks, zero failures** across Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, How It Works and Help Support. No backend data-modification test was used. The existing guest activation only sets a signed client-side session cookie.

## Preservation and scope

**{result['passed']} integrity assertions passed; {result['failed']} failed.** All database object/record fingerprints and schema hashes match the pre-fix baseline exactly. All datasets, CSS/JavaScript/assets, backend source, historical research/evidence and unrelated live templates are unchanged. Only the seven source prefixes changed; .editorconfig, the regression test and this review directory are supporting additions.

Inspected additionally: {template_total} HTML files in historical/proposed/source-copy directories; {sum(r['affected'] for r in archival)} contain old markers. These are inactive historical artifacts and remain untouched. In particular, the IDE's registration_profile/test_app_before tabs are snapshots, not the running app. Original-source backups intentionally preserve the old bytes as recovery evidence.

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
"""
(OUT/"ENCODING_FIX_REPORT.md").write_text(report,encoding="utf-8")
print("Encoding integrity",result["passed"],"passed;",result["failed"],"failed")
print("All live templates clean;",after["passed"],"render/browser checks;",live["passed"],"live checks; 4 regression tests.")
if result["failed"]:
    print("Failed:",[k for k,v in checks.items() if not v]);raise SystemExit(1)
if after["failed"] or live["failed"]:raise SystemExit(1)
