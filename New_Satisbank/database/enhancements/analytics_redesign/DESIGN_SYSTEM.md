# Analytics design system

Only the main Analytics subtree changed. Shared header, sidebar, logo and navigation files retain their baseline hashes. Dashboard and Bank Profile supplied the compact white Soft UI reference; their files were not edited.

| Element | Implementation |
|---|---|
| Canvas | #F4F6FA |
| Every main card | #FFFFFF |
| Royal blue | #0052CC |
| Supporting existing blue | #073283 |
| Body / muted slate | #102442 / #556984 |
| Border / tracks | #CCD7E7 / canvas |
| Sentiment segments/icons | #16A34A / #D97706 / #DC2626 |
| Corners | 16px main cards, compact controls |
| Elevation | Soft paired outer shadows and inset input/meter tracks |
| Typography | Existing Inter/Arial/Helvetica stack |
| Layout | Scoped Bootstrap 5.3.3 grid excerpt, native CSS grids |

No existing teal CSS token was found in the inspected Dashboard/Bank Profile implementation. Existing secondary blue and slate are reused instead of inventing a purported existing teal token. Sentiment accents are confined to icons/chart segments; their text remains readable dark slate. All main cards and small sentiment statistic cards stay white. No global Bootstrap reset, external chart library, new font dependency, motion sequence or unrelated module override was introduced.

Desktop: four filters, four overview cards and five metric cards where space permits. At narrower widths metrics wrap; mobile uses stacked filters, two-column KPI/metric grids and a full-width last metric. Table overflow belongs to its own labelled focusable region. Complete bank bars and app-review groups have bounded internal scrolling. Five viewport sizes were checked: 1920×1080, 1366×768, 768×1024, 390×844, 360×800.

Form controls retain native keyboard behavior, labels and a blue focus outline. Chart bars expose exact counts and percentages in text and keyboard-focusable labelled tooltips. Loading announcements use a polite screen-reader status; fetch errors become visible with a working retry control. No routine toast notifications were added.

The shared header is reused for Analytics and its requested description; the component is untouched. Removal of the old Analytics template BOM eliminates an 18px blank line on mobile. Longer content can add a native 15px scrollbar. Those presentation effects and measured rasterization variation are documented in HEADER_SIDEBAR_PRESERVATION.md.
