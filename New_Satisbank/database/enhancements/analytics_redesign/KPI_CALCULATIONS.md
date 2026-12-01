# KPI calculations

All values reflect the applicable source/filter scope in one repeatable-read database snapshot.

| KPI | Rule | Missing source |
|---|---|---|
| Total Survey Respondents | Count eligible distinct source/respondent identities after supported filters; includes prospective/unknown classifications | N/A |
| Average Satisfaction | Arithmetic mean of valid explicit overall-satisfaction observations for Existing clients with comparable research contexts | N/A |
| Bank App Reviews | Count eligible distinct source/review identities after bank and supported review filters; independent of survey respondent type | N/A |
| Banks Covered | Cardinality of canonical bank IDs actually represented in available survey/review observations; not the 43-directory or 49-canonical total | N/A if neither applicable source is available |

A confirmed available source with no eligible records has count 0. Statistical mean/median/SD remain N/A without valid observations. If only one stream is available, Banks Covered describes that available stream, not assumed completeness of missing research.

Overall satisfaction is its own observed measure. It is never computed as an unapproved average of four dimensions. Each metric has its own actual valid N and scale. Existing bank-level aggregates, if later eligible, use the unchanged Dashboard helper's sample-weighted mean and evidence/comparability gates; no unweighted average of averages is introduced. Raw respondent counts and raw statistics are not reconstructed from aggregates.

App rating stars remain separate from overall bank satisfaction. Review collection periods are shown when parseable dates exist, and missing dates remain explicitly unavailable. No change-versus-prior-year percentage is invented.
