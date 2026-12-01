# Proposed changes requiring approval

Audit date:2026-11-28 (Asia/Taipei). Every proposal below is **Pending User Approval**. None was implemented, deployed, imported or tested with mutations by this audit. Existing notification proposals remain pending; this audit does not authorize their deployment.

These are scoped future options, not instructions to rebuild the system. Documentation-only, source-evidence and real-participant tasks also need separate authorization under the user's final audit restriction. No owners, deadlines, numeric thresholds or new architecture decisions have been approved.


## PC-01 - Verified evidence release and lineage review

Related requirements: D029,D030,D034,D044. Approval status: **Pending User Approval**.

Current problem: Operational/public/map views are empty and no current safety/research facts are eligible; raw licensing/insurance strings and staging counts do not prove release.

Supporting evidence: module_data.satisfaction; sb_public_* counts0; Phase 9A proposed_operational_release.csv; dataset provenance/consent boundaries.

Proposed solution: Collect/review actual current claim-specific and consented research sources; reconcile identifiers/units/conditions/dates; use the existing verification/release workflow only after approval.

Reason: Enable genuine outputs without weakening the existing evidence gates or filling gaps with synthetic values.

Affected files: Existing governance/release scripts only if separately authorized; no UI rebuild assumed.

Affected database: sb_source_evidence and appropriate existing operational/release layers; any research store TBD.

Affected datasets: New approved evidence/manifest versions only; do not overwrite originals or promote quarantined/synthetic observations.

Expected benefit: Populate truthful bank/financial/safety/research outputs.

Potential risks: Stale or mismatched evidence; privacy/consent; accidental release; existing user data must remain intact.

Dependencies: Source access, governance/ethics review, canonical relationships, explicit release authorization.

Estimated complexity: High; no schedule committed.

Testing requirements: Isolated release/expiry/conflict/data-quality tests, genuine-source reconciliation, clear missing values.

Rollback: Hold release and preserve history; approved compensating action only, never blind SQL restore.

## PC-02 - Approved genuine research retrieval contract

Related requirements: D029,D030,D031,D033. Approval status: **Pending User Approval**.

Current problem: The current schema has no eligible genuine research fact feed; module_data.satisfaction returns[] and Analytics survey/review readers report unavailable.

Supporting evidence: module_data.py:satisfaction; analytics_sources.py:survey/reviews; dashboard_data.py:summarize.

Proposed solution: Design a minimum evidence-backed measurement/observation contract, consent/instrument/cohort/scale/N validation and a shared read adapter; propose any schema separately before implementation.

Reason: Existing aggregation/scoring already provides a foundation; creating another engine is unnecessary.

Affected files: module_data.py, analytics_sources.py and approved schema/adapter tests only after design review.

Affected database: TBD genuine-research entities; none are created by this audit.

Affected datasets: Real consented measurements; demo/quarantine remain distinct.

Expected benefit: Connect existing KPI/research/matching contracts to approved genuine evidence.

Potential risks: Research privacy, incompatible samples, unsupported aggregates, false operational eligibility.

Dependencies: PC-01; approved instruments/provenance/consent; current contract agreement.

Estimated complexity: High; no schedule committed.

Testing requirements: Raw-vs-aggregate separation, invalid scale/N/conflict, synthetic exclusion, owner privacy, populated real-data validation.

Rollback: Disable adapter/hold release while retaining authorized evidence and records.

## PC-03 - Existing tested notification table deployment

Related requirements: D036,D045. Approval status: **Pending User Approval**.

Current problem: Notification UI/service/five account hooks exist but no live notifications table; activation remains pending.

Supporting evidence: notification_service.py; notification_routes.py; notification_dropdown/APPROVAL_PROPOSAL.md; live43-object inventory.

Proposed solution: Review the existing one-table proposal, take a fresh protected pre-deployment backup, apply only approved DDL and enable the explicit feature flag after baseline validation.

Reason: Complete approved persistent owner-specific account notifications rather than rebuilding them.

Affected files: Existing notification deployment/configuration assets; no sidebar or engine changes.

Affected database: Proposed notifications table with owner FK/unique/index/read-state checks; absent live.

Affected datasets: None.

Expected benefit: Persist genuine future account-event notices and read state.

Potential risks: Schema/activation failure; missing-table behavior; transaction rollback policy; preserve all existing accounts.

Dependencies: Explicit user schema approval and fresh baseline/backup; prior isolated results reviewed.

Estimated complexity: Medium; no schedule committed.

Testing requirements: Retest schema/owner/CSRF/idempotence/read times and existing account flows in isolation, then authorized deployment checks.

Rollback: Disable flag; application-only restore if needed; table rollback only with separate approval and preserved notification history.

## PC-04 - Reliable recommendation/release event tracking

Related requirements: D036,D042. Approval status: **Pending User Approval**.

Current problem: The two banking notification types have no reliable source adapter or persistent previous eligible-result/release ledger.

Supporting evidence: notification_dropdown/FUTURE_EVENT_TRACKING_PROPOSAL.md; queue_event explicitly rejects these types.

Proposed solution: Agree silent baseline semantics, actual eligible-result/release version provenance, user-interest relevance and event deduplication. Propose/test any needed tracking schema separately.

Reason: A page refresh, CSV edit or import batch is not proof of new user-relevant verified banking information.

Affected files: notification_service.py and future approved source adapters; current engine must remain shared and unchanged.

Affected database: TBD; not included in PC-03 migration.

Affected datasets: Only actual newly eligible/released evidence; no synthetic alerts.

Expected benefit: Produce two accurate future banking-event types without spam or fabricated availability.

Potential risks: False positives, historical backfill, duplicate events and treating result reordering as a new recommendation.

Dependencies: PC-01; explicit tracking design/schema approval and genuine event provenance.

Estimated complexity: High; no schedule committed.

Testing requirements: Silent first baseline, unchanged results, new eligible identities/releases, relevance, expiry, conflict, retry/rollback and duplicates.

Rollback: Disable adapters/hold events, preserve ledger/history; separately approved data/schema rollback.

## PC-05 - Only required missing advanced filters

Related requirements: D035. Approval status: **Pending User Approval**.

Current problem: Existing filters omit general product/rate and match/coverage cutoff facets; sorting does not implement numerical filtering.

Supporting evidence: recommendations_data.parse_filters/apply_filters; Bank Profile, Analytics, Nearby and Bookmarks controls.

Proposed solution: Confirm required screen/facet scope and validation/comparability semantics; extend existing controls/readers only for actual data-supported facets.

Reason: Reuse implemented filtering and eligibility rather than redesigning modules.

Affected files: Relevant existing templates/JS/readers only after approval.

Affected database: No new schema expected for facets over existing fields; confirm contract first.

Affected datasets: No fabricated data; existing eligible data only.

Expected benefit: Close agreed filter gaps with consistent parameter validation and honest unavailable states.

Potential risks: Mixed units/scales, bypassed eligibility, confusing rank order with new score values.

Dependencies: Agreed scope, source relationships, applicable verified data.

Estimated complexity: Medium; no schedule committed.

Testing requirements: Invalid IDs/thresholds/units, missing evidence, combined filters, ownership, accessible controls and preservation.

Rollback: Restore only approved modified application files; no dataset/database rollback merely for UI filters.

## PC-06 - Clarify geographical matching scope before changes

Related requirements: D032. Approval status: **Pending User Approval**.

Current problem: Current matching uses accessibility channels/confirmed branch presence, not profile address, municipality or browser coordinates.

Supporting evidence: criterion_registry/evaluate_criterion; nearby_data.filters; nearby_core.select/distance.

Proposed solution: Obtain a requirement decision: separate Nearby discovery may be the intended location feature. If geographic matching is required, propose consent/privacy, evidence, distances and weighting/coverage behavior before coding.

Reason: Do not silently add a new questionnaire field or assume an address is a location signal.

Affected files: TBD onboarding/model/reader/UI files only if a model change is approved.

Affected database: TBD; no new location storage is presumed.

Affected datasets: Confirmed branch coordinates only; no fabricated user position or automatic address geocoding.

Expected benefit: Resolve D032 ambiguity while retaining current model integrity.

Potential risks: Privacy/consent, changed coverage semantics, unsupported proximity or false travel-distance claims.

Dependencies: Project scope agreement; actual verified coordinates; explicit algorithm/questionnaire approval if needed.

Estimated complexity: TBD; no schedule committed.

Testing requirements: Current-input regression; consent/denial/manual mode; eligible coordinate bounds; explainability and coverage effects.

Rollback: Preserve/reinstate current source/config contracts; remove any approved new input only under an authorized rollback.

## PC-07 - Dataset path and compiled-source reconciliation

Related requirements: D044. Approval status: **Pending User Approval**.

Current problem: Existing ETL expects flat APP/datasets paths while data is nested; no compiled-workbook registry entry or separate integration evidence was found.

Supporting evidence: phase4/scripts/environment.py DATA; current directories; source_files LIKE Compiled returned0.

Proposed solution: Agree authoritative dataset/version roots, compare manifests/hashes and source-to-target mapping. If needed, add an explicit reviewed data-root option and isolated validation before considering a new import.

Reason: Current Phase 4 imports remain proven history; a folder named Updated is not evidence of a new merge.

Affected files: Relevant existing ETL path/configuration documentation/scripts only after approval.

Affected database: None for a path fix; any later approved import affects only agreed registry/staging/control/demo layers.

Affected datasets: Preserve both current copies, originals, quarantine and prior metadata; new source versions require reviewed manifests.

Expected benefit: Restore repeatable safe refresh and establish compiled-source lineage without overwriting live accounts.

Potential risks: Double import, stale manifest, source-private user/saved-item sheets, accidental account replacement.

Dependencies: Current source/manifest/version agreement; explicit import authorization; isolated validation.

Estimated complexity: Medium; no schedule committed.

Testing requirements: Byte/record reconciliation, idempotency/dependency/rollback, excluded personal/demo/quarantine data, no unauthorized operational release.

Rollback: Revert approved path code/config only; preserve user-reorganized files and new legitimate DB records.

## PC-08 - Least-privilege/local security governance

Related requirements: D045. Approval status: **Pending User Approval**.

Current problem: Audit connection has broad privilege types, DB TLS is inactive and encrypt_tables isOFF. No general durable application security log or granular admin workflow was demonstrated.

Supporting evidence: Read-only grants/status metadata; app/auth/account code; Phase 8 security assessment.

Proposed solution: Document the local-only threat boundary; separate application and maintenance privileges; agree recovery/backup custody/audit/role controls. Propose transport/at-rest protections only within a separately approved deployment scope.

Reason: Existing hashes/CSRF/ownership are valuable but are not encryption, a complete role model or security certification.

Affected files: Approved application/config/security documentation; no changes during audit.

Affected database: Privilege changes require approval; audit-log schema TBD if justified.

Affected datasets: None; protect rather than export private records.

Expected benefit: Reduce unnecessary privileges and make governance/recovery responsibilities explicit.

Potential risks: Lockout, insufficient transaction permissions, exposed secrets, retention/privacy and restore failure.

Dependencies: Approved threat model, access/retention policy and recoverable protected backups.

Estimated complexity: Medium-High; no schedule committed.

Testing requirements: Least-privilege positive/negative access tests, session/CSRF/owner regressions, safe error logs, authorized backup restore verification.

Rollback: Controlled prior-permission/config restore with backup custody; no blind account/data restore.

## PC-09 - Separate formal architecture documentation package

Related requirements: D038,D039,D040,D041,D042,D043. Approval status: **Pending User Approval**.

Current problem: Formal stakeholder inventory/Zachman/TOGAF baseline/target are absent; cross-domain roadmap is unapproved and dictionary/ERD is stale.

Supporting evidence: Current audit evidence inventory; Phase 3 dictionary/ERD; later address/comparison evidence; inspected project search.

Proposed solution: After approval, create the formal documents using current source/schema. Review stakeholders and target decisions; update dictionary/ERD without redesigning the live schema.

Reason: Documentation can close many EA gaps while preserving implemented components.

Affected files: Approved future documentation locations only; none of these final artifacts are created now.

Affected database: No DB change for documenting current schema; proposed notifications remain clearly separate.

Affected datasets: No data changes.

Expected benefit: Consistent, reviewable EA evidence and an agreed owned roadmap.

Potential risks: Treating proposals as deployment or inventing stakeholder assignments, dates, cloud/API architecture.

Dependencies: Project owner/stakeholder review; current audit and metadata; separate documentation approval.

Estimated complexity: Medium; no schedule committed.

Testing requirements: Artifact traceability, perspectives/domain coverage, schema/key agreement, consistency and owner acceptance.

Rollback: Version documentation without overwriting prior baselines; no application/database rollback required.

## PC-10 - Actual consented participant usability evaluation

Related requirements: D037. Approval status: **Pending User Approval**.

Current problem: Existing QA/fixtures contain no verified human participant tasks/instrument/results or usability scores.

Supporting evidence: Phase 8 academic guide explicitly says participant ratings were not collected; enhancement reports describe automated tests.

Proposed solution: Approve a participant protocol, agreed usability instrument, representative tasks and consent/privacy handling; conduct the real study and report actual observations/scores/issues.

Reason: Automation cannot supply human usability evidence.

Affected files: Future approved evaluation documents only; no application change presumed.

Affected database: No application DB/schema change presumed.

Affected datasets: New genuine evaluation records in an approved private research location, not invented source data.

Expected benefit: Provide valid usability evidence and actionable user issues.

Potential risks: Consent/privacy, biased recruitment, false scores and mixing banking satisfaction with system usability.

Dependencies: Study approval; stable version/scope; real recruitment and agreed instrument.

Estimated complexity: Medium; no schedule committed.

Testing requirements: Instrument/task review and real data quality/scoring checks; no participant study conducted by this audit.

Rollback: Withdraw/correct evaluation documents per consent/retention policy; preserve original observations lawfully.

## PC-11 - Ranking/uncertainty methodology agreement

Related requirements: D031. Approval status: **Pending User Approval**.

Current problem: Current engineering rules and positive sample checks exist; empirical minimum samples/uncertainty and general service ranking are not established.

Supporting evidence: dashboard_data.summarize; rank_candidates; comparison service mapping; Phase 7 algorithm limitations.

Proposed solution: Document existing three ranking scopes, tie rules and uncertainty caveats; approve an empirical validation policy. Only if required, separately design/test new service ranks or policy changes.

Reason: No arbitrary sample size, confidence boundary, weight or service-count rank should be invented.

Affected files: Methodology docs first; source/config changes TBD and separately approved.

Affected database: TBD only if a later approved evidence contract needs storage.

Affected datasets: Actual empirical evidence if approved, without repurposing private onboarding answers.

Expected benefit: Clear, defensible ranking interpretation without altering current matches during the audit.

Potential risks: Unsupported scientific claims or changes to validated score/coverage behavior.

Dependencies: PC-01/PC-02 and an agreed empirical evaluation scope.

Estimated complexity: TBD; no schedule committed.

Testing requirements: Reproduce current ties/weights first; independently validate any later agreed policy and disclose limits.

Rollback: Retain current engineering config/source; revert any later approved implementation separately.
