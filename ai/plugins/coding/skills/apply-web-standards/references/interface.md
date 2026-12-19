# Browser interfaces

Use the matching parts of `design-interface` for visual decisions, formulas,
motion recipes and checks. Apply them through the existing design system.
Stay within the caller's scope. A design example alone establishes no defect.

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

For authorized rendered checks exercise narrow and wide layouts, keyboard
activation, rapid reversal and reduced motion as applicable. Reuse the
caller's evidence. In source-only work identify what needs rendering.
