# Descriptive statistics methodology

After source eligibility, duplicate handling and supported filters:

1. Keep Existing clients with comparable actual experience observations.
2. Validate each metric separately: numeric finite value, actual minimum/maximum scale, value within bounds, maximum greater than minimum, nonempty instrument/population/period.
3. Require one instrument/population/period/scale signature per pooled dimension. Mixed signatures suppress the pooled dimension and its comparison bars.
4. Calculate N, arithmetic mean, median, sample standard deviation, minimum and maximum from the complete valid observations. Retrieval has no display LIMIT.
5. Format statistical results to two decimals only at presentation. Do not round individual observations before calculations.

For observations x_1 ... x_n:

- N = number of valid observations.
- Mean = sum(x_i) / n.
- Median = middle sorted value; for even n, arithmetic mean of the two central values.
- Sample variance = sum((x_i - mean)^2) / (n - 1).
- Sample SD = square root of sample variance.
- Min/max = smallest/largest valid observations.

No values: all measurements N/A; available-source valid N is 0. Unknown/unavailable source valid N is N/A. One observation: mean/median/min/max exist; SD is N/A. Constant valid measurements legitimately have SD 0. No inferential tests, confidence claims or causality are added.

Satisfaction Distribution uses actual overall observations. Integer scales with integral observations use exact rating frequencies. Decimal composites use five equal-width bins spanning the actual scale; bins are left-closed/right-open except the last includes its maximum. Decimal arithmetic determines boundary membership, preventing binary floating-point boundary mistakes. Counts and percentages use valid overall N, without rounding the measurements.

Bank comparisons present all eligible banks, alphabetically, with metric selection, scales and N; scroll rather than silently truncate. Service satisfaction requires an explicit used-service relation and matching research context. Usage and preference counts are separate, distinct per respondent/service, with all eligible survey respondents as denominator; multi-response totals may exceed 100%.

Independent fixture: [1,2,3,4,5] gives N=5, mean=3, median=3, sample SD=sqrt(10/4)=sqrt(2.5)=1.5811388300841898, min=1, max=5. The test cohort includes prospective, unknown, missing and out-of-range observations to verify exclusion. Boundary fixture [1,1.8,2.6,3.4,4.2,5] on scale 1–5 yields counts [1,1,1,1,2]. Actual results are in validation/statistical_results.json. These are fictional in-memory fixtures, never database research.
