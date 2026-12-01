# Comparison selection

Add to Comparison uses the existing card's canonical ID. A page-local Map stores at most three distinct selections, with selected names, count and individual remove controls. No new database structure or private local/session-storage payload was introduced.

The selection bar appears only after a bank is selected. Compare Selected Banks is disabled until two banks are selected. A fourth addition shows exactly “You can compare up to three banks at a time.” Clicking an already selected card removes it. The original Comparison route receives repeated bank parameters and performs its original validation.

Selections survive display filtering/pagination within the current page but are cleared on a full page/account change. The new handlers use Recommendations-specific attributes, avoiding the shared data-add-comparison listener's immediate navigation behavior. That shared script and all Comparison files/flags remain unchanged.

Without JavaScript, the existing canonical candidate link opens the Comparison picker. Browser tests exercise adding/removing, two/three-bank navigation, maximum enforcement and duplicate prevention. Functional tests confirm canonical prepopulation and existing duplicate-ID rejection. The Comparison module still controls its own verified facts and separately approved flag policy.
