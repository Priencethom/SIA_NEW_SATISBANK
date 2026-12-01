# Responsive browser validation

Completed 2026-11-28 (Asia/Taipei).

Required sizes: 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. Installed Edge and Chrome are tested with fresh profiles and isolated existing/prospective account records.

93 screenshots: 30 before; 60 after complete/edit/password states; three detailed Personal Information / Banking Preferences / Account Settings captures. All screenshots use fictional test accounts. After full-page images include an isolated-test footer. Dialog/password screenshots always have empty password fields.

Desktop overview is horizontal, Personal Information has two columns/full-width address, preferences use wrapping tags and three importance columns. Tablet adjusts columns; mobile stacks fields/tags/actions and importance bars. Native white modals fit the available width, scroll vertically if needed, trap focus and support Escape. Long name/email/address cases pass at all five sizes. No horizontal overflow was found.

[400 responsive checks](validation/after_browser.json), [61 real browser checks](validation/browser_interactions.json), [actual browser versions/local origins](validation/supplemental_results.json), [screenshot inventory](screenshot_inventory.csv).
Existing remote icon font is blocked in repeatable offline browser captures; the application still reuses the existing Remix library. No physical phone, Safari or Firefox certification is claimed.
