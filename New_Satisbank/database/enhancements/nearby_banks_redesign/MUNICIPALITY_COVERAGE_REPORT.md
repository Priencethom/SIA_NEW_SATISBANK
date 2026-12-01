# Municipality coverage

Completed 2026-11-28 (Asia/Taipei).

All 48 approved Pangasinan localities are loaded from MariaDB: 4 CITY and 44 MUNICIPALITY records. Identifiers match the cleaned approved scope file; every locality is available in the filter and searchable manual selector. Invalid and repeated identifiers return HTTP 400. Manual filter/selector synchronization includes restoring a locality previously hidden by search.

[All locality records](municipality_coverage.csv), [source validation](validation/source_audit.json). Locality names are scope metadata, not verified branch coordinates or inferred GPS reverse-geocoding results.
