# Weighted content-based recommendation

Configuration 7.1 uses deterministic matching over canonical preferences and current released evidence. The default minimum evidence coverage is 70%, with at least two assessable criteria and at least one positive service, financial or access criterion. The threshold is an engineering parameter awaiting empirical evaluation.

## Candidate and retrieval rules

Candidate identities come from sb_public_banks joined to their operational bank evidence. Canonical identity alone supplies no candidate eligibility. The engine checks CURRENT_BANK_OPERATION, VERIFIED status and the review/expiry interval. Duplicate candidate identities are withheld.

Six allowlisted view streams use unique keyset order. Banks use bank_id. Services use (bank_id, service_id). Products, rates, fees and branches use their respective primary identifiers. The SQL predicate advances strictly after the previous batch key, includes a parameterized LIMIT and fetches until an empty batch. Duplicate or unordered keys abort the read. Pipeline reads share a repeatable-read snapshot. Existing module display readers retain their 200-row limits.

Scoped public views enforce current bank ownership and term eligibility. The engine rechecks scope, status and validity. Product evidence supports a selected service only for the same bank and canonical service. A released product conflicting with explicit unavailable service evidence makes that criterion unknown.

## Criterion registry and weights

There are six dimensions and 30 concrete registry entries, excluding dynamic unsupported/manual choices.

| Dimension | Entries | Evidence and weight |
|---|---:|---|
| Preferred services | 17 | One per canonical category, equal default weight 1 |
| Financial preferences | 4 | Low fees, low loan rates, high savings rates and low maintaining balance, weight 1 each |
| Service quality | 1 | Q5 importance from 1 to 5 |
| Trust and security | 1 | Q6 importance from 1 to 5 |
| Digital banking quality | 1 | Q7 importance from 1 to 5 |
| Accessibility | 4 | Branches, nearby ATMs, mobile applications and online websites, weight 1 each |
| Additional unassessable priorities | 2 | Processing speed and convenient hours, weight 1 each |

Twenty-two entries have assessors backed by existing release structures, comprising 17 services, four financial criteria and physical branch availability. Three performance entries implement a verified-measurement adapter contract. The current schema has no source for that contract. Five entries remain unassessable, comprising ATM/mobile/web channels, processing speed and hours.

All configured weights come from saved importance or the explicit default 1. Missing importance ratings block scoring and request onboarding completion. Current-bank membership supplies a display indicator. Client type changes introductory presentation and current-bank labeling.

Q4's good customer service, strong security and reliable mobile application choices share Q5, Q6 and Q7 criteria. They introduce no additional weight. Q4 accessible branches/ATMs expands into those two access criteria and deduplicates any Q8 choice. Service availability and service quality remain separate measurements.

Other and unsupported saved service/priority/access values become explicit unsupported applicable criteria of weight 1. They reduce evidence coverage. Not sure yet supplies no service constraint. No specific preference supplies no access constraint. Legacy bank identities and manual bank text stay in explanations and never become quality evidence.

## Formula

For an eligible bank b, let A be applicable criteria, K_b assessable criteria, w_j a positive criterion weight and m_bj a supported match value between 0 and 1.

\[
M_b = 100 \frac{\sum_{j\in K_b} w_j m_{bj}}{\sum_{j\in K_b} w_j}
\]

\[
C_b = 100 \frac{\sum_{j\in K_b} w_j}{\sum_{j\in A} w_j}
\]

If no criterion is assessable, M_b is null. A confirmed non-match receives 0. Unknown and unsupported criteria have null match values and remain in the coverage denominator. Criteria absent from the user's applicable selections are omitted as not applicable. Importance criteria require an actual saved rating.

Ranking requires C_b ≥ 70, at least two assessable criteria, a positive relevant service/financial/access criterion and M_b > 0. A single perfect observation cannot qualify a candidate.

## Matching and financial normalization

Services receive 1 for eligible Available evidence or an eligible category product, 0 for confirmed Not Available, and null for missing or conflicting evidence.

Financial records must have PRODUCT scope and an eligible product owned by the same bank. The product supplies its canonical service category. Savings/checking/time-deposit services are kept separate from loan categories. Requested service categories narrow the comparison population.

Comparable groups require exact service category, currency, scope, effective/expiration dates and conditions. Annual rates additionally require PERCENTAGE_POINTS, an explicit matching tier and numeric disclosure. No annual/monthly conversion is performed. Fee and balance comparisons require numeric disclosure and exact frequency and schedule descriptors. Unknown descriptor sentinels, negative values, nonfinite amounts, missing dates and expired observations are excluded.

Each comparison group needs at least two distinct eligible banks. Conflicting multiple values for the same bank/group are withheld. Repeated equal observations collapse to one value. If several groups exist, the uniquely largest group by distinct bank coverage is used. Equal-sized competing groups are withheld rather than selecting an arbitrary product population.

For the selected comparison group, higher-is-better savings rates use

\[
m_b=(x_b-\min x)/(\max x-\min x).
\]

Lower-is-better loan rates, fees and balances use

\[
m_b=(\max x-x_b)/(\max x-\min x).
\]

Equal minima and maxima produce neutral 0.5 for all banks. One observation produces no comparison. Genuine numeric zero is retained. Valid extreme observations are retained and can influence the scale. There is no unapproved clipping or outlier deletion.

Performance measurement adapters require the bank identifier, matching measurement scope, VERIFIED status, evidence reference and valid dates, dimension, comparable=true, instrument, population and explicit scale limits. Conflicting scales or instruments are withheld. The normalized value is (observed−scale_min)/(scale_max−scale_min). The live satisfaction() adapter supplies an empty list, so all three dimensions currently remain unknown.

Physical branch availability requires a confirmed release row with valid coordinates. It expresses branch existence only. User proximity, ATM access, mobile/website channel availability, quality, operating hours and processing speed are withheld where the schema supplies no adequate evidence. No precise user location is collected by recommendations.

## Ranking and explanation

Qualifying candidates sort by descending exact match score, coverage and assessable criterion count. An identifier provides deterministic display order only for exact ties. Tied candidates share a rank and a visible tie label. The service returns all qualified results. Dashboard displays up to three.

Each result preserves criterion state, weight, value, reason and source references, plus bank identity, current-bank indicator, coverage, match score, configuration and rank. Confirmed non-matches and missing/unsupported information are generated directly from those records. Source URLs are rendered only through the existing HTTP(S) filter.

## Pseudocode

~~~text
read the session account's saved preference view
return guest, incomplete or missing-preference state when applicable
retrieve complete view streams within one repeatable-read snapshot
build deduplicated applicable criteria and explicit weights
filter current eligible candidate banks
build coherent financial reference groups
for each candidate
    evaluate each applicable criterion using scoped evidence
    calculate weighted match over assessable criteria
    calculate evidence coverage over applicable criteria
    require coverage, count, relevance and positive-match gates
rank qualifying candidates using exact deterministic keys
label ties and produce explanations from criterion evaluations
render results or the explicit evidence/readiness state
~~~

## Workflow

~~~mermaid
flowchart TD
    A[Authenticated session or guest] --> B[Read existing preference service]
    B --> C{Preferences ready}
    C -->|No| D[Return onboarding or guest state]
    C -->|Yes| E[Read complete released evidence batches]
    E --> F{Read complete and candidates eligible}
    F -->|No| G[Return evidence or availability state]
    F -->|Yes| H[Build weighted applicable criteria]
    H --> I[Evaluate facts and comparable financial groups]
    I --> J[Compute match and separate coverage]
    J --> K{Coverage count and relevance gates}
    K -->|No| L[Explain missing or nonmatching evidence]
    K -->|Yes| M[Deterministic ranking and tied ranks]
    M --> N[Shared Dashboard and Recommendations presentation]
~~~

## Threshold sensitivity and evaluation limits

The fictional scenario in validation/threshold_sensitivity.json has four equally weighted criteria and three assessable observations. Coverage is 75%. It qualifies at 50% and 70%, and is withheld at 90%. Raising the threshold reduces acceptance of incomplete evidence. Lowering it increases the missing evidence a displayed result may carry.

The selected threshold has no scientific validation claim. Isolated fixtures establish mathematical and integration correctness. Future evaluation requires consented genuine user feedback, independently established relevance labels, time-aware evidence snapshots, coverage and explanation review, subgroup analysis and a reviewed protocol before reporting recommendation relevance metrics.

