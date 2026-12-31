# Browser interfaces

Use the matching parts of `design-interface` for visual decisions, formulas,
motion recipes and checks. Apply them through the existing design system.
Stay within the caller's scope. A design example alone establishes no defect.
When the affected UI uses Tailwind, apply the [Tailwind guidance](tailwind.md)
to translate those decisions into the project's tokens, utilities and variants.

## Layout and visual details

- Map spacing, type, radii, elevation and easing to existing tokens or scoped
  CSS custom properties. Derive nested radii from the actual border and
  padding on the same edges. Check the computed values at each density.
  Account for extra wrappers before applying the concentric calculation.
- Use Grid for aligned tracks and Flexbox for groups that can wrap. Check
  which child sets the minimum width before trying `minmax(0, 1fr)` on a
  track or `min-inline-size: 0` on an item. Preserve essential content and
  reachable actions at zoom. Allow long translations to reflow.
- Use a minimum block size for growing content. Choose `svh` for a stable
  mobile section or `dvh` when it should track browser chrome. Check the
  viewport with the keyboard open and focused fields near sticky actions.
- Inspect the loaded font and fallback. Reserve room for the widest formatted
  amount, align baselines and use tabular figures where supported. Adjust an
  asymmetric SVG inside its target without moving the target or focus ring.

## Color schemes and theme switching

- Keep brand values in the app. Map each theme to shared semantic CSS
  properties and override foregrounds and backgrounds together. Include
  native controls, dialogs and portals. Set CSS `color-scheme` to match
  the resolved mode. Switch paired colors immediately unless intermediate
  contrast is verified. Raised faces can still animate shadow and movement.
- Keep one preference owner. Reuse the existing selector, cookie or account
  setting. For a new binary control, use a persistent `<button type="button">`
  with a stable accessible name such as “Dark mode”, `aria-pressed` reflecting
  the active mode, visible focus and a discernible state. Use a labeled
  choice control for System, Light and Dark. Preserve high-contrast overrides.
- Honor a valid explicit choice first. Otherwise follow
  `prefers-color-scheme` unless the product specifies a default. React to OS
  changes only while following the system. With local storage, namespace the
  key, handle denied reads and writes, retain changes in memory and sync
  other tabs on change or removal. Clean up listeners on unmount.
- For server rendering, align first paint and hydration with the same
  preference rules. Use an existing server-readable preference or a CSS
  system fallback and the project's CSP-compatible early initialization
  when needed. Preserve focus, scroll position and drafts. Avoid remounting
  the page or masking hydration errors. Check first paint before client effects.
- For apps already using `@crsiebler/ui`, verify the installed theme API.
  Where supported, use one `ThemeToggle` with a site-specific `storageKey`
  or have the existing owner set `data-dls-theme` on the document element.

## Automated contrast tests

1. Use the existing test runner. Exercise shared defaults and each
   consumer's actual CSS or exported tokens, including local overrides.
   Enumerate supported modes and real foreground/background pairs for
   text, links, fields, status, focus and resting, hovered, pressed and
   selected controls. Fail on missing roles or unresolved values.
2. Compare WCAG relative luminance ratios before rounding. Require 4.5:1
   for ordinary text, 3:1 for qualifying large text and 3:1 against adjacent
   colors for essential control boundaries, state cues and focus indicators.
   Respect applicable exceptions and stricter project targets. Composite
   alpha over the actual backdrop first. For gradients and imagery check
   the weakest region under the content. In projects using
   `@crsiebler/design-tokens`, confirm the installed `contrastRatio` API
   before using it for opaque sRGB `#RRGGBB` pairs.
3. Report theme, component, state, roles, resolved colors, measured ratio
   and threshold on failure. Include a known failing pair to check the
   assertion. For example, 4.499:1 fails ordinary text even if displayed
   as 4.5. Keep these checks in the regular test suite.
4. In authorized browser tests, exercise actual overrides and interactive
   states across supported themes at narrow and wide sizes. Check keyboard
   activation, focus retention, first paint, reload, OS changes, blocked
   storage and cross-tab behavior where applicable. Check forced colors
   and reduced motion. Supplement automated scans with rendered checks for
   gradients, transient states and overlays. Report uncovered cases.

## Select fields and option lists

Start with a labeled single-choice `<select name="…">` and ordinary
`<option>` elements. Style the field to match adjacent inputs and keep
one native indicator. A styled field or `appearance: none` alone cannot
ensure a styled [system options list](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/option#styling_with_css).
Keep the system picker where the platform experience is preferred.

For [customizable selects](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms/Customizable_select),
opt in on both the field and its picker. Scope this example to a single
dropdown class, excluding multiple selects and visible list boxes. Replace
fallbacks with project tokens and retain the browser's checkmark and chevron.

```css
.choice {
  display: block;
  max-inline-size: 100%;
  min-block-size: 2.75rem;
  padding-inline: .75rem;
  border: 1px solid var(--field-border, GrayText);
  border-radius: var(--field-radius, .5rem);
  background-color: var(--surface, Canvas);
  color: var(--ink, CanvasText);
}
.choice:focus-visible { outline: 2px solid Highlight; outline-offset: 2px; }
.choice:disabled { color: GrayText; }
@supports (appearance: base-select) and selector(select::picker(select)) {
  .choice, .choice::picker(select) { appearance: base-select; }
  .choice {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: .5rem;
  }
  .choice::picker(select) {
    max-block-size: min(18rem, 50dvh);
    overflow-y: auto;
    padding: .25rem;
    border: 1px solid var(--field-border, GrayText);
    border-radius: var(--field-radius, .5rem);
    background: var(--surface, Canvas);
    color: var(--ink, CanvasText);
    box-shadow: 0 1px 3px #0002, 0 8px 24px #0002;
  }
  .choice option { padding: .625rem .75rem; overflow-wrap: anywhere; }
  @media (hover: hover) and (pointer: fine) {
    .choice option:enabled:not(:checked):hover {
      background: var(--hover-fill, color-mix(in srgb, currentColor 8%, transparent));
    }
  }
  .choice option:checked {
    background: var(--selected-fill, Highlight);
    color: var(--selected-ink, HighlightText);
  }
  .choice option:focus-visible { outline: 2px solid currentColor; outline-offset: -3px; }
  .choice option:disabled { color: GrayText; background: transparent; }
  @media (prefers-reduced-motion: no-preference) {
    .choice:open::picker(select) { transition: opacity 160ms ease-out; }
    @starting-style { .choice:open::picker(select) { opacity: 0; } }
  }
}
```

Test the actual popup on supported browsers and the native fallback on
other targets. Check contrast, forced colors, scrolling, keyboard and touch,
form submission, validation and reset. A closed-field screenshot proves
little about the open list.

When consistent rendering across required targets or filtering is essential,
reuse a tested accessible select or combobox from the project. Preserve
labeling, expanded state, keyboard navigation, typeahead, selection,
dismissal, focus, disabled behavior and form semantics. Check against the
[combobox patterns](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/).
Avoid replacing a native control with an untested menu for decoration.

## Controls and transitions

- Start with native controls and persistent labels. Keep focus, hit testing
  and activation on one stable element. Style its face or decorative glyphs
  for pressed depth and state swaps. Keep `:focus-visible` discernible even
  when shadows disappear in forced colors. Restrict optional hover effects
  to capable pointers. Preserve touch and keyboard equivalents.
- Separate activation, pending work and confirmed results. Keep one accessible
  status through a visual swap. On failure restore an actionable state and
  preserve safe input. Reconcile stale requests and cancel superseded timers.
- Reserve the icon slot before the swap. Transition only the intended
  properties. Apply temporary blur to decorative glyphs when it helps the
  crossfade. Keep text sharp. For jitter inspect geometry, layout and paint
  before trying temporary layer hints. Profile on a representative target.
- Make the resting state correct without animation. Gate optional effects
  with `prefers-reduced-motion`. A cancelled transition or absent
  `transitionend` must leave focus, semantics and actions usable.

## Paired raised actions

Share per-state edge and shadow tokens between raised and raised-outline
variants on the same surface. Apply them to the moving face. Compare
computed `box-shadow` layers (color, offset, blur and spread), transform
and individual translate values in equivalent resting, hovered and pressed
states. Check both themes and button-styled links. Keep the target still,
use fill or border for hierarchy and preserve visible feedback when
reduced motion removes travel. Exclude disabled controls from lift and press.

## Scroll-responsive app bars

Use one scroll state to drive the collapsing row. For example, transition
a grid track from `1fr` to `0fr` with a clipped, zero-minimum-height child
and put vertical padding on a wrapper nested inside that child. Keep the
grid child itself free of padding and borders. Let content set the expanded
height. Keep persistent navigation in flow and elevation independent of
position. Avoid a second offset or spacer that leaves a gap.
Accumulate directional travel to filter jitter, reset at the top and
reverse from the current position. Keep focusable content reachable,
revealing it on focus and keeping it open during keyboard use. Verify
wrapped labels, slow scrolling, rapid reversal, zero collapsed height,
flush navigation and immediate reduced-motion changes.

## Carousel slide pickers

For a group of dot buttons use native `type="button"` controls with
descriptive names such as “Go to slide 2 of 5”. Set `aria-current="true"`
on exactly the displayed slide's control. Keep it synchronized after
swipes, navigation and autoplay. Preserve focus and provide pause controls
for auto-rotation. Respect reduced motion. Use a generous target (for
example 44px square) around each visible marker. Test that the active fill
and inactive ring each reach 3:1 against adjacent surfaces in every theme.
Check the rendered backdrop, including image overlays, and distinguish
selection by more than color. Verify keyboard activation and focus visibility.

For authorized rendered checks exercise narrow and wide layouts, keyboard
activation, rapid reversal and reduced motion as applicable. Reuse the
caller's evidence. In source-only work identify what needs rendering.
