# Local performance assessment

| Operation | Iterations | Median ms | Minimum ms | Maximum ms | SQL statements |
|---|---:|---:|---:|---:|---|
| Onboarding page | 3 | 16.81 | 16.52 | 19.93 | [9, 9, 9] |
| Dashboard | 3 | 35.47 | 25.98 | 48.56 | [20, 20, 20] |
| Comparison 3 banks | 3 | 30.68 | 28.17 | 37.24 | [21, 21, 21] |
| Analytics verified | 3 | 13.99 | 12.13 | 15.90 | [3, 3, 3] |
| Analytics synthetic | 3 | 35.30 | 31.33 | 47.00 | [6, 6, 6] |
| Bank Profile | 3 | 20.45 | 16.56 | 25.54 | [11, 11, 11] |
| Recommendations | 3 | 39.92 | 39.14 | 49.14 | [18, 18, 18] |
| Nearby Banks | 3 | 17.69 | 15.91 | 17.96 | [5, 5, 5] |
| Preference submission | 3 | 18.40 | 16.21 | 19.63 | [11, 11, 11] |
| Login including CSRF page | 3 | 113.96 | 110.26 | 129.60 | [1, 1, 1] |
| Recommendation input retrieval including connection | 3 | 19.91 | 17.98 | 22.88 | [16, 16, 16] |
| Algorithm 1000 fictional candidates | 3 | 18.69 | 17.45 | 26.12 | [0, 0, 0] |

Measurements use a sequential Flask in-process client and local MariaDB with three iterations per operation. They include connection creation and template rendering where applicable. The login sample also includes loading the CSRF page. They are measured local timings and do not estimate concurrent production capacity.

Dashboard uses 20 measured SQL statements and recommendation input retrieval uses 16. The account guard opens its own connection, and catalog/eligibility checks repeat some small reads. This is an optimization opportunity if a larger released corpus or concurrent usage warrants it. The current local results do not justify weakening evidence checks or introducing shared preference caches. Three-bank Comparison used 21 statements; bulk retrieval could reduce repeated per-bank reads in a future reviewed change.

No external requests, load flood or paid service was used. The 1,000-candidate benchmark used fictional incomplete evidence, while the smaller existing fixtures exercise populated scoring and ties.
