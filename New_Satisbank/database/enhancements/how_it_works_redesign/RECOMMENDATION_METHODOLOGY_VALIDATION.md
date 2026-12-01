# Recommendation methodology consistency validation

The source of truth is the unchanged recommendation_engine.py and recommendation_config.py, supported by module_data.py and onboarding.py. Historical reports provide context, not substitute behavior. Source hashes and function references are recorded in validation/source_audit.json.

## Formulas and actual rules

For each applicable criterion i, w_i is its valid positive weight. An assessable criterion has an eligible comparable value v_i in [0,1]. Unknown values are excluded from the assessable numerator and denominator, but their weights remain in all applicable weight.

- T = sum of weights for all applicable criteria.
- A = sum of weights for assessable criteria.
- S = sum of w_i × v_i over assessable criteria.
- Match Score = 100 × S / A, or unavailable when A = 0.
- Evidence Coverage = 100 × A / T, or 0 when T = 0.

Score qualification requires valid weights, coverage >= 70%, at least two assessable criteria, a score > 0 and positive relevant service/financial/access support. Full evaluation additionally requires a completed saved preference profile with timestamp/valid 1–5 importance values, complete evidence retrieval, a supported nonperformance need, unique candidates and valid current bank operation evidence. Ranking uses match, coverage and supported-count tie breakers. No engine/config code was edited.

The UI reads the actual DEFAULT minimum rather than declaring a second 70 constant. A test substitutes a temporary local 95% config/three-assessed/five-match configuration solely around a render, verifies the display and Example A explanation, then restores DEFAULT. No setting or live DB row is mutated. Existing 18 pure engine tests pass.

## Six conceptual matching groups

| User-facing group | Actual criterion family and weighting | Honest current limitation |
|---|---|---|
| Preferred Banking Services | Selected taxonomy service/product evidence, default weight | Manual/unmapped services remain unsupported |
| Financial Preferences | Comparable rates/fees/balances; existing default weights | Processing speed/opening hours are unassessed |
| Service Quality | Comparable research value × saved 1–5 importance | No current eligible genuine measures |
| Trust and Security | Comparable research value × saved 1–5 importance | Assets, licensing/listing or reputation are not substituted |
| Digital Banking | Comparable research value × saved 1–5 importance | App existence is not a satisfaction score |
| Banking Accessibility | Selected access criteria, default weight | Confirmed physical branch presence only; proximity, ATM/mobile/web access unassessed |

The registry can create more than six individual criteria. Repeated priorities are deduplicated. Other applicable needs have the existing default weight of 1. “No specific preference” and “Not sure yet” do not invent constraints; unresolved legacy/manual items remain transparent. Current banks are labelled without an automatic bonus or exclusion.

Financial normalization requires comparable eligible observations and at least two distinct banks; higher savings rate/lower loan rate, fee or balance direction follows existing code, with neutral 0.5 ties. The ordinary-user page avoids pretending every bank can be compared or that the conceptual groups receive equal scores.

## Process and illustrations

The six HTML/CSS stages explain saved preferences → eligible information → weighted matching → separate scores → existing eligibility gates → ranked results with gaps. There is no simulator, new scoring method, AI model or live score call.

The illustrative A values use ten equal-weight fictional criteria with values [1,1,1,1,1,1,1,0.65,0,unknown], yielding Match 85%, Coverage 90%. B uses [1,1,1,0.8,unknown,unknown,unknown,unknown,unknown,unknown], yielding 95% and 40%. Actual score_candidate verifies both calculations; no example names or claims concern a real bank. A meets current coverage only, with other eligibility gates still required. B fails coverage even with high match. The threshold is an engineering policy, not an empirically validated financial suitability boundary.

Match is not overall satisfaction, a safety rating or an endorsement. Coverage is not a customer opinion. Unknown is not a confirmed non-match. Synthetic/quarantined material does not become live evidence. The current reader deliberately returns no eligible satisfaction measures, and genuine observation feeds are unavailable; the page states these constraints.
