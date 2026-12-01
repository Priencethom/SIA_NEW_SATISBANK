SATISBANK | BM-05 | Final academic demonstration dataset
Date: 2026-11-29
Status: Dataset prepared for future integration; no integration performed.

QUICK START
1. Import ONLY nearby_banks.csv (109 rows, UTF-8 with BOM). Match bank_id to the existing bank master.
2. Display directory rows in branch search, bank filters and municipality filters.
3. Show pins and calculate straight-line Haversine distance only when demo_pin=1 and both coordinates exist (50 records).
4. For address-only records (59), show "Location not mapped" and the address-based directions link. Do not calculate distance or use 0,0.
5. Display "Approximate location — academic demonstration" for mapped branches. Directions are searches by branch name and address, not surveyed coordinates.
6. Missing phone/hours should be displayed as "Not available." A listed branch is not guaranteed to be operating today.
7. Use browser geolocation with permission; do not persist user coordinates by default. Handle denial gracefully.
8. map_ready_only.csv, pending_coordinates.csv and map_ready.geojson are subsets/exports, NOT additional imports.

EVIDENCE
Three map pins added: PNB Lingayen (published premises Plus Code), BDO Unibank Lingayen (public GPS listing matching official address), Metrobank Lingayen (public copy of branch locator; official report corroborates street). All are approximate.
Asingan: Rural Bank of Angeles address improved; BDO Network Bank added as address-only. Rural Bank of Balungao agent/satellite office not promoted as a regular branch. Producers Asingan remains provisional due to differing street labels. BHF Lingayen remains unmapped due to conflict. The historical directory evidence and 47 earlier pins are inherited, not fully reverified.
PDF text extracts were available for official BDO, BDO Network Bank, RBA and Metrobank listings, but screenshot retrieval failed; no visual verification claimed. The Metrobank coordinate copy is not independently authenticated.
No municipality center or fabricated branch coordinate used. Prior public map/Street View coordinates are approximate. No surveyed entrances, current operating-status audit, or live MariaDB/Flask test performed.
Use for local academic demonstration, not authoritative real-world navigation. Source licensing should be reviewed before public distribution; OSM attribution: © OpenStreetMap contributors https://www.openstreetmap.org/copyright.

FILES
nearby_banks.csv: sole import input.
SatisBank_Nearby_Banks.xlsx: human review; seven sheets.
branch_audit.csv: full provenance and original IDs; not a second import.
source_registry.csv, change_log.csv, coverage.csv, validation_checks.csv, validation_report.txt, sample_distances.csv: audit support.
previous_release.zip: exact BM04 archive, including previous releases and original 207 candidate records.
integration_manifest.json: field and import rules. No database writes or VS Code changes.
