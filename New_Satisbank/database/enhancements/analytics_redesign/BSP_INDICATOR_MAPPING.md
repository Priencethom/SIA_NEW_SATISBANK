# BSP secondary indicator mapping

| Visible field | Existing column |
|---|---|
| Indicator | sb_secondary_indicators.indicator |
| Reported value | value_numeric, otherwise value_raw, otherwise N/A |
| Measurement unit | unit |
| Reporting period | observation_year |
| Geography | geography |
| Report title | publication |
| Official source | sb_source_evidence.source_url |

Join on the existing evidence_id. Require evidence_scope=SECONDARY_INDICATOR, verification_status=VERIFIED, verified_on <= CURRENT_DATE <= valid_until. Accept only safe HTTP(S) URLs whose hostname is bsp.gov.ph or a true subdomain; lookalike suffixes are excluded. Preserve original numeric precision in the table, rather than rounding all published values to two decimals.

The current table contains 0 rows and there are 0 eligible BSP records. Historical/staged/Phase 9 evidence has not been promoted. No new official statistic, local scope or individual bank safety claim is invented.

Line-chart groups require matching indicator/unit/geography and at least two distinct valid years with numeric values. Missing context cannot supply a comparable trend. Conflicting values for one group/year suppress its line; exact same-year duplicates do not create a false extra point. Year positions are proportional to elapsed years, not equally spaced record indexes. The vertical range includes zero. Mixed units never share a line; one observation remains tabular.

Bank, service and respondent filters do not recast national or sector figures as bank/Pangasinan research. An explicit notice explains that limitation; legacy year filtering applies to actual observation_year. Selecting synthetic mode excludes real BSP figures entirely.

Populated screenshot indicators are explicitly fictional in-memory test values, marked in the report title and screenshot banner. The BSP homepage URL in those fixtures is only an official-host validation input; it does not substantiate the invented test values. No fixture was stored as real evidence.
