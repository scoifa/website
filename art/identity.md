# SCOIFA website identity

Use **SCOIFA** for the short name and **Student Computing and Open Infrastructure
For All** for the expanded name. The wordmark is the name in bold system
monospace. Its sources are the [homepage](../public/index.html), the
`.wordmark` rule in [the stylesheet](../public/style.css), and the
[share card artwork](share-card.html). The artwork and wordmark use the
repository’s [MIT license](../LICENSE).

- Use system monospace for the wordmark and site headings. Use system sans
  serif for reading text. Keep spelling and letter case consistent.
- Use paper `#f2f5fa` behind ink `#18263d` for body copy. Their contrast ratio
  is 13.89:1. Blue `#153fa4` links on paper measure 8.43:1. White text on
  the same blue measures 9.21:1. Keep links underlined in paragraphs and
  preserve the visible focus outline.
- Keep the wordmark as searchable text on the site. At 320 CSS pixels the
  name fits on one line, and navigation can wrap beneath it. For monochrome
  or forced colors, keep the complete name in the system text or link color.
  Underlines, labels, and focus cues carry the meaning if colors change.

The share card is a separate 1200 × 630 PNG. Export it from the source at
that viewport size and device scale 1. Keep the expanded name readable in
the card and describe it in `og:image:alt` on pages that share it.
