# Sorting validation

The recorded cases below passed. Full control semantics, limitations and fallback behavior are in SEARCH_FILTER_AND_SORTING_VALIDATION.md; case-level results are in validation/functional_results.json and validation/populated_browser.json.

- PASS: all five display sort choices
- PASS: invalid filter rejected sort=invalid
- PASS: invalid filter rejected sort=_external
- PASS: original scores coverage ranks and ties preserved
- PASS: engine scores positive and actual coverage threshold
- PASS: first two results share original rank
- PASS: scores independently expected 100 and 13 of 15 evidence weight
- PASS: preserve original normalization {'q': 'aSENSO'}
- PASS: preserve original normalization {'bank': 'SB-001'}
- PASS: preserve original normalization {'service': 'SVC_CHECKING'}
- PASS: preserve original normalization {'rating': '4.5'}
- PASS: preserve original normalization {'sort': 'coverage'}
- PASS: preserve original normalization {'sort': 'satisfaction'}
- PASS: preserve original normalization {'sort': 'az'}
- PASS: preserve original normalization {'sort': 'za'}
- PASS: preserve original normalization {'page': '2'}
- PASS: alphabetical sorting does not relabel original recommendation rank
- PASS: financial normalization keeps full candidate peers after filter
- PASS: Dashboard and Comparison use identical current scores coverage ranks
