# D029-D045 gap analysis

Audit date:2026-11-28 (Asia/Taipei). Audit-level proposals only; no task below was executed. Current foundations should be reused. Gaps in formal documentation, eligible evidence and evaluation are not justification to rebuild implemented modules.

## G029 - D029 Dashboard KPI definitions

Category: Missing verified banking data; missing shared research adapter. Priority:P1.

Current: Five research KPI aggregators, top-bank ranks and cross-dimension insights exist. Dashboard uses sample-weighted means and refuses incompatible cohorts; the live measurement reader returns no research facts.

Expected: Formula, scale, denominator, missing data rules.

Missing: No approved genuine measurement store/reader, eligible bank evidence or live KPI observations. Current formula contracts exist; populated live KPI validity is unverified.

Why/dependencies: Research provenance/consent/scope and current operation evidence; retrieval adapter/schema may need approval.

Recommended action: Reuse summarize; approve genuine research collection/release and a compatible retrieval contract; document each observed scale and N.

Application modification: To Be Determined. Database: TBD after source/contract review. Dataset: New approved genuine research; do not reuse demo/quarantine. Documentation alone sufficient: No: genuine evidence and possibly adapter work.

Evidence: E001;E002;E003;E042;E043;E097 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G030 - D030 Bank comparison

Category: Missing verified banking data; missing validation evidence. Priority:P1.

Current: Distinct two/three selections, side-by-side research, categories, financial comparability groups, preference flags and persistent saved comparisons are implemented.

Expected: 2–3 bank comparisons with matched metrics.

Missing: Eligible operating banks, measured research and comparable current product/rate/fee disclosures are absent. Service-specific rank is separately incomplete under D031.

Why/dependencies: All public financial views are empty; invalid/missing terms stay unavailable.

Recommended action: Retain comparison logic; validate with authorized genuine eligible sources after their release; keep facts and personal flags distinct.

Application modification: To Be Determined. Database: TBD shared research adapter only. Dataset: New eligible current financial/research evidence. Documentation alone sufficient: No: populated genuine-data validation required.

Evidence: E004;E005;E006;E007;E008;E044;E045;E098 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G031 - D031 Ranking methodology

Category: Methodology/empirical-validation gap; missing functionality. Priority:P1.

Current: Satisfaction competition ranks, deterministic content-match ranks, tie-breaks, missing-evidence gates and financial normalization are defined. Comparison flags use separate 75/60 presentation bands.

Expected: Weighting, sample thresholds, ties, uncertainty.

Missing: No approved general service-ranking method; no empirically justified research minimum N, uncertainty interval or empirical threshold validation. Positive sample N is only an input-validity gate.

Why/dependencies: Eligible research is absent; methodology and empirical validation need approval. Coverage70 is not a sample threshold.

Recommended action: Document the three ranking scopes and existing limitations; agree an empirical validation plan before any policy/code change.

Application modification: To Be Determined. Database: No immediate change; any new persistence TBD. Dataset: Empirical study/relevance evidence if approved. Documentation alone sufficient: No: methodology agreement and evidence precede any model change.

Evidence: E009;E010;E011;E046;E047;E099 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G032 - D032 Recommendation inputs

Category: Location-scope/integration gap. Priority:P2.

Current: Eight validated onboarding fields use canonical bank/service IDs, 1–5 importance, JSON version/legacy compatibility and owner-scoped storage. Access means preferred channel.

Expected: Onboarding preferences, priority factors, location.

Missing: Coordinates/municipality are not matching inputs. Profile address is not used for geographic matching; GPS/locality belong to Nearby Banks.

Why/dependencies: Clarify whether the original location requirement means matching or separate discovery; no new input/weight can be inferred.

Recommended action: Preserve eight questions; obtain location-scope agreement. Only if geographic matching is required, propose consent/evidence and model changes separately.

Application modification: To Be Determined. Database: TBD only if approved matching-input persistence is needed. Dataset: Confirmed coordinate evidence if geographic matching is approved. Documentation alone sufficient: TBD: clarify the original location scope first.

Evidence: E012;E013;E014;E015;E016;E048;E100 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## D033 - Recommendation logic

No core approved-logic gap found. Current code and Phase 8 final source hashes support completion. Genuine source availability remains a secondary cross-cutting blocker under G029/G030. Preserve the existing implementation.

## G034 - D034 Bank safety insights

Category: Missing verified banking data; claim-specific coverage. Priority:P1.

Current: Bank Profile safety section only exposes released in-date operation/classification evidence and source links, with explicit caution that operation does not prove safety. Legacy hardcoded safety data is not imported by active modules.

Expected: Clear evidence and source for each safety claim.

Missing: No eligible current operation rows; no independently sourced current insurance/advisory safety claims. Wider claim-specific adapters would need review.

Why/dependencies: Collected licensing/insurance strings and Phase 9A research are not approved operational safety evidence.

Recommended action: Review current official claim-specific evidence under a separately approved verification task; keep unsupported safety scores withheld.

Application modification: To Be Determined. Database: TBD for any additional claim-specific retrieval contract. Dataset: New current official claim evidence; no automatic promotion. Documentation alone sufficient: No: verified source/claim evidence required.

Evidence: E023;E052;E053;E054;E055;E102 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G035 - D035 Advanced filters

Category: Missing system functionality. Priority:P2.

Current: Bank directory classification/name; Comparison bank/service; Analytics bank/service/respondent/source/year; Recommendations name/bank/service/min-rating and display sorting; Nearby locality/distance/name; Bookmarks saved-name filters exist.

Expected: Bank type, location, service, rate, satisfaction.

Missing: No general financial-product or numeric interest-rate filter, recommendation location facet, Match Score/Evidence Coverage cutoff facets, or unified advanced filter set. Sorting is not numeric threshold filtering.

Why/dependencies: Rating/distance controls are evidence/position gated; current research/confirmed maps are empty.

Recommended action: Document screen-specific scope; approve only required missing filters after data relationships and validation contracts are agreed.

Application modification: Yes. Database: Not expected for facets over existing views; confirm scope. Dataset: No dataset changes merely to add controls. Documentation alone sufficient: No: scoped source/UI work needs approval.

Evidence: E024;E025;E026;E027;E028;E056;E057;E058;E059;E060;E103 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G036 - D036 User accounts & saved items

Category: Pending approval; unfinished persistent notifications. Priority:P1.

Current: Accounts, address/Profile/password, guest/session/onboarding guards and persistent owner-scoped bank/comparison saves/removals are implemented. Notification UI/service and five account-event hooks passed isolated tests.

Expected: Guest/registered, saved banks/comparisons, notification rules.

Missing: No live notifications table; live persistence/activation awaits explicit approval. Two banking-event types lack reliable event tracking. Recovery remains demo-only.

Why/dependencies: Pending notification schema approval; no production recovery service; no safe evidence-event baseline.

Recommended action: Review the existing tested notification proposal as a separate task; preserve accounts and existing saved data; assess the two event adapters separately.

Application modification: Yes. Database: Yes: existing proposed notifications table; tracking separately TBD. Dataset: No banking-data changes. Documentation alone sufficient: No: approved deployment/activation required.

Evidence: E029;E030;E031;E032;E033;E034;E035;E061;E062;E063;E104 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G037 - D037 Usability evaluation

Category: Missing actual human usability evaluation. Priority:P1.

Current: Functional task plans, defect registers, automated/browser/security/performance results and demonstration guides exist.

Expected: Tasks, usability instrument, test results, issues.

Missing: No verified human-participant protocol/instrument, real respondent consent/task observations, completed usability questionnaires, usability scores or participant findings.

Why/dependencies: Automated fixtures and unverified banking-satisfaction records are not human usability evidence.

Recommended action: Approve a separate real-participant usability study and instrument; collect genuine observations and report actual issues without fabricating scores.

Application modification: No. Database: No application DB change required by this audit proposal. Dataset: Real consented evaluation records in an approved research location. Documentation alone sufficient: No: actual participant activity cannot be documented into existence.

Evidence: E064;E065;E066;E067;E105 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G038 - D038 Stakeholder and process inventory

Category: Missing enterprise architecture documentation. Priority:P1.

Current: Existing/prospective users and operator/developer workflows are evident in source; external banks, branches and official data sources are documented.

Expected: Customers, management, service, branches, IT; workflows.

Missing: No formal consolidated stakeholder/process inventory or responsibility/ownership agreement was found.

Why/dependencies: External bank management/service/branch staff are stakeholders, not implemented application actors. Admin enum alone is not an admin workflow.

Recommended action: Approve a formal inventory reusing observed registration, discovery, matching, saved-item and governed data processes; assign roles through stakeholder review.

Application modification: No. Database: No. Dataset: No. Documentation alone sufficient: Yes: inventory and stakeholder review.

Evidence: E036;E037;E068;E069;E106;E107 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G039 - D039 Zachman matrix

Category: Missing enterprise architecture documentation. Priority:P1.

Current: Data/entities, workflows, local deployment, actors, event timing and academic objectives supply supporting evidence.

Expected: What/How/Where/Who/When/Why across perspectives.

Missing: No formal Zachman matrix was found in local text/documents/workbooks inspected.

Why/dependencies: Original framework deliverable and perspective validation are absent; external submissions were not provided.

Recommended action: Approve preparation of a matrix grounded in current evidence, with each perspective reviewed. Do not implement a matrix or final framework artifact during this audit.

Application modification: No. Database: No. Dataset: No. Documentation alone sufficient: Yes: separate approved final matrix task.

Evidence: E070;E071;E108;E109 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G040 - D040 TOGAF baseline architecture

Category: Missing enterprise architecture documentation. Priority:P1.

Current: Current local Flask/MariaDB architecture, schema, ETL, guarded user workflows and external map/icon dependencies are evidenced across phase reports and source.

Expected: Current business/data/application/technology state.

Missing: No consolidated formal TOGAF baseline covering all four requested domains and reconciled current schema/source state was found.

Why/dependencies: Scattered historical documents describe earlier counts, pre-Leaflet maps and pre-enhancement modules.

Recommended action: Approve a baseline documentation task using this audit's current-state references; retain historical baselines as history.

Application modification: No. Database: No. Dataset: No. Documentation alone sufficient: Yes: separate approved baseline task.

Evidence: E038;E072;E073;E074;E110;E111 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G041 - D041 TOGAF target architecture

Category: Missing enterprise architecture documentation/approved target decisions. Priority:P2.

Current: Existing phase plans, evidence gates, local-only constraints and pending notification/research proposals provide candidate target inputs.

Expected: Target components, integrations, security and deployment.

Missing: No formal approved four-domain TOGAF target, target security/governance decisions or acceptance criteria was found.

Why/dependencies: Proposals are not deployed capabilities or approved target decisions; no cloud/microservice/bank API scope was established.

Recommended action: Approve target documentation and stakeholder decisions; keep target within the stated local academic scope unless separately authorized.

Application modification: No. Database: No for documenting target; future implementation TBD. Dataset: No. Documentation alone sufficient: Yes for documentation, plus stakeholder target decisions.

Evidence: E075;E076;E077;E112;E113 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G042 - D042 Gap analysis & roadmap

Category: Missing consolidated approved roadmap/ownership. Priority:P1.

Current: Phase limitations, Phase 9 verification plan and pending proposals document many gaps. This audit adds an evidence-linked proposed roadmap only.

Expected: Gaps, priorities, owners, milestones and dependencies.

Missing: No consolidated approved cross-domain roadmap with accountable owners, validated milestones, dependencies and closure criteria.

Why/dependencies: Suggested roles are not actual assignments; no approved deadlines were supplied.

Recommended action: Review the audit-level gaps and dependency milestones, assign responsible people separately and approve completion/acceptance criteria.

Application modification: No. Database: No. Dataset: No. Documentation alone sufficient: Yes plus explicit ownership/milestone agreement.

Evidence: E078;E079;E080;E114 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G043 - D043 Data dictionary & ERD

Category: Missing current technical documentation. Priority:P1.

Current: Phase 3 dictionary, CSV columns/indexes/FKs and ERD describe the original 42-object model; later address and saved-comparison schemas are documented separately.

Expected: Entities, keys, types, constraints, relationships.

Missing: Consolidated dictionary/ERD omits current users.address and sb_saved_comparisons. Notification schema is proposed, absent live, and must not be shown as deployed.

Why/dependencies: Schema documentation drift across separately approved enhancements; current metadata has 43 objects.

Recommended action: Approve documentation synchronization from current read-only metadata, retaining proposed notifications separately; do not redesign the ERD/schema in this audit.

Application modification: No. Database: No. Dataset: No. Documentation alone sufficient: Yes: synchronize documentation to actual schema.

Evidence: E081;E082;E083;E084;E115 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G044 - D044 Data integration and ETL

Category: Path integration and compiled lineage gap; refresh governance. Priority:P1.

Current: Phase 1/2 audit/cleaning and Phase 3/4 source-hashed transactional CSV staging, mappings, validation, manual recovery and idempotent batches exist.

Expected: Source-to-target mapping, cleansing, refresh schedule.

Missing: Legacy scripts expect flat datasets/ paths after the user's nested reorganization; separate compiled-workbook integration is unproven. No agreed refresh cadence/owner or current-path end-to-end validation.

Why/dependencies: No compiled workbook source-file registration/report found; import scripts were not executed. Manual refresh requires approved bytes/manifests and safe path reconciliation.

Recommended action: Approve a read-only source/version reconciliation first, then test only agreed path/config/adapter changes in isolation before any import. Preserve current ETL and release gates.

Application modification: Yes. Database: Only for separately approved new imports; not the path fix. Dataset: No for path fix; new source/manifest versions require review. Documentation alone sufficient: No: source/path fixes and isolated validation may be needed.

Evidence: E085;E086;E087;E088;E089;E090;E091;E092;E116 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## G045 - D045 Security & governance

Category: Security/governance limitations. Priority:P1.

Current: All seven accounts use supported hash formats; CSRF/session/ownership/input/escaping/navigation guards, SQL constraints, provenance/release separation, DPAPI backups and import audit records exist.

Expected: Roles, encryption, backups, audit trail, access rules.

Missing: Runtime DB connection has broad grants; inspected DB transport has no TLS and InnoDB encrypt_tables is OFF. No granular admin workflow, general durable application-security audit trail, production recovery or rate limiting was evidenced.

Why/dependencies: Local academic safeguards do not establish security certification; hashing is not encryption. Backup custody/recovery and future exposure controls need owner decisions.

Recommended action: Document the local-only boundary and approve least-privilege/configuration/audit controls plus recovery validation as separate scoped changes; preserve existing users and protections.

Application modification: Yes. Database: Privileges need approval; durable audit schema TBD. Dataset: No banking dataset change. Documentation alone sufficient: No: explicit security/configuration changes need approval.

Evidence: E039;E040;E041;E093;E094;E095;E096;E117 in EVIDENCE_INVENTORY.csv. Approval: Pending User Approval for future work.

## Proposed completion roadmap

These are dependency milestones and suggested responsible roles, not assigned people, deadlines or an approved schedule.

| Milestone | Suggested responsible role | Scope | Dependencies | Closure evidence |
|---|---|---|---|---|
| M1 - Confirm requirement scope | Project owner/course team | Confirm original initial-status checklist; decide whether D032 location means matching, and agree advanced filters/ranking scope | User review of this audit | Signed scope decisions; no numerical policy invented |
| M2 - Consolidate current documentation | Architecture/data documentation lead | D038 stakeholders/processes; D043 dictionary/ERD to actual 43 objects; four-domain baseline foundations | M1; current read-only schema | Reviewed documentation matching current code/schema, proposed notifications separate |
| M3 - Approve formal EA deliverables | Enterprise architect/stakeholders | D039 matrix, D040 baseline, D041 target and D042 owned roadmap | M2; stakeholder review | Approved documents and milestone/role acceptance; no new infrastructure assumed |
| M4 - Resolve evidence and lineage | Data steward/research lead | Genuine satisfaction/provenance/consent, bank operation/financial/safety/coordinate evidence; D044 source-version/path reconciliation | Data access/ethics and separate verification approval | Reviewed evidence/manifest and explicit release decisions; synthetic data remains separate |
| M5 - Scope and validate code/config changes | Flask/data/security maintainers | Approved notification table activation, required source adapter/filter/location/path/security changes only | Separate user approvals; M1/M4; isolated backups/tests | Isolated validation, authorized deployment and preserved live data |
| M6 - Conduct human usability study | Evaluation/research lead | Actual representative tasks, agreed instrument, consent, observations/issues and truthful scores | Stable approved system/evidence; study approval | Genuine participant results and issues, distinct from automated QA |
| M7 - Close requirement evidence | QA/documentation lead | Reaudit all 17 statuses and remaining empirical/ranking limitations | M2-M6 as applicable | Traceable closure evidence and approved final requirement status |

Documentation-only candidates: D038-D043 (D042 requires actual ownership decisions, not just a table). Do not create their final artifacts during this audit. D029/D030/D034 require real verified evidence; shared genuine research storage/adapter scope may require development approval. D037 requires real participant activity. Existing functional tests can support validation but cannot replace real usability evidence.

No current record should be removed to match an old baseline. No historical dataset import, migration, dry-run with side effects, bank evidence release or pending notification activation is authorized by this audit. Proposed code/data/configuration changes are detailed in PROPOSED_CHANGES.md.
