# Browser testing results

Microsoft Edge headless with a fresh temporary browser profile. No personal browser session data was used or preserved.

Viewports: 1366×768 desktop, 768×1024 tablet, 390×844 phone, 360×800 small phone.

Final result: 59 checks passed, 0 failed. The initial before-image pass also passed 16 checks.

Checks cover horizontal overflow, scrollable registration card, field order, password visibility, password confirmation feedback, strength guidance, three profile sections, keyboard focus, email-change password requirements, edit/password forms, an actual profile-save submission, persistence after reopening, and Cancel navigation.

Screenshots: screenshots/before/ (8) and screenshots/after/ (16). Profile screenshots capture full page content; registration captures the viewport to show the split layout and scrollable card.

External HTTPS font/icon resources were blocked in this isolated browser run. Local layout and functionality passed; icons relying on the existing CDN may appear blank in screenshots. Chrome, Firefox, Safari and a dedicated screen-reader audit were not run.

Post-deployment rerun: validation/post_deployment_browser_results.json. Preparation results and validation/browser_before.json are retained. All 59 post-deployment checks passed.
