# Change Password validation

Completed 2026-11-28 (Asia/Taipei).

The separate white modal contains Current Password, New Password and Confirm New Password. Each has an independent accessible visibility button. Default/closed/completed values are empty and hidden; toggles preserve values while the dialog is open and reset on close.

Server checks current password, required fields, existing 15-256 character policy, predictable values, matching confirmation and current-password reuse. The original change_password function/hash verification/generation and session-renewal functions are structurally unchanged. The UI displays this same policy; no new complexity/scoring policy was invented.

Tests confirm invalid changes retain the old hash, valid changes produce a verifiable secure hash, old credentials fail, new credentials work and other sessions are invalidated. Forced commit failure rolls back the update. Cancel/close never submits a change. Profile GET cannot change a password.

[Actual functional checks](validation/functional_results.json), [independent visibility and actual browser update](validation/browser_interactions.json).
