# Scope and verification limits

Completed 2026-11-28 (Asia/Taipei).

The Profile displays personal banking importance, not bank satisfaction or performance. Updating preferences does not guarantee recommendations while verified bank evidence is insufficient; the scoring engine/configuration are unchanged.

Historical missing addresses remain NULL when left unchanged; a supplied address follows the original registration validation rules. Unsupported legacy selections remain in the database/history. Unknown internal canonical IDs are shown as unresolved selection labels in Profile rather than guessed bank/service names. Missing ratings are N/A with no artificial zero bar; missing timestamps are Date unavailable.

Dialogs/password visibility need JavaScript. The existing server profile update endpoint and questionnaire remain in place. Native HTML dialogs follow the application's current Bookmarks modal pattern, with no new Bootstrap JS dependency. Page-specific CSS provides the existing responsive grid/Soft UI conventions.

Responsive testing uses installed desktop Edge/Chrome and viewport emulation, not physical phone or Safari/Firefox certification. Repeatable test browsers block external HTTPS, including the application's existing remote Remix font, so offline captures may omit icon glyphs. The same existing icon library/assets are reused; no new library or paid service was added.

After a local Flask restart, users may need to sign in again when the existing configuration generates a fresh signing key. No real password or account was changed by validation.
