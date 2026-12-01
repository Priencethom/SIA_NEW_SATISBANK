# Search/filter validation

The recorded cases below passed. Full control semantics, limitations and fallback behavior are in SEARCH_FILTER_AND_SORTING_VALIDATION.md; case-level results are in validation/functional_results.json and validation/populated_browser.json.

- PASS: 17 canonical services plus All Categories
- PASS: invalid filter rejected bank=invalid
- PASS: invalid filter rejected service=invalid
- PASS: invalid filter rejected rating=4.8
- PASS: invalid filter rejected sort=invalid
- PASS: invalid filter rejected page=0
- PASS: invalid filter rejected page=-1
- PASS: invalid filter rejected page=%C2%B2
- PASS: invalid filter rejected page=999999999
- PASS: invalid filter rejected q=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
- PASS: invalid filter rejected bank=SB-001&bank=SB-002
- PASS: invalid filter rejected bank=%27%20OR%201=1
- PASS: invalid filter rejected sort=_external
- PASS: complete engine result set counted before pagination
- PASS: supporting ratings actual 4.8 scale and N
- PASS: all five research dimensions
- PASS: preserve original normalization {'rating': '4.5'}
- PASS: canonical partial casefold search
- PASS: approved alias search
- PASS: temporary category filters verified supporting service
- PASS: verified overall rating threshold excludes lower and unknown
- PASS: combined filters canonical and case insensitive
- PASS: pagination filters entire result set
- PASS: temporary filters never overwrite saved preferences
- PASS: bank profile links canonical
- PASS: comparison fallback canonical candidate
- PASS: no injected script from search
- PASS: comparison canonical prepopulation /comparison?bank=SB-001&bank=SB-002
- PASS: comparison canonical prepopulation /comparison?bank=SB-001&bank=SB-002&bank=SB-003
- PASS: eligible recommendation may lack supporting ratings
- PASS: minimum filter explicitly unavailable rather than zero score
- PASS: financial normalization keeps full candidate peers after filter
- PASS: invalid canonical bookmark rejected
