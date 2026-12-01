BM-10 | Final standardization and structural quality validation
Academic demo only. Baseline BM07F retained in Archive.
Use nearby_banks.csv as primary staging file; map_ready_only.csv or map_ready.geojson only for map; pending_coordinates.csv is the unresolved subset. Do not import subsets as additional branches.
Convert blank latitude/longitude to SQL NULL; do not cast blank strings to zero. For missing text values use display fields, not fabricated facts. Preserve bank_id and branch_id; verify live foreign keys before integration.
All 71 pins approximate; 4 street-view camera and 2 mall center positions explicitly labeled. 64 unavailable. Distances approximate only. 15 of 49 master banks have no branch records; no claim of exhaustive coverage.
No new online verification, physical inspection, exact municipal boundary test, or database integration in BM10. Contact and schedule data may be outdated. 65 listed phones and 4 listed hours lack dedicated source URLs. Check data reuse terms; OSM attribution © OpenStreetMap contributors https://www.openstreetmap.org/copyright.
See BM10_validation.csv, BM10_quality_issues.csv, BM10_data_dictionary.csv and prior research log.
