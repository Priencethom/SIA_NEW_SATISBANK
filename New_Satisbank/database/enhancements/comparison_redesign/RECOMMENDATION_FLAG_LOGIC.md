# User-approved recommendation flag presentation

Approval: explicit user replies on 27 November 2026, recorded in approval_record.json.
This is a Comparison display policy; Phase 7 score calculation, configuration 7.1, weights and evidence gates are unchanged.

Input is the unchanged shared engine's results, not a second scoring algorithm. A result must be engine-qualified, have a finite 0–100 score, meet at least 70% coverage and the minimum assessable-criteria requirement. Missing/unqualified evidence receives Insufficient Data.

| Flag | Approved rule |
|---|---|
| Best Recommended | Qualified score >=75 and highest selected qualified score; equal highest scores share it |
| Good Alternative | Qualified score >=60, excluding Best Recommended |
| Less Suitable | Qualified reliable score <60 |
| Insufficient Data | Missing preferences/score, failed coverage or another engine gate |

No Best Recommended is forced when the highest score is below 75. No red flag is forced onto the lowest of otherwise suitable banks. Service-category filtering leaves the overall recommendation unchanged. Satisfaction ratings and match percentages are separate.

A Less Suitable flag reflects preference fit, not financial stability or safety. Missing evidence never becomes a negative match. The 75/60 bands are user-approved engineering interpretations, not empirically validated financial advice.

Flag labels, icons and tooltips accompany color. Long bank names are below a separate flag row. Hover, focused keyboard interaction, Escape, tap and outside dismissal are supported, with a viewport-constrained white tooltip.

Tests cover exact boundaries, best ties, all-low sets, all-suitable sets, low coverage, unqualified evidence, engine failure and actual original-engine fictional populated results. The headless test harness explicitly enables focus emulation; it does not synthesize a successful focus state in product code.
