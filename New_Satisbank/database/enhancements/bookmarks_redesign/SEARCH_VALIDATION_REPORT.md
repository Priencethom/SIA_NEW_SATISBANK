# Search functionality validation

Completed 2026-11-28 (Asia/Taipei).

The browser filters only cards already authorized and returned for the signed-in account. Search indexes actual bank names, eligible released classifications and existing RESOLVED aliases. No whole-directory search or additional account records are serialized. Matching is case-insensitive and partial.

Clear Search restores all cards. A separate matching count changes while total summary/tab counts remain constant. No Matching Saved Banks is distinct from the actual zero-account empty state. The search field is omitted when no saved banks exist. Dialog replacement retains the current search where the account still has saved banks.

Real browser tests cover bank name, partial/case matching, an eligible classification contract, clearing and no matches. Approved aliases are sourced from the existing alias registry; the input never interpolates into SQL.
[Browser results](validation/browser_interactions.json), [functional privacy/escape checks](validation/functional_results.json).
