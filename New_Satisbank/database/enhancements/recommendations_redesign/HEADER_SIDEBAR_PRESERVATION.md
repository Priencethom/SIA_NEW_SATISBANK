# Shared shell preservation

The original shared header/sidebar templates, CSS, base templates, shared JavaScript and logo assets match their pre-enhancement hashes exactly. The user profile shortcut and notification controls are unchanged. Dashboard, Bank Profile, Comparison and Analytics source/assets are unchanged.

Before/after captures match Existing, Prospective and Guest contexts at all five requested sizes. Header/sidebar DOM and computed font/background/color/x/y/height remain equal after normalizing only the expressly requested Recommendations purpose text. The route now supplies “Discover banks that match your banking needs and preferences.” through the existing header interface; it does not edit the component.

Expanded content sometimes adds a natural 15px desktop scrollbar. Image comparison uses the common content boundary and records exact equality separately from minor rasterization variation. The left description region is excluded from header image comparisons because its text was explicitly required to change. The full sidebar and right notification/profile regions are compared; exact raw differences and maximum channel deltas are in validation/header_sidebar_preservation.json. A supplementary 32/255 rasterization tolerance never replaces mandatory exact source, DOM, style and geometry checks.

All affected files remain UTF-8 without BOM. The prior encoding-fix guard passes across the complete live template set. No literal mojibake/BOM characters were hidden, and no new shared layout rule was added.
