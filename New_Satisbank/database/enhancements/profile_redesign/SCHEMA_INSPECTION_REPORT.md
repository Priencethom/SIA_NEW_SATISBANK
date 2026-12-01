# Schema inspection and migration decision

Completed 2026-11-28 (Asia/Taipei).

The existing users.address VARCHAR(255) NULL is present and reused. users and user_preferences already provide account/credential fields, email uniqueness, unique preference ownership, JSON answers and updated_at timestamp.

**No schema change is required, proposed or executed.** No new address column, table, index, preference record store or password field was created. The previous authorized address migration and registration/Profile deployment report were reviewed and retained unchanged.

[schema_inspection.json](schema_inspection.json) contains field/index metadata, aggregate counts and source-reference hashes only. It contains no account rows, passwords or credential hash values.
