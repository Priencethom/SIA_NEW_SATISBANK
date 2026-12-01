# Analytics filter validation

Four server-validated filters use native GET controls and progressive fetch updates.

| Filter | Default and options | Applicable relationship |
|---|---|---|
| Bank | All Banks plus 43 original approved identities, searchable by name/approved aliases | Canonical bank ID in survey/app review records; not national BSP |
| Banking Service | All Categories plus exact 17 canonical IDs/names | Only explicit source-supported service relations; never bank product availability |
| Respondent Type | All Respondents, Existing Bank Clients, Prospective Bank Clients | Survey classifications only |
| Data Source | All Eligible Sources, Customer Survey, BSP Reports, Bank App Reviews | Select independent streams; never blend measures |

Legacy classification=verified/synthetic/secondary links remain supported. Legacy classification=preferences redirects to the appropriate private Profile/Login route. Legacy year is validated as four ASCII digits within 1900–2100 and applied only to reliable source dates/year; no unsupported new date-picker UI was added.

Unknown bank/service IDs, unsupported respondent/source/classification values, invalid years, SQL-like IDs and script-like source inputs return 400. Oversized/non-ASCII years are rejected before conversion. Genuine data absence is shown as unavailable, not a false zero. Bank/service/Existing/2025 combined fixture filtering independently yields N=3 and mean=3; source=reviews removes the survey stream; BSP retains its actual scope.

Unsupported survey service/date relationships withhold that survey calculation and explain the limitation. Unsupported app-review respondent/service filters retain actual bank/application scope and explain it. BSP scope is unchanged by bank/service/respondent filters. Unselected streams do not add irrelevant warnings.

Browser tests verify canonical bank search/clear, bank Apply, combined unsupported filters, selected values, no document reload, stale-result hiding, Reset defaults, explicit synthetic activation, prospective exclusion from actual ratings, independent review count, metric selection, Back navigation, error visibility and successful retry. Native GET markup/server-rendered filter requests provide the fallback.

Actual case-level results are validation/functional_results.json, validation/statistical_results.json, validation/after_browser.json and validation/local_smoke.json. A passing filter implementation does not imply missing source relationships or verified data have become available.
