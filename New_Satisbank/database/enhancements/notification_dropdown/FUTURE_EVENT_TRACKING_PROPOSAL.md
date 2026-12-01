# Pending source tracking for the two banking alerts

Neither generator is connected, and queue_event explicitly rejects these types. Static type/message/icon definitions are not notification records. No source score, bank data or release status is altered.

New Bank Recommendations needs a trustworthy persisted per-user previous eligible-bank set plus algorithm/config/input revision provenance. A future approved adapter should establish a silent initial baseline, call the unchanged engine, compare genuinely new eligible bank identities (not mere reordered scores/page filters), suppress empty/unsupported/incomplete retrieval and deduplicate a committed event/version. Existing user preference updated_at alone cannot prove that previously unavailable bank evidence became eligible, and treating every page result as new would spam users.

Banking Information Updated needs a stable operational-release event/version carrying evidence scope/effective dates and bank/service identities. A future adapter must require actual approved/current release evidence and intersect banks/services with the user's saved interests, then deduplicate the release/user key. Staging, quarantine, synthetic demos, CSV edits and import batches are insufficient. An expired fact disappearing is not a new verified release.

A lightweight future design could add explicit baseline/release-ledger persistence, or consume an existing authoritative ledger if one is later introduced. That schema/design is not included in the current single-table migration and must be separately proposed, isolated-tested and approved before live use. No background-worker/service is currently needed. Actual eligible releases are still absent, so end-to-end genuine-alert availability cannot currently be demonstrated.

This proposal documents the boundary; it does not claim those features are complete or ask permission to run an untested extra migration.
