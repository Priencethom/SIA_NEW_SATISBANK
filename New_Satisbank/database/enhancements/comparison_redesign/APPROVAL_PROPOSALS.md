# Comparison approval proposals

Status: BOTH PROPOSALS EXPLICITLY APPROVED by the user on 27 November 2026 (Asia/Taipei). Live deployment follows completed implementation, final isolated validation and a fresh verified protected backup. The recommendation algorithm remains unchanged.

## A. Saved Comparison storage

No existing comparison table or approved permanent comparison-storage mechanism exists. Reusing preferences or browser storage would mix unrelated records or fail account persistence.

Proposed single table: sb_saved_comparisons. Exact SQL: migrations/001_saved_comparisons.proposed.sql.

It stores only account ownership, two/three canonical bank IDs in display order, optional canonical service ID, optional comparison name, and UTC created/updated timestamps. Foreign keys point to existing users, bank identities and service categories. A generated sorted bank-set key and normalized category key enforce per-account duplicate prevention even when order changes. Three bank foreign keys and a distinctness check prevent invalid associations.

Repeated saves update the saved display order/name, preserving created_at and recording updated_at. Reopening recomputes all current scores, evidence and ratings; no recommendation snapshot, passwords or unnecessary personal data are stored. Reads/updates/deletes require the authenticated session's user ID. Deletion requires confirmation and CSRF.

Deployment, only after approval: verify a fresh live baseline and protected backup; confirm the table is absent; apply this CREATE TABLE only; verify all original object/schema/record hashes remain unchanged; enable the storage feature gate; rerun isolated ownership/duplicate/reopen tests and read-only live checks. No existing schema/table is altered.

Rollback: disable the storage feature first. Preserve any legitimate saved comparisons. Only with explicit authorization to discard or migrate that data, drop this one new table. Never restore an old full database over later user activity.

## B. Recommendation flag classification

Current configuration 7.1 has minimum coverage 70%, at least two assessable criteria, relevance and valid-weight gates, and minimum_match=0 for engine eligibility. It has no approved three-band suitability interpretation. Eligibility above zero is not adopted as a meaningful Best Recommended threshold.

Approved Comparison presentation thresholds (activated only in this enhancement):
- Best Recommended: existing engine-qualified result, score at least 75%, and highest score among the selected eligible banks. Exact highest-score ties share Best Recommended.
- Good Alternative: engine-qualified score at least 60%, excluding banks receiving Best Recommended. Several banks may qualify.
- Less Suitable: sufficient evidence and all existing non-score gates satisfied, with a reliable score below 60%. A zero match can qualify for this negative assessment only if the engine's evaluated result has at least 70% coverage, at least two assessable criteria, valid weights and relevant matched service/financial/access evidence. Missing evidence is never a negative match.
- Insufficient Data: missing preferences, missing reliable score, inadequate coverage or failed evidence/relevance/weight gates.

When all scores are below 75%, no Best Recommended is assigned. The lowest bank is not automatically Less Suitable. Service filtering does not change the overall engine score. No flag implies safety, returns or account approval.

These thresholds are an engineering proposal, not empirically validated suitability boundaries. Approval would authorize only this Comparison presentation policy; Phase 7 weights, evidence gates and scoring remain unchanged.

Before approval, real valid engine scores can be shown with a neutral Classification Pending label; missing evidence uses Insufficient Data. All three colored flag components can be tested with clearly fictional, isolated proposal fixtures without activation in live use.
