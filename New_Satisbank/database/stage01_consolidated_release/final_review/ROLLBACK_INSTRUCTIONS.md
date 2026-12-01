# Stage 1 — Final Controlled Release Rollback

No live Stage1 release currently exists. Exact proposed manifest: `7f17a9b8d0018b473e1aac1f59343019a0fbe708df2539a1738501c509df4381`.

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
