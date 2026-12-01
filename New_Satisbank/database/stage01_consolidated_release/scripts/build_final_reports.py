"""Final Stage1 approval request, scope inventory, validation, runbook and pinned packet."""
import collections,csv,json,shutil
from pathlib import Path
from final_release import *

def md(name,value):(ROOT/name).write_text(value.strip()+'\n',encoding='utf-8',newline='\n')
def main():
 m=validate_manifest();tests=read(VALIDATION/'FINAL_RELEASE_TEST_RESULTS.json');counts=read(VALIDATION/'ISOLATED_BEFORE_AFTER_COUNTS.json');selected=read(VALIDATION/'SELECTED_CHECKPOINT.json');baseline=read(APP/selected['baseline_file']);restore=read(VALIDATION/'RESTORE_PROOF.json');files=read(VALIDATION/'FINAL_FILE_PRESERVATION.json')
 if tests['failed'] or not restore['restored_all_objects'] or files['changed_files']:raise RuntimeError('Final validation incomplete')
 if tests['manifest_sha256']!=m['manifest_sha256'] or tests['writer_sha256']!=sha(OUT/'scripts/final_release.py') or tests['support_sha256']!=sha(OUT/'scripts/final_release_support.py'):raise RuntimeError('Tested manifest/writer/helper revision differs')
 excel=json.loads((VALIDATION/'NATIVE_EXCEL_RESULTS.json').read_text('utf-8-sig'))
 if len(excel)!=2 or any(r['Result']!='PASS' or not r['ReadOnly'] or r['SavedByValidation'] for r in excel):raise RuntimeError('Native workbook validation incomplete')
 with (ROOT/'FINAL_RECORD_INVENTORY.csv').open('w',encoding='utf-8',newline='') as f:
  head=['Decision ID','Type','Bank ID','Product ID','Record Name','Official Source','Proposed Changes','Reviewer','Review Date','Valid Until','Node SHA256'];writer=csv.DictWriter(f,fieldnames=head);writer.writeheader()
  for n in m['nodes']:
   p=n['payload'];a=n['approval'];writer.writerow(dict(zip(head,[n['id'],n['kind'],p.get('Bank ID'),p.get('Product ID'),p.get('Official Product Name') or p.get('Canonical Bank Name') or p.get('Product Name') or p.get('Service ID') or p.get('Proposed Classification'),p.get('Official Source URL') or p.get('BSP Registration Evidence URL'),json.dumps(n['changes'],ensure_ascii=False),a['reviewer'],a['review_date'],a['valid_until'],n['sha256']])))
 original_groups=read(OUT/'validation/GROUP_APPROVAL_MEMBERSHIP.json')['groups'];approved_ids={n['id'] for n in m['nodes']}
 groups=[{**g,'count':len(set(g['decision_ids'])&approved_ids),'decision_ids':[id for id in g['decision_ids'] if id in approved_ids],'held_decision_ids':[id for id in g['decision_ids'] if id not in approved_ids]} for g in original_groups]
 assert [g['count'] for g in groups]==[34,34,49,31,5,32,8,4,0]
 write(ROOT/'FINAL_GROUP_MEMBERSHIP.json',{'final_manifest_sha256':m['manifest_sha256'],'groups':groups,'record_specific_approvals_preserved':True,'deployment_approved':False})
 scope='\n'.join(['| Dataset | Current live | Proposed after approval |','|---|---:|---:|']+[f'| {t} | {counts[t]["before"]} | {counts[t]["after"]} |' for t in ['sb_operational_banks','sb_operational_profiles','sb_operational_products','sb_operational_services','sb_operational_rates','sb_operational_fees','sb_source_evidence','sb_source_files']])
 held='\n'.join(f'- **{n["Decision ID"]}**: {n["Reason"]}' for n in m['excluded_supported_records'])
 md('FINAL_RELEASE_APPROVAL_REQUEST.md',f'''
# Stage 1 — Final Controlled Release Approval Request

**Prepared and tested; no live release has been executed. Final deployment and the material corrections below require your explicit approval.**

Reviewer: **Priencethom**. Actual completed review date supplied by the owner: **2026-11-29**.

Original reviewed package: `{m['original_reviewed_package_sha256']}`.

Final proposed release manifest: **`{m['manifest_sha256']}`**.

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

{scope}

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
{held}

The resulting review workbook has **197 conditionally approved scopes and 167 pending/held scopes**. Actual owner decisions are distinct from final deployment authorization. Original proposal columns remain historical; review the **Final Scope** and **Material Corrections** sheets for the actual executable proposal. Exact identities, sources and changes also appear in `FINAL_RECORD_INVENTORY.csv` and the manifest.

## Validation and preservation
**{tests['passed']} final native checks passed; {tests['failed']} failed.** Both review workbooks opened read-only in installed Excel, without checksum changes. The earlier 43-check preparation result remains preserved as history and is superseded for execution by this corrected scope.

A fresh CurrentUser-DPAPI checkpoint was created at **{baseline['captured_utc']}**, restored into a disposable database and matched all **46** schema/data/view fingerprints. All **97** foreign keys passed. Tested maintenance controls acquire both import/release locks before the baseline check and block concurrent account writes using an independent table-read barrier. The prepared live entry also pauses/resumes local Flask processes during authorized maintenance.

The corrected SQL dispatcher completed an isolated release, retrieved the expected data through the existing application service, refused duplicate reimport without an ownership ledger, performed an exact no-op replay with the matching ledger, rejected later edited/dependent-row rollback, and restored every original fingerprint after safe rollback. No unverified fee or incomparable savings/time-deposit value entered the financial matching check.

**All 6,293 pinned prior files**, plus both previously observed external additions, still match their checksums. Live data remains unchanged: 8 users, 2 preferences, 2 saved banks, 1 saved comparison, 49 banks, 17 categories. No application, original dataset, prior phase file or database schema was changed. No Academic Demo Mode or Stage 2 work was activated.

## Requested decision
Approve or withhold **deployment of manifest `{m['manifest_sha256']}`**, including the 49 material corrections described above. This would authorize only its 197 connected decisions and 153 operational records, with the stated holds and validity dates. No final deployment authorization has been prefilled or inferred.

After your explicit approval, the writer must revalidate the pinned inputs and selected restore-tested checkpoint **under both locks and write protection**. Any baseline difference stops deployment; a replacement checkpoint must be restored/tested and its reference presented if the approved packet changes. No permanent database changes are authorized by preparation acceptance alone.
''')
 md('FINAL_RELEASE_VALIDATION_REPORT.md',f'''
# Stage 1 — Final Release Preparation Validation

Status: **{tests['passed']} PASS, {tests['failed']} FAIL**, isolated native database only. Manifest `{m['manifest_sha256']}`.

## Results and evidence
- `validation/FINAL_RELEASE_TEST_RESULTS.json`: individual final checks and actual test timestamp.
- `validation/RESTORE_PROOF.json`, `SELECTED_CHECKPOINT.json` and selected CHECKPOINT JSON: fresh encrypted checkpoint reference and exact 46-object restore proof. Encrypted bytes remain in the private backup directory, not this review package.
- `validation/ISOLATED_BEFORE_AFTER_COUNTS.json`: counts for all 40 tables and six views. These are rehearsed expectations; the current live operational rows are still zero.
- `validation/ISOLATED_FOREIGN_KEYS.json`: all 97 foreign keys, zero orphans.
- `validation/FINAL_LIVE_INTEGRITY.json`: unchanged live fingerprints and FK audit after tests.
- `validation/REHEARSAL_LEDGER_REFERENCE.json`: protected exact operation ledger marked ISOLATED_REHEARSAL. Its metadata cannot be used as live authorization or a live rollback ledger.
- `validation/OWNER_WORKBOOK_VALIDATION.json`: real owner/date, record-specific decisions, 197 conditional approvals, 167 holds/pending, original proposal history retained.
- `validation/NATIVE_EXCEL_RESULTS.json`: both workbooks opened read-only in installed Excel, no save/hash change.
- `validation/FINAL_FILE_PRESERVATION.json` and the two context receipts: 6,293 prior files unchanged; zero prior/application/dataset edits. The separate historical phase3 SQL file was only hashed in the original context, never read into a report or modified.

## Important assertion boundaries
Fresh checkpoint and all data-changing tests used the original DPAPI user context. Excel required the interactive execution context, and 66 previously restricted parser dependency files were hash-checked there. No filesystem ACL or permanent execution-policy setting was changed.

The live deployment entry was **not executed**. Its genuine approval/manifest gates and shared SQL path were validated while actual data mutation remained isolated. No claim of a completed live release or browser redesign is made. Application code is unchanged, so the existing 370-check Phase10A suite was retained rather than regenerated. Existing retrieval and financial exclusion checks were rerun against the curated rehearsal data.

The original proposed package and prior fixture-only 43-check results are retained, not rewritten into genuine approvals. Initial debugging failures (restricted Excel logon/PowerShell policy, product-body line-break selector and mixed integer/string JSON rate-map hashing) were corrected before final validation; no live record was changed by those attempts.

## Before and after
{scope}

Other table counts are unchanged. Forty approved category decisions update typed links in each of sb_stage_products and sb_sp_product_versions (80 fields total), while original JSON/raw/staged financial values and 1,956 existing source-evidence records remain unchanged. Thirty-four canonical statuses and four approved classifications change only in the eventual approved release. Profiles preserve the original regulatory label separately. Medium mappings retain raw product subtypes and eligibility.

## Remaining limits
Nine formerly supported decisions and 158 original unsupported scopes remain excluded. Fees/balances have no operational release. Existing bank-operation evidence establishes scoped national activity, not current Pangasinan branch operation or product availability. The new BSP recheck returned 403; archived official evidence is retained. The five Tonik records cover one time-deposit product and do not establish comparable current savings prices across banks. Other unknown financial values remain unavailable. Source withdrawal or expiry must be respected even inside the owner-approved validity horizon.
''')
 md('ROLLBACK_INSTRUCTIONS.md',f'''
# Stage 1 — Final Controlled Release Rollback

No live Stage1 release currently exists. Exact proposed manifest: `{m['manifest_sha256']}`.

1. Before any deployment, validate `FINAL_DEPLOYMENT_PACKET.json`, the genuine final user approval, selected checkpoint hashes and isolated restore proof. Actual SQL statements and personal records exist only in the CurrentUser-DPAPI checkpoint; never export decrypted contents.
2. A failure before transaction commit rolls back all mutations. The live writer seals a PREPARED ownership ledger before commit, then a separate COMMITTED ledger after commit. A failure while sealing the PREPARED ledger aborts the transaction. A process interruption after commit but before the COMMITTED reference must be reconciled against the protected PREPARED ledger and actual owned row after-images; do not run a blind second import.
3. After commit, request an actual rollback authorization referencing the same manifest and pinned packet, with `action: ROLLBACK`. Use a **LIVE_RELEASE** protected ledger. A rehearsal ledger is refused. Run the prepared writer's rollback action under the same process pause, both advisory locks and independent read barrier.
4. Compare all owned rows with their last after-images. Refuse rollback if an owned row has changed or later legitimate dependent records exist. Never delete later records to force rollback. Reverse only recorded operations, restoring exact preimages and deleting only owned inserts. The same reverse dispatcher was tested against later edits/dependencies and exact full rollback.
5. Validate every FK and protected original record after rollback. Later unrelated accounts/preferences/saves must remain. Preserve checkpoints and both release/rollback history; do not reset auto-increment sequences or rewrite original Phase9 audit ledgers.

Command shape after explicit rollback authorization:
```
python -B database/stage01_consolidated_release/scripts/final_release.py rollback --packet <pinned-packet.json> --approval <actual-rollback-approval.json> --ledger-reference <protected-live-ledger-reference.json>
```

Rollback can remain available after operational validity expires: it validates the original review package at its actual review date rather than treating expired data as newly releasable. Release after expiry remains prohibited.

Category links originally owned by Phase9 now receive explicitly approved Stage1 corrections. A subsequent Phase9 staging rollback may correctly refuse those changes/dependencies; safely undo Stage1 first. A full old checkpoint restore would erase legitimate later additions and is a separate recovery decision requiring explicit approval. Never automatically replace the live database with an old snapshot.
''')
 md('LIVE_RELEASE_RUNBOOK.md',f'''
# Stage 1 — Prepared Live Release Runbook

**Do not run deployment until explicit final approval of `{m['manifest_sha256']}` and its material corrections.** No new table, DDL, application code or demo setting is proposed.

Current selected checkpoint: `{selected['baseline_file']}`. Protected backup SHA256: `{baseline['checkpoint']['sha256']}`. Native restore proof: `validation/RESTORE_PROOF.json`.

1. Obtain genuine user deployment approval of the exact final manifest and material corrections. Record an actual approval date and the actual user-message reference. Do not reuse isolated metadata, blank approval templates, agent identities or preparation acceptance.
2. Bind that authorization to the file SHA256 of `FINAL_DEPLOYMENT_PACKET.json`. Fill a separate actual authorization file only after receiving the decision; the included template remains false/null.
3. Run the writer in the original Windows DPAPI user context. It validates original accepted proposal/input/source hashes, corrected node hashes and genuine owner review metadata with `test=False`. Operational date/validity gates apply. The packet pins all release helpers, selected checkpoint/restore proof, workbook, evidence and final test outputs.
4. The live entry verifies protected checkpoint bytes/restoration proof, pauses only matching local Flask application processes, acquires **satisbank_sp9_import** then **satisbank_stage1_release**, and holds an independent READ barrier over all unrelated base tables including all account tables.
5. Only after those controls are active does it verify the final live 46-object baseline, then recheck it at the dispatcher boundary. Any difference stops without DML. Preserve legitimate additions; if a new checkpoint is needed, create/restore-test it and update the bound packet rather than bypassing the mismatch.
6. Execute the approved graph in one transaction, create only scoped genuine VERIFIED evidence for its 153 operational records, keep existing publication evidence unchanged, verify exact owned-row delta/all FKs/class consistency/counts, seal a protected precommit ledger, and commit. Live summaries are generated freshly with LIVE_RELEASE scope; rehearsal rows are never copied to live.
7. Seal the committed ledger reference and retain validation/counts. Resume application processes and release the independent barrier/locks in finally blocks. Source-file additions are 55 in the tested unchanged baseline; source-evidence additions are 153. No fee release is included.
8. Repeating against the old checkpoint safely stops on changed baseline. A matching prior ledger allows an exact no-op replay at the dispatcher level; no ledger-less duplicate import is allowed. Reconcile interruptions using protected owned-row after-images, never by deleting later data.

Command shape, **only after actual approval**:
```
python -B database/stage01_consolidated_release/scripts/final_release.py deploy --packet database/stage01_consolidated_release/final_review/FINAL_DEPLOYMENT_PACKET.json --approval <actual-user-deployment-approval.json>
```

Local verification without writes:
```
python -B database/stage01_consolidated_release/scripts/final_release.py validate
```

The review workbook contains original proposal history plus the corrected Final Scope. G1–G4 end 2026-12-29; Tonik G5 ends 2026-12-06. All 49 canonical bank IDs/17 categories remain. Maya date/rate, all unsupported fees, PSBank category proposal and unsupported records stay pending. Stop after Stage1; do not activate Academic Demo Mode or start Stage2.
''')
 # Preserve the original Stage1 documents before replacing their outdated blank-review status with pointers.
 history=ROOT/'prior_checkpoint';history.mkdir(exist_ok=True)
 for name in ['STAGE_01_RELEASE_PLAN.md','STAGE_01_VALIDATION_REPORT.md','ROLLBACK_INSTRUCTIONS.md']:
  old=OUT/name
  if not (history/name).exists():shutil.copy2(old,history/name)
  target={'STAGE_01_RELEASE_PLAN.md':'FINAL_RELEASE_APPROVAL_REQUEST.md','STAGE_01_VALIDATION_REPORT.md':'FINAL_RELEASE_VALIDATION_REPORT.md','ROLLBACK_INSTRUCTIONS.md':'ROLLBACK_INSTRUCTIONS.md'}[name]
  old.write_text('# Stage 1 — Current Final Review\n\nOwner review decisions and the actual review date (Priencethom, 2026-11-29) are now recorded. Final deployment is not authorized.\n\nSee [the current final document](final_review/'+target+'). The original preparation report remains preserved in final_review/prior_checkpoint/.\n\nFinal proposed manifest: `'+m['manifest_sha256']+'`.\n',encoding='utf-8',newline='\n')
 write(OUT/'validation/ACTUAL_REVIEW_STATUS.json',{'genuine_conditional_scope_approvals':197,'actual_reviewer':'Priencethom','actual_review_date':'2026-11-29','pending_or_held_scopes':167,'final_manifest_sha256':m['manifest_sha256'],'final_deployment_permission':False,'live_release_executed':False,'current_report':'final_review/FINAL_RELEASE_APPROVAL_REQUEST.md'})
 (OUT/'README.md').write_text('# Stage 1 — Current Final Review\n\nPriencethom’s actual review date is 2026-11-29. The corrected release remains unexecuted.\n\nReview [the exact release request](final_review/FINAL_RELEASE_APPROVAL_REQUEST.md) and [the consolidated workbook](CONSOLIDATED_APPROVAL_REVIEW.xlsx), especially Final Scope and Material Corrections.\n\nThe final manifest is `'+m['manifest_sha256']+'`: 34 banks, 34 profiles, 49 products, 31 services, five Tonik rates; 40 category mappings and four classification corrections. All original unsupported scopes plus nine new holds remain pending.\n\nUse scripts/final_release.py for the prepared genuine-review writer; scripts/controlled_release.py and its original test harness remain the earlier isolated-only preparation checkpoint. Final testing is scripts/test_final_release.py.\n\nNo live deployment, schema change, Academic Demo Mode or Stage2 activation has occurred.\n',encoding='utf-8',newline='\n')
 # Pinned deployment inputs; no secret-bearing file is copied into the review directory.
 pins={}
 paths=[MANIFEST,ROOT/'OWNER_DECISIONS.json',ROOT/'FINAL_CONSOLIDATED_APPROVAL_REVIEW.xlsx',OUT/'CONSOLIDATED_APPROVAL_REVIEW.xlsx',APP/selected['baseline_file'],VALIDATION/'RESTORE_PROOF.json',VALIDATION/'FINAL_RELEASE_TEST_RESULTS.json',VALIDATION/'OWNER_WORKBOOK_VALIDATION.json',VALIDATION/'NATIVE_EXCEL_RESULTS.json',ROOT/'FINAL_RELEASE_APPROVAL_REQUEST.md',ROOT/'FINAL_RELEASE_VALIDATION_REPORT.md',ROOT/'ROLLBACK_INSTRUCTIONS.md',ROOT/'LIVE_RELEASE_RUNBOOK.md',ROOT/'FINAL_RECORD_INVENTORY.csv',OUT/'PROPOSED_RELEASE_MANIFEST.json',OUT/'validation/REVIEW_RECORDS.json',APP/'database/services_products_phase09/scripts/common.py',APP/'database/services_products_phase09/scripts/deployment_support.py',APP/'database/services_products_phase09/scripts/import_services_products.py']
 paths.extend((OUT/'scripts').glob('*.py'))
 paths.extend(APP/name for name in ['app.py','auth.py','onboarding.py','module_data.py','modules.py','recommendation_engine.py','recommendation_config.py','requirements.txt'] if (APP/name).is_file())
 original=prior.package()
 paths.extend(APP/f for f in original['source_inputs'])
 for n in m['nodes']:paths.extend(APP/f for f in n['sources'])
 for path in paths:pins[path.relative_to(APP).as_posix()]=sha(path)
 packet={'purpose':'Final controlled Stage1 deployment only after actual user approval','manifest_sha256':m['manifest_sha256'],'original_package_sha256':m['original_reviewed_package_sha256'],'checkpoint_file':selected['baseline_file'],'restore_proof_file':(VALIDATION/'RESTORE_PROOF.json').relative_to(APP).as_posix(),'artifact_pins':dict(sorted(pins.items())),'expected_counts':EXPECTED,'final_deployment_authorization_present':False,'schema_changes':False,'academic_demo_mode':False,'stage2':False}
 write(ROOT/'FINAL_DEPLOYMENT_PACKET.json',packet)
 write(ROOT/'DEPLOYMENT_APPROVAL_TEMPLATE.json',{'explicit_deployment_authorization':False,'action':'DEPLOY','origin':None,'reviewer':None,'actual_approval_date':None,'actual_user_approval_reference':None,'manifest_sha256':m['manifest_sha256'],'approval_packet_sha256':sha(ROOT/'FINAL_DEPLOYMENT_PACKET.json'),'instruction':'Template is not authorization. Populate a separate actual approval only after an explicit genuine user deployment decision; do not invent metadata.'})
 inventory={f.relative_to(ROOT).as_posix():sha(f) for f in ROOT.rglob('*') if f.is_file() and f.name!='FINAL_ARTIFACT_CHECKSUMS.json'}
 write(ROOT/'FINAL_ARTIFACT_CHECKSUMS.json',{'manifest_sha256':m['manifest_sha256'],'approval_packet_file_sha256':sha(ROOT/'FINAL_DEPLOYMENT_PACKET.json'),'files':inventory,'protected_backup_bytes_included':False})
 print(json.dumps({'Manifest':m['manifest_sha256'],'PinnedDeploymentFiles':len(pins),'ReviewFiles':len(inventory),'TestsPassed':tests['passed'],'LiveWrites':False,'FinalApprovalNeeded':True}))
if __name__=='__main__':main()
