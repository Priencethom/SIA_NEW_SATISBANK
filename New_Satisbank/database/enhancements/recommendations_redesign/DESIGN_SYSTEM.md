# Recommendations design system

Only the Recommendations main subtree uses the new rules. All selectors, including the small Bootstrap 5.3.3 grid excerpt, are scoped to .recommendations-content. The header/sidebar, shared styles, Dashboard, Bank Profile, Comparison and Analytics are preserved.

| Element | Color / treatment |
|---|---|
| Main cards | #FFFFFF |
| Canvas / recessed controls | #F4F6FA |
| Royal blue | #0052CC |
| Dark / muted slate | #102442 / #556984 |
| Borders | #CCD7E7 |
| Coverage teal | #0F766E |
| Match / partial / confirmed-nonmatch icons | #16A34A / #D97706 / #DC2626 |
| Elevation | Existing-style paired outer and subtle inset shadows |
| Corners | 16px main cards; 8–12px controls |
| Font | Existing Inter/Arial/Helvetica stack |

No existing reusable teal token was found in the inspected Dashboard/Bank Profile/Comparison CSS. The requested teal coverage treatment is therefore implemented as a Recommendations-local #0F766E variable. Royal blue/slate/canvas/elevation follow those references. Status colors accent icons, with readable dark text labels; they are not tinted main-card backgrounds.

The requested title and purpose are supplied through the unchanged shared header. The summary groups saved choices and expandable importance/access/history rather than duplicating the questionnaire. Filters use recessed controls; cards distinguish blue preference match, teal weighted coverage and separate actual research ratings. Existing bank logos are reused by canonical mapping; unavailable logos use a neutral bank icon. There are no gradients/animations/new logos in this redesign.

Large screens support two bank columns; detailed cards switch to one column when cramped. Mobile stacks fields, uses compact score rows and touch-friendly buttons, and keeps comparison controls in normal flow so they cannot cover content. Tables are unnecessary here. Reason/evidence details expand on demand.

Information buttons support hover, focus, click/touch and Escape, with associated tooltip descriptions kept within card/viewport bounds. Native labels, progress semantics, keyboard focus, aria-pressed bookmark state and polite loading/action announcements supplement visible text. No status relies only on color. Existing component icon markup is preserved; the inherited browser harness blocks external font/icon requests, so some screenshot icons are absent despite unchanged production markup.
