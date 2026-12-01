# SatisBank 2.0 — CS-09 validation and provisional release report

**Release:** SATISBANK-CS09-PROVISIONAL-DEMO-v1 | **Date:** November 29, 2026

**Decision: provisional offline academic demonstration package approved for inspection only. Database integration, verified research publication, and operational recommendation scoring are NOT authorized.**

## Consolidation and provenance

Reopened the original dataset archive and CS-01, CS-02, CS-04, CS-05, CS-06, CS-07 and CS-08 packages. All eight ZIPs were CRC-tested and copied byte-for-byte into `archive/`. Each selected working phase file was compared with its source ZIP entry. The current data layer uses the CS-08 snapshots, including the CS-06 official statistics and corrected CS-08 ranking and service summaries. The original Excel files remain inside the preserved original archive; no workbook was edited or recalculated in Excel during CS-09. No local application or database was accessed.

The original 21 required CSVs plus the CS-08 verified-ranking template remain represented: 20 working CSVs under `datasets/` and two prior provenance/validation CSVs moved to `historical/CS02_metadata/`. Those two are intentionally not current validation or provenance evidence. The new integration manifest is the authoritative current CSV inventory. The 20 working CSVs contain 4,439 rows including derived views and audit records; this is NOT a count of unique people. The 63 listed CSVs include working, analytical, collection, source and historical data; generated manifest, dictionary and validation/control outputs are not self-listed in the integration manifest but are included in the file manifest. The dictionary covers 1,057 listed field occurrences (not necessarily unique field names); inherited definitions are identified, and header-only fallback descriptions are not approved database types. The unified source registry includes 27 entries (9 official secondary, 11 review-source, 7 sentiment-source records), with namespace-qualified IDs; original source IDs and registries are unchanged.

## Current evidence inventory

| Evidence layer | Records | Allowed use |
|---|---:|---|
| Synthetic survey responses | 500 (350 existing, 150 prospective) | Offline demonstration |
| Synthetic reviews | 392 | Offline demonstration |
| Quarantined legacy survey responses | 150 | Restricted audit only |
| Quarantined legacy reviews | 130 | Restricted audit only |
| Public review references | 15 (13 provisionally in scope) | Reference only; no text ingestion |
| Official secondary observations | 81 | Contextual analytics only |
| Authenticated survey responses | 0 | Empty template |
| Authenticated reviews | 0 | Empty template |
| Verified bank rankings | 0 | Empty template |

Provisional reference snapshots contain 49 bank identities, 15 service categories and 48 observed locality names. They are derived from the existing CS-08 and CS-04 data, not a new canonical master or verified operating-status registry. Canonical IDs remain blank pending CS-03. Review categories and banking-service taxonomy are distinct; no guessed crosswalks were created.

## Independent validation performed

**230 passed, 0 failed, 8 blocked** (including archive checks and per-file structure/source checks). The complete log lists each check and its result. No claim is made that those checks establish research validity or database compatibility. Additional final ZIP and file manifest checks are recorded in the separate package integrity report.

- All 500 synthetic respondent IDs reconcile with the metric table and the existing/prospective subsets. Preferences and dimension projections reconcile with parent records. Bank ID/name/classification and preferred-bank references agree internally; selected banking services match the provisional list or explicit no-account sentinel.
- Independently recalculated 3,000 respondent-level score/eligibility values using CS08-v1. 345 respondents are core-eligible; 247 have applicable digital scores. Recomputed 49 demo bank summaries (counts, five means and denominators) and exact shared ranks; 34 qualify for demo ranking and 15 do not. SB-007 remains 33/9 (3.6667); SB-024 remains 4.0000. No verified ranks are generated.
- Bank and service summary counts reconcile with survey and designed review labels; review categories remain separate from service-user summaries. Overall cohort means and distribution denominator totals reconcile. Exclusion, threshold and respondent audit rows reconcile.
- 81 official observations link to the CS-06 source IDs and URLs. Both source conflict records remain open. CS-06 publication verification is inherited, not a fresh verification of external publications in this phase.
- CS-04 draft question/capture crosswalk and empty collection/consent templates reconcile. CS-05 reference counts and source IDs reconcile, and no full public review text is present. CS-07 synthetic text inputs and holdout partition link back to original synthetic records; no model is promoted or trained here. The experimental executable and model binary remain in the archived CS-07 package only.

## Integration manifest and mandatory safeguards

All manifest records explicitly set `database_import_authorized=0`, `operational_recommendation_eligible=0` and `target_table=UNASSIGNED_PENDING_CS10`. The manifest identifies two independent demo fact candidates (survey responses and synthetic reviews); derived projections/summaries are views or separate analytical material, not additional respondent or review facts. Secondary statistics are context-only candidates; quarantined records, empty templates, historical files and external review references must not be imported as verified evidence. Do not extract archived copies into the working import directory. For demo summaries containing both origins, filter explicitly by `data_origin=SYNTHETIC_DEMO`; verified rows are no-evidence placeholders, not observations. Keep blank scores null and never convert them into zero. Service-use summaries describe overall bank satisfaction among users, not specific service quality or verified availability.

The gate is a release instruction and machine-readable manifest field, not a deployed database access control. Codex must enforce it and avoid all database writes until separately approved. No table assignments, migrations or live imports have been performed.

## Unresolved dependencies

| Phase | Status / required action |
|---|---|
| CS-03 | Deferred; read-only canonical export, crosswalk and conflict resolution needed. |
| CS-04 | Draft only; adviser approval, pilot, authentic survey collection and validation needed. |
| CS-05 | Source discovery only; authorized traceable review text and authentication needed. |
| CS-06 | Core complete; recent provincial/municipal statistics and two source discrepancies open. |
| CS-07 | Partial; FiReCS download and real-data evaluation pending; original executable baseline unavailable. |
| CS-08 | Demo scoring complete; verified ranking methodology and threshold need approval and authentic data. |
| CS-09 | Provisional package complete; final verified research release not authorized. |
| CS-10 | Not authorized; canonical alignment, schema review, isolated trial, regression and rollback testing required. |

The unresolved-requirements CSV tracks these blockers. The 30-response proposed verified threshold is not approved or proof of representativeness. CS-09 uses prior source assessments and does not verify real customer authorship, consent, external licenses anew, current bank operations, or provincial representativeness.

## Decisions made during packaging

Kept all selected current CSVs unchanged; moved stale metadata out of the active layer; generated only provisional reference snapshots and release-control metadata. Archived all prior ZIPs even though they contain nested duplicates, to preserve exact audit history. The working layer avoids duplicating complete primary datasets apart from intentionally retained analytical projections, which are explicitly classified. No original datasets, Flask application, MariaDB records or recommendation rules were changed. Next action: complete CS-03A/B and revalidate before considering a separately authorized CS-10 demo integration; authentic research remains separately gated.
