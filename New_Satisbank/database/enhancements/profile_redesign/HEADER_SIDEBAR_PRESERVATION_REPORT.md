# Header and sidebar preservation

Completed 2026-11-28 (Asia/Taipei).

All shared header/sidebar templates, styles, logo and navigation arrangement retain exact original hashes. Shared base/module templates and scripts are unchanged.

Thirty matched Edge viewport/client/dialog states compare header and sidebar DOM/styles/geometry: sixty comparisons pass after normalizing only the requested My Profile title/description. The longer required description may wrap naturally; actual before/after dimensions are recorded, with scrollbar width adaptation explicitly allowed. No pixel-identity claim is made.

After an account-name edit, Profile updates only the existing server-rendered header name text as account data. No component markup/style, icon, avatar image or dropdown/notification behavior was redesigned. Existing notification handlers remain untouched.
[Actual comparisons](validation/header_sidebar_preservation.json), [mandatory source checks](validation/integrity_after.json).
