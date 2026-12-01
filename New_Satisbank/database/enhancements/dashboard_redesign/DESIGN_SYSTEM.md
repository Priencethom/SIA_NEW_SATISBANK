# Dashboard Soft UI reference

Reference inspected: existing login, registration and shared authentication styles; current application header/sidebar and module templates.

| Token | Existing value | Dashboard purpose |
|---|---|---|
| Primary | #075cff | Compare/Profile actions, progress highlights, focus |
| Secondary | #073283 | Supporting links, icons, labels |
| Accent | #99bdff | Preserved reference token; no additional palette introduced |
| Background | #e9eef6 | Dashboard background and recessed inputs |
| Card | #f0f4fa | Soft raised card surfaces |
| Text | #102442 | Headings and primary values |
| Muted | #556984 | Explanations and sample labels |
| Border | #ccd7e7 | Subtle table separators |
| Shadow | #b7c2d1 | Neutral soft shadow |
| Highlight | #ffffff | Upper-light highlights and logo surfaces |

Shadows use reduced-opacity versions of these existing colors. Raised cards use opposing soft shadows; fields, chart tracks and secondary panels use shallow inset shadows. Corners range from 10px on small assets to 20px on large desktop cards. Controls have 44px minimum target height. Typography inherits the existing Inter/Arial stack. Spacing uses 12–26px groups and a responsive outer gutter.

Primary white-on-blue and dark/muted text-on-neutral color pairs are checked against WCAG AA normal-text contrast in validation/color_contrast.json. Focus outlines are blue, three pixels wide and offset from the control. Hover and pressed styles are subtle; reduced-motion preference removes the button transition.

All styles begin with .dashboard-content; the original header/sidebar color, dimensions, typography, layout and interactions are untouched.
