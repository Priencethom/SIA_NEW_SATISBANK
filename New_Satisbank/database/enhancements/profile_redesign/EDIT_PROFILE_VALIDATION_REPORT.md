# Edit Profile validation

Completed 2026-11-28 (Asia/Taipei).

Validated required/trimmed legitimate names, email normalization/format/uniqueness, retaining current email, verification before email changes, address length/characters, historical NULL preservation and non-NULL address requirements. Error fields preserve non-sensitive submitted values and associate messages through aria-describedby/aria-invalid. Password verification fields are never populated from responses.

The pure white modal supports prefill, Cancel, Close, Escape, native focus containment and focus restoration. Reopening after cancel restores database-backed values. A pending submission disables controls and a second request; successful updates refresh account text/initials and server-driven account name. Failures keep valid non-sensitive values and show a retryable error; no success is claimed before commit.

Actual SQL commit failure tests confirm rollback. Tampered account/role parameters, repeated single-value inputs, invalid actions and missing CSRF are rejected. The original profile endpoint is reused.
[Route/transaction tests](validation/functional_results.json), [real browser forms](validation/browser_interactions.json).
