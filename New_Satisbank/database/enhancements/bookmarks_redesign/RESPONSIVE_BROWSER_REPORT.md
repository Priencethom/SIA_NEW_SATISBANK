# Responsive browser validation

Completed 2026-11-28 (Asia/Taipei).

Five required viewports: 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. Installed Edge and Chrome were used with fresh temporary browser profiles.

80 screenshots: 20 historical before; 40 after empty/populated bank/comparison states; 20 after white removal dialogs. All after populated fixtures have an explicit isolated-test footer. Before images also use isolated accounts, identified as Bookmark Test Account. Screenshots are references for layout, not public banking/research evidence.

Desktop summary cards sit side by side. Bank grid uses three columns where width permits, two at smaller desktop/tablet widths and one on mobile; comparison cards use two columns or one as needed. Tabs remain accessible, long names wrap, actions align at card bottoms, main surfaces are pure white and no horizontal overflow occurs. Native white dialogs fit tested viewports and support Cancel/Close/Escape/focus handling.

[360 responsive checks](validation/after_browser.json), [50 browser interactions](validation/browser_interactions.json), [browser versions/local origins](validation/supplemental_results.json), [screenshot inventory](screenshot_inventory.csv). Third-party icon font is blocked in repeatable offline captures; existing local logos and main styling are loaded. No physical-device claims are made.
