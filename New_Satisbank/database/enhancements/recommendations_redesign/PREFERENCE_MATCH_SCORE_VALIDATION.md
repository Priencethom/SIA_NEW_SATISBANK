# Preference match score

The UI displays the engine's actual score, formatted to two decimals, with a royal blue 0–100 meter. It does not calculate a score in Jinja or JavaScript.

Approved formula, unchanged:
match percent = 100 × sum(weight_i × assessed match_i) / sum(assessed weights).
Unavailable/unassessable criteria do not enter that score denominator. They still matter to evidence coverage.

Exact tooltip: “Indicates how closely this bank matches your assessable banking preferences based on available eligible evidence.”

The isolated initial preference fixture uses importance weights 4/5/3 plus service, fee and mobile-channel criteria at the existing default weights. A fully matched assessed subset has score 100%. A lower fixture has (4×0.75 + 5×1 + 3×0.5 + 1×1)/13 ×100 = 80.7692307692%. Unknown fee/mobile evidence is not assigned a fabricated match. The original engine's independent weighted scenarios also validate changes in actual importance weights.

The view preserves scores under name/alias search, canonical bank/service filters, satisfaction thresholds, pagination and all sort orders. A full-peer financial fixture verifies that selecting a single bank does not renormalize its relative financial score. The percentage is not a probability of satisfaction, account approval, safety or guaranteed suitability.
