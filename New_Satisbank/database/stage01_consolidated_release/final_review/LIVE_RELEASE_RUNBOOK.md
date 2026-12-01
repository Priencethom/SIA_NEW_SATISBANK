# Stage 1 — Prepared Live Release Runbook

**Do not run deployment until explicit final approval of `7f17a9b8d0018b473e1aac1f59343019a0fbe708df2539a1738501c509df4381` and its material corrections.** No new table, DDL, application code or demo setting is proposed.

Current selected checkpoint: `database/stage01_consolidated_release/final_review/validation/CHECKPOINT_20261129T142328Z_e26aa947.json`. Protected backup SHA256: `9598fae3450f3bc498284e73c146159c9d85dfd910ae026a55e6f0d34884c405`. Native restore proof: `validation/RESTORE_PROOF.json`.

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
