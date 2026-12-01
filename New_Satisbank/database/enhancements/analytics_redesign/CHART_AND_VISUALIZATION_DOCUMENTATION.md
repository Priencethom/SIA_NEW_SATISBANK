# Charts and deterministic insights

No existing chart library was present in Analytics. Native HTML meters, CSS bars and accessible SVGs keep the page lightweight and avoid external runtime chart dependencies. All chart values are prepared in Python from eligible complete records; JavaScript only fetches the filtered server-rendered subtree and switches already-rendered metric panels.

| Section | Visualization and safeguards |
|---|---|
| Satisfaction | Five metric cards, actual scale/N, native meters; empty tracks without fabricated zero ratings |
| Distribution | Frequency columns and counts/percentages; exact integer categories or documented decimal bins |
| Bank comparison | Complete alphabetical horizontal meter series, actual scale/N, five-metric selector, bounded scroll |
| Respondents | SVG doughnut, fixed Existing/Prospective/Unknown colors; all-respondent percentages with counts |
| Services | Compact research table separating usage, preference and actual service satisfaction |
| App reviews | Separate bank/application distributions, count/valid N/period/source |
| Sentiment | Positive/Neutral/Negative stacked bar and white count cards; classified denominator, unclassified separate |
| BSP | Exact source table plus compatible two-plus-year SVG line; zero baseline, elapsed-year spacing |
| Insights | Evidence-backed deterministic summary cards with N/context or classified denominator |

Meters expose the actual rating minimum/maximum. Frequency columns start at zero; no fabricated historical change, ranking, truncated quantitative axis or 3D chart is used. Text summaries, labelled tables, figure captions, native meter semantics, visible focus and focusable labelled bars supplement visual encoding. Sentiment is also identified by text, not color alone.

Insights compare dimension means only when scales and instrument/population/period match, list exact ties together, and show highest/lowest observed dimensions without significance or causality. Sentiment summaries repeat exact counts/denominators. Most-used service reports tied names and multiple-response context. No unsupported feedback themes or personalized bank recommendations are generated.

Dynamic updates abort old fetches and use sequence tokens, preventing late responses from replacing newer selections. Changing any filter hides stale results until Apply succeeds. Metric panels are replaced with the subtree, not accumulated as duplicate chart instances. Reset returns default verified filters; native GET form/link navigation supplies the no-JavaScript fallback. Browser Back restores the applied URL state.
