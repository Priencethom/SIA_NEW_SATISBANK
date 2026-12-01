# Independent statistical validation

**75 checks passed; zero failed.** Expected values were calculated independently from elementary formulas, not copied from the implementation.

The explicit actual-rating fixture [1,2,3,4,5] has N=5, mean=3, median=3, sample SD=sqrt(2.5), minimum=1 and maximum=5. Additional prospective/unknown/missing/invalid responses do not enter those actual ratings. Overall is 3 while the mean of four other dimension means is 3.5, proving that overall is not synthesized from them.

Tests cover even median, N=0/1, constant data, invalid numeric types/nonfinite values, exact integer and decimal-bin boundaries, source duplicates/conflicts, missing identities, mixed contexts/scales, genuine/demo eligibility, service usage/preferences/actual satisfaction, sentiment denominators/unclassified handling and BSP source/period/unit restrictions.

The eight-review fixture has classified counts 3/2/1 and two unclassified, using denominator six. Supported bank/service/Existing/year filtering yields actual N=3/mean=3. Source filtering and nonapplicable filters do not contaminate other streams. BSP lines require two or more compatible years, reject lookalike domains and conflicting same-year values, and space x coordinates by elapsed time.

See DESCRIPTIVE_STATISTICS_METHODOLOGY.md, SENTIMENT_CALCULATIONS.md and validation/statistical_results.json for expected formulas and complete actual fixture results. No inferential significance, causal claim or genuine research finding is asserted from these fictional fixtures.
