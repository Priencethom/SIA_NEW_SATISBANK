# Bank Profile integration validation

Completed 2026-11-28 (Asia/Taipei).

Bookmarks links use /bank-profile?bank=canonical_id, selecting the existing canonical identity and retrieving current available facts. Missing operational data does not remove a saved relationship. Invalid identifiers remain rejected.

Existing Bank Profile save/remove forms use the same table, retain the existing layout and Nearby branch-aware links, prevent duplicate pending posts and show actual server-confirmed bookmark feedback. Tooltips are Save Bank / Remove from Bookmarks, with outlined/filled icons and accessible saved state. Removing in Bookmarks then opening Profile shows unsaved; saving in Profile then returning shows the same saved relationship.

Only the existing bookmark form labels, tooltip, status target and its existing JS listener changed. Profile CSS and all other information panels remain unchanged.
[Functional results](validation/functional_results.json), [browser synchronization](validation/browser_interactions.json), [preservation](validation/integrity_after.json).
