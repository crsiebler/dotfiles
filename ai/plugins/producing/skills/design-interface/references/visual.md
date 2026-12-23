# Layout and visual detail

## Make the reading order visible

- Start with the real title, key value or product image and one clear next
  action per decision. Keep secondary actions available. In a dense tool,
  preserve useful comparisons and keyboard shortcuts. A landing page can
  give more space to the main action and a concrete product example.
- Trace leading edges through title, copy, fields and actions. Remove stray
  offsets. Align mixed sizes such as a price and billing interval on their
  text baseline. Center the visible mass of asymmetric glyphs such as Play
  optically inside a stationary target. Try `display: flex` with
  `align-items: baseline` for the price and `transform: translateX(15%)`
  on a right-pointing Play glyph. Adjust for built-in SVG whitespace.
  Extend active-row backgrounds with a positioned pseudo-element so icons
  and labels never jump. Check right-to-left layouts.
- Prefer existing spacing tokens. Without a scale, try 4, 8, 16, 24, 32 and
  48 CSS px. Give a screen a few recurring roles, for example 8 within a
  field, 16 between peers and 32 between sections. Put more space before a
  heading than between it and its content. Check recurring edges on a grid,
  allowing exceptions for text metrics, borders and optical alignment.
  Try an 8 px overlay. Compare 8–12 px of padding around a 16 px label
  with 32 px of space around a 48 px title. For stacked text try the smaller
  line's height as the gap. A section heading might use `margin-block: 48px 8px`.
- Size padding with type and density. Start with a label line box near half
  the button height and more inline than vertical padding. Preserve a useful
  hit area. Stack adjacent actions or allow growth for translation and zoom
  before shrinking type, clipping copy or forcing a single line. For example,
  a 20 px line plus `padding: 10px 20px` yields 40 px before borders.
  Set comfortable minimum target dimensions independently. Compare a larger
  primary action on a landing page with the same control in a dense toolbar.
- For a stable full-height mobile section try `min-height: 100svh`. Use
  `100dvh` when the layout should track browser chrome. Allow growth for
  content. Inspect the widest child if the page scrolls sideways. For long
  URLs in a flex item, try `min-inline-size: 0` and `overflow-wrap: anywhere`
  before clipping anything. Check with the on-screen keyboard open.

## Typography that survives real data

Use sentence case and reserve emphasis for meaningful
differences. Check unusually long names, units, negative values and large totals.

Try `text-align: start` and `font-weight: 400` on paragraphs, `line-height: 1.1`
and `text-wrap: balance` on short headings. Check accents, small text and
fallback fonts. Increase the weight if fine strokes disappear.
For decorative opening quotes use `hanging-punctuation: first` where supported
and leave room in the margin.

Use consistent locale-aware precision. Reserve width for realistic changes
in digit count. Keep the underlying value selectable and unchanged.
Use `text-align: end` and `font-variant-numeric: tabular-nums` for amounts,
`font-variant-numeric: slashed-zero` for identifiers. Confirm the actual font
supports the features. Tabular digits alone cannot reserve an extra digit.

## Simplify surfaces while preserving meaning

1. Separate groups with space, then a subtle background shift. Keep a single
   separator at a given boundary when scanning benefits. Inset row rules to
   the text after an icon. Try aligned columns and horizontal rules before a
   full grid. Retain stronger guides where dense comparisons require them.
   Compare a 24 px gap or a surface one shade lighter (zinc 900 on 950).
   Derive the rule's `inset-inline-start` from row padding + icon slot + gap,
   for example 16 + 24 + 16 = 56 px. Omit the last line by the card edge.
2. Try a low-alpha foreground tint for decorative hairlines (6–8% in one
   dark example). Essential control edges, selected states and keyboard focus
   need distinct, tested treatments. Compare `border-color: rgb(0 0 0 / 12%)`
   on light surfaces. Check the [composited contrast](checks.md) separately
   for input boundaries needed to identify a field.
3. When elevation explains layering, combine a tight contact shadow with a
   softer ambient one. Tint toward the surface on colored backgrounds.
   One example is `box-shadow: 0 1px 1px #0001, 0 4px 8px #0001, 0 16px 32px #0001`.
   See [motion](motion.md) for changing elevation during a press.
   Remove shadows that compete with focus or imply a static area is clickable.

## Calculate concentric corners

Measure the actual inset `d` from the parent's outer edge to the child's
outer edge. For equal gaps, concentric arcs share a center when
`inner radius = outer radius − inset`. With only border and padding between
them, `d = border + padding`. Solve the other way for a fixed button radius
with `padding = outer radius − inner radius − border`. A 12 px card with 4 px
padding gives 8 px without a border or 7 px with a 1 px border.

```css
.card {
  --outer: 12px;
  --border: 1px;
  --pad: 4px;
  border: var(--border) solid currentColor;
  padding: var(--pad);
  border-radius: var(--outer);
}
.card > .inset {
  border-radius: max(0px, var(--outer) - var(--border) - var(--pad));
}
```

Use the tight rule only for paired edges. Include any extra offset once.
For unequal gaps subtract the horizontal and vertical insets separately from
the corresponding radii, using elliptical corners where appropriate. Measure
the rendered curves if the box constrains the specified radii.

For a wider gap the child reads independently. Reel 14 suggests an optical
floor and a return to the component token. One linear implementation for a
rounded family with parent radius `R > 0` and usual child radius `B ≥ R/2` is

```text
d ≤ R       r = max(R − d, R/2)
R < d < 2R  r = R/2 + (B − R/2) × (d − R) / R
d ≥ 2R      r = B
```

With `R = 12` and `B = 8`, insets of 5, 12, 18 and 24 px give 7, 6, 7 and
8 px. The floor trades exact concentricity for a rounded appearance.
Preserve intentional square or pill shapes and smaller component tokens.

## Give color a job

### Three-color rule

Choose the primary action before assigning colors. Use two harmonious base
colors with enough contrast for reading. Reserve the third color for the
primary CTA alone. [Reel 7](sources.md) illustrates these combinations.

| Surface | Ink for text and icons | Primary CTA accent |
| --- | --- | --- |
| Cream | Ink black | Burnt orange |
| Navy | White | Hot pink |
| Charcoal | Sand | Electric blue |

On a pricing page, “Start trial” can repeat above and below the plan table.
Both instances represent the same action. Give “Compare plans” an outline
in the ink color. Use base shades for cards, dividers and selected rows,
underlines for inline links and a checkmark for selection. Keep the accent
off badges, navigation, illustrations and decorative gradients. Leave it
unused on screens without a primary CTA.

These are three palette roles. Derive tints and shades for depth and
interaction states. Keep accent variants on the CTA through hover and
press. Keep focus, status, destructive actions and data categories
independent of the CTA accent. Preserve system overrides and pair
meaningful colors with text, icons or shapes.

### Brand and appearance

Tune neutrals to the brand and reduce glare in dark themes.
For example, compare `hsl(222 80% 56%)` and `hsl(222 86% 78%)`. Try a
related dark ink on a warm fill and lower brand saturation in dark mode.
Test both themes independently, including text on tints and chart labels.

Share role names and contrast targets across products. Let each product
choose its palette. Preserve locked artwork. For a fixed green and yellow
logo, for example, try a light canvas, deep green ink and a yellow primary
CTA with a dark label. Check the face against the canvas as well as the
label against the face. Add a contrasting edge if needed.

When a screen feels generic, compare two directions using the same real
content. Vary type, density or imagery deliberately. Remove redundant
eyebrows, pills, numbered sections, decorative charts, faux code, repeated
boxes and gradients when they carry no information. Question automatic
section numbers, all-caps subtitles, decorative diagrams, extreme negative
tracking, repeated italics and monospaced labels. Retain meaningful tags,
data and established brand choices. Check the page title and share preview
for public pages when in scope.

## Optional material effects

- **Gradient.** Soften abrupt fades with intermediate stops. For visible
  banding, try a static tiled SVG with `feTurbulence` as the background of
  an absolutely positioned pseudo-element. Use `content: ""`, `inset: 0`,
  `pointer-events: none`, `opacity: .15` and `mix-blend-mode: overlay`.
  Isolate the positioned parent with `isolation: isolate` and layer the
  content above the grain. Compare at normal size with the layer off.
- **Glass.** Start with a legible solid panel. On supported targets, use
  an SVG filter with `feTurbulence type="fractalNoise" result="n"` feeding
  `feDisplacementMap in="SourceGraphic" in2="n"`. As a starting point try
  `baseFrequency=".05"` on the noise and
  `scale="4" xChannelSelector="R" yChannelSelector="G"` on displacement.
  Reel 5 uses
  `backdrop-filter: url(#lg) blur(3px) saturate(180%)` with filter ID `lg`
  and `box-shadow: inset 0 1px 0 #ffffff5c` on a translucent surface.
  Verify [backdrop filtering](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter)
  on real targets. Keep text sharp. Restore solid fill for poor support,
  busy imagery, reduced transparency or scrolling cost.
- **Overflow.** Try showing 32% of the next card or fading the clipped edge.
  With content hidden on both sides, reel 1 uses
  `mask-image: linear-gradient(90deg, #0000, #000 15% 85%, #0000)`.
  Make each end opaque when reached. Remove masks when content fits or
  focus would be obscured. Scroll focused items fully into view and offer
  explicit navigation.
