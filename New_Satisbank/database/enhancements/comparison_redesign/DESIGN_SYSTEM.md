# Comparison design reference

Pure white cards (#FFFFFF), canvas #F4F6FA, primary #0052CC, dark slate #102442, muted slate #556984, rules #CCD7E7 and low-opacity #B7C2D1 shadows reuse the approved Bank Profile system. Typography inherits the application's existing stack. Card corners are 16px, input/button corners 10px, controls at least 42px high.

Main cards never use status-colored or tinted backgrounds. Only recessed inputs, small progress tracks and compact flags use supporting surfaces. Primary actions have visible focus and pressed states.

Flag accents/backgrounds are the requested:
- Best: #16A34A / #E8F5E9
- Alternative: #D97706 / #FFF7E6
- Less Suitable: #DC2626 / #FEE2E2
- Insufficient Data: #64748B / #F1F5F9

Labels remain dark slate for readable contrast. Tooltips are white, compact, fixed-position and constrained to viewport edges. Flags use a separate row above the name, avoiding overlap.

Chart series use existing #0052CC, #073283 and #556984, with bank names/values in addition to color. There is no verified existing teal CSS token to reuse, so no new chart accent is introduced.

The local Bootstrap grid excerpt is copied under a Comparison-specific namespace with the existing MIT license. No global Bootstrap reset/JS/CDN dependency is added. All new selectors begin with .comparison-content. Header/sidebar, Dashboard and Bank Profile CSS are unchanged.

Actual contrast results are recorded in validation/color_contrast.json. Responsive screenshots cover all five requested sizes, with two-/three-bank layouts, controlled table scrolling and mobile tooltip support.
