# Bank Profile integration

Completed 2026-11-28 (Asia/Taipei).

Each branch card/popup links to /bank-profile?bank=canonical_id. Existing bank-wide View on Map links still open the selected bank. The only Bank Profile source edit adds branch=branch.branch_id to the existing per-branch map link; no profile layout, styling or data source was redesigned.

Nearby checks that a branch deep link is eligible and belongs to the selected bank/locality; mismatches/unknowns return HTTP 400. Numeric database IDs work across the reverse link. Route integration and actual SQL deep links passed. Integrity checks prove the profile partial equals its backup after exactly this one link substitution.

[Functional checks](validation/functional_results.json), [real SQL checks](validation/sql_integration.json), [integrity](validation/integrity_after.json).
