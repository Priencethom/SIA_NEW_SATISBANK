SatisBank D019 staging package
Input: E_Services_and_Products_FINAL.xlsx (unchanged).
UTF-8 BOM, comma-delimited, header row, blank fields = NULL; 0 means explicit value.
Staging files are normalized reference records; DO NOT directly import into existing MariaDB tables until D020/schema mapping and approval.
Suggested order: bank_master, product_catalog, loan_product_details, interest_rates, fees_and_balances, source_provenance, coverage files.
Audit files are not application imports. All financial automation is disabled.
Published offering is not proof of current or branch-level availability. Original source workbook and D018 evidence archive remain authoritative for audit.
