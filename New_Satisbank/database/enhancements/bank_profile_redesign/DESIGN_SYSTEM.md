# Bank Profile design system

The current Dashboard was inspected for typography, spacing, shadows, card structure and data states. Its actual blue/background/surface values differ from the explicit values in this Bank Profile request. The explicit page colors take precedence on Bank Profile only.

| Element | Bank Profile value | Basis |
|---|---|---|
| Royal blue | #0052CC | Explicit Bank Profile request |
| Canvas | #F4F6FA | Explicit Bank Profile request |
| Main cards | #FFFFFF | Explicit pure-white requirement |
| Primary text | #102442 | Existing Dashboard dark slate |
| Secondary text | #556984 | Existing Dashboard muted slate |
| Rules/tracks | #CCD7E7 / #F4F6FA | Existing slate / requested canvas |
| Shadow | #B7C2D1 with opacity | Existing Dashboard shadow |
| Highlight | #FFFFFF | Existing Dashboard highlight |

No unrelated accent color is introduced. A verified status is expressed in text; there is no need to invent a green status while current evidence is absent.

Main cards are white with 16px corners and restrained opposing shadows. Controls use 10px corners and shallow inset shadows. Controls are at least 42px high. Five rating cards align in a desktop row where space permits; labels/sample notes remain visible. Native meters and textual values describe the actual scale. Royal-blue radar fill uses only low-opacity #0052CC.

Selected bank cards retain white backgrounds with a blue outline and check mark. Focus outlines use three-pixel blue strokes and offsets. The scrollable directory keeps headings/search outside the scrolling list.

All new rules, including the vendored Bootstrap grid excerpt, are prefixed to .bankProfile-content. No :root/body/header/sidebar override or Bootstrap global reset exists. Existing shared header, sidebar, Dashboard and application layout files remain intact.

Contrast for blue/white and slate/white or canvas pairs is calculated in validation/color_contrast.json. The new app source files are UTF-8 without BOM, with no stray mis-encoded markers.

Bootstrap 5.3.3 source metadata is in bootstrap_source.json and the permission notice is in BOOTSTRAP_LICENSE.txt. Only .row, .row > *, .col-12, .col-lg-3 and .col-lg-9 are vendored as page-scoped rules. There is no external runtime request for Bootstrap.
