# Duplicate prevention validation

Completed 2026-11-28 (Asia/Taipei).

Saved banks are unique by existing (user_id, bank_id). Repeated saves preserve actual original creation time. Saved comparisons are unique by current owner, sorted canonical bank set and category key; reversed order is a duplicate, while a different valid category is distinct. The first successful configuration remains unchanged.

Actual concurrency: eight simultaneous bank saves produce one relationship. Eight simultaneous comparison saves with opposite bank orders and different names produce one comparison, one new result and seven duplicate outcomes; all responses return the same ID and the winning original order/name remain intact.

UI guards disable pending mutation buttons and prevent repeated client requests. The database remains authoritative if a request is forged or repeated.
[Five real concurrency checks](validation/concurrency_results.json), [functional cases](validation/functional_results.json), [pending browser checks](validation/browser_interactions.json).
