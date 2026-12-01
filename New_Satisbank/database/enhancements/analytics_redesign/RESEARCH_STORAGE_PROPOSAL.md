# Genuine research storage proposal — NOT DEPLOYED

Status: logical design for separate review. No migration or schema change was executed. The current Analytics implementation remains useful with honest unavailable states and explicit existing demo mode.

Current limitation: the project has approved canonical catalogs, evidence metadata, aggregate eligibility helpers and synthetic collections, but no approved genuine raw survey/app-review observation store. Those raw structures are needed for genuine respondent N, median, SD, distribution, service usage/preferences and review sentiment.

Proposed logical entities, names to be agreed before any DDL:

| Entity | Minimum purpose and fields |
|---|---|
| Research source/release | Source ID, survey/review type, provenance URL, instrument/version, population, collection period, permitted use/consent, evidence link, verified release state and release history |
| De-identified survey response | Stable source/respondent pseudonymous key, canonical bank FK, approved Existing/Prospective/Unknown mapping, observation date, response eligibility; no account or address linkage |
| Response metric | Response FK, one of five explicit metric keys, bounded value, actual scale and comparable instrument/cohort/period; overall remains explicit |
| Response/service relationship | Response FK, canonical service FK, used/preferred relationship, optional actual service rating with context; unique respondent/service/relationship |
| De-identified app review | Source/review key, canonical bank FK, documented app/platform, collection date, bounded stars and scale, allowed provenance; no unnecessary reviewer handle/name |
| Approved sentiment result | Review FK, documented existing method/version and approval, Positive/Neutral/Negative or Unclassified, verification reference; no auto-training or star-derived label |

Require canonical foreign keys, uniqueness for source/respondent and source/review identities, metric/service relationship uniqueness, bounded numeric/date validation, indexed bank/source/date/service filters and explicit release/consent checks. Missing responses must be representable as missing, never forced to zero. Multi-bank respondent observations need a reviewed separate observation key and a defensible distinct-person counting rule before extending the current one-bank response contract.

Reviewers must approve the research instrument, lawful collection/consent handling (including public-review collection basis), de-identification, duplicate/version policy, permissible comparisons and source eligibility mapping. The current future adapter's CONSENTED marker represents reviewed use eligibility; it is not a claim that every app-store author has provided fresh direct consent. Reconcile that contract with the approved collection protocol before connecting real data.

Evidence scope OTHER is the only suitable existing generic scope, and must be combined with an explicit approved research release. Merely adding a table or possessing historical/staged data must never release it. If dedicated evidence enums, tables or schema changes are needed, request explicit approval with proposed SQL, isolated tests, a fresh protected backup, integrity baseline and rollback before deployment.

Do not link private onboarding answers as research. Do not ingest restricted_review datasets automatically. Do not load demo rows into genuine tables. No live backfill, data promotion, new categories or sentiment training is authorized by this proposal.
