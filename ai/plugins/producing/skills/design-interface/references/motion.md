# Motion and feedback

Decide what must be understood when all motion is removed. Give each effect
one job, such as showing origin, direction, change or confirmation. Prefer
instant updates for repeated operations, arrow-key navigation and dense tools.
For reduced motion, skip nonessential travel, scaling, oscillation, blur and
stagger. Preserve the same content, focus, feedback and available actions.

## Choose by interaction

| Situation | Starting treatment | Check |
| --- | --- | --- |
| Press | A small inward scale, for example 0.97 over 150 ms, then release. Keep the hit area fixed. | Dragging off or cancelling resets the visual. A press never certifies success. |
| Popover | Emerge near full size (0.95–0.97) from the actual trigger edge with a short fade. Recalculate origin if placement flips. | The first action is available immediately. Rapid reversal leaves no orphan layer. |
| Tooltip group | Delay the first incidental hover. During a short handoff between peers, reveal the next promptly without replaying the entrance. | Keep keyboard descriptions available, dismiss on Escape and reset the group after leaving. |
| Step change | Carry direction through forward and back, respecting reading direction. Expand an existing item in place for a detail view. | Preserve context and return focus. Avoid presenting old and new controls together to assistive technology. |
| Save or toggle | Swap an icon in a stable slot, draw a check or briefly pulse after success. Keep a persistent text or semantic state. | Test rejection and retries. Do not announce every animated digit or frame. |
| Loading | Reserve the final footprint. Use a static placeholder for a meaningful delay and replace it with the result. | Avoid a flash on fast responses. Expose status once and keep existing content usable when refreshing. |
| Validation | Prefer an inline explanation and visible field state. A brief cue may reinforce the error. | A shake or red border alone is insufficient. Never make correction wait for animation. |
| Drag or carousel | Track direct manipulation, increase resistance at an edge and settle using release velocity. | Respect bounds and native scrolling. Offer buttons or another non-drag path. |
| Theme change | Switch related colors together. Suppress mismatched decorative transitions during the change. | Text, icons and focus remain distinguishable throughout. Preserve unrelated motion settings. |

## Choose timing by distance and frequency

Acknowledge input immediately, independently of network speed. Reels 9 and 20
use 400 ms as a response heuristic. Measure time to **first feedback** separately
from animation duration and time to completion. Never delay a real result.
Reverse, cancel or retarget from the current position. Update semantic state
independently of animation completion.

- **Fast start, soft landing.** Use ease-out. CSS `ease-in` starts slowly.
  Reel 1 shows `transition: transform .4s cubic-bezier(.22, 1, .36, 1)`.
  Keep the curve and try 180 ms for a short move. Reel 8 contrasts 400 with
  180 ms. For frequent controls prefer 150–200 ms, usually under 300 ms,
  or instant updates for repeated navigation.
- **Enter or dismiss.** Reel 8 compares `ease-out 300ms` with a slower start.
  For a dialog, reel 12 goes from `opacity: 0` and `scale: .97` to 1 over
  `250ms cubic-bezier(.32, .72, 0, 1)`. A popover can start at .95.
  Use `transform-origin: top left` for a panel aligned below the trigger's
  left edge, `bottom left` above, and mirror for right alignment. Recompute
  on collision flips. A toast can enter with `translateX` over 300 ms using
  the same curve and leave faster. Bound travel to avoid page overflow.
- **Between visible positions.** Use `ease-in-out`. For a forward step in
  left-to-right content, translate the outgoing panel from 0 to −100% and
  the incoming one from 100% to 0. Reverse signs for Back or right-to-left.
  Reel 12 uses `350ms cubic-bezier(.77, 0, .175, 1)`. Keep only the current
  panel interactive. Shorten travel or skip it for repeated steps.

## Collapsing app bars

Decide which row stays visible. When only a utility strip hides, keep
navigation flush with the strip as it retreats and returns. Collapse the
whole strip, including its spacing, in one reversible movement. Ignore
small scroll reversals and reveal it at the top. Keep keyboard access and
restore the strip before focus can disappear. Use a restrained dark shadow
on the surface below the bar. Check for a pale halo in dark mode.

## Carousel indicators

Give the current slide a distinct shape or fill, such as a solid dot
among hollow rings. Choose theme colors for both states against the actual
backdrop. Add a stable backing if photos vary. Keep focus distinct from
selection and let users tap the space around each small marker.

## Distinguish button and link hover

Use a button for actions and a link for navigation. Keep the native role
when a navigation link looks like a button. Never underline a button label
on hover, even for a text-only action. Change its fill, border or elevation.
For links in prose, keep an underline at rest and thicken it on hover.
Scope text decoration to the component so link rules cannot leak onto a
button face. Keep a separate `:focus-visible` ring for both controls.

## Give a button depth

Reel 1 combines a thin top highlight and `:active` scale of .96. Reels 8 and
12 use .97, with `150ms ease-out` in reel 12. For an optional 3D treatment,
light the face from above with a subtle vertical gradient and inset rim.
Add a darker lower edge and a soft cast shadow. On hover, brighten the
fill and lengthen the shadow. On press, darken the fill, sink the face and
shorten the shadow. Release returns to hover or rest as appropriate.

When raised and raised-outline actions sit together, give both the same
lower edge, cast shadow and travel at rest, hover and press. Use fill and
outline to show priority. For example, a 2px edge can grow to 4px as both
faces lift 2px on hover, then disappear as they sink 1px below rest on
press. Keep hover obvious through a fill or border change even without
motion. Leave deliberately flat actions flat.

This adaptation uses `<button class="pressable"><span class="face">Save</span></button>`.
Keep the target and focus ring stationary. Size the face to fill the target
and apply the component's padding and radius to it. Substitute project
colors and check label contrast across the gradient in each state.
Transition the solid color beneath a fixed translucent gradient.

```css
.inline-link { text-decoration: underline; }
.pressable, .pressable:hover { text-decoration: none; }
.pressable > .face {
  display: grid;
  place-items: center;
  pointer-events: none;
}
.pressable:not(:disabled, [aria-disabled="true"]) > .face {
  color: white;
  background-color: #1949ad;
  background-image: linear-gradient(to bottom, #ffffff1a, #00000012);
  box-shadow: inset 0 1px 0 #fff5, 0 2px 0 #0003, 0 4px 8px #0002;
}
@media (hover: hover) and (pointer: fine) {
  .inline-link:hover { text-decoration-thickness: 2px; }
  .pressable:not(:disabled, [aria-disabled="true"]):hover > .face {
    background-color: #2156bd;
    box-shadow: inset 0 1px 0 #fff7, 0 2px 0 #0003, 0 6px 12px #0003;
  }
}
.pressable:not(:disabled, [aria-disabled="true"]):active > .face {
  background-color: #153c90;
  box-shadow: inset 0 1px 2px #0003, 0 0 0 #0000, 0 1px 2px #0002;
}
@media (prefers-reduced-motion: no-preference) {
  .pressable > .face {
    transition: background-color 150ms ease-out, box-shadow 150ms ease-out,
                transform 150ms ease-out;
  }
  .pressable:not(:disabled, [aria-disabled="true"]):active > .face {
    transform: translateY(1px) scale(.97);
  }
}
```

Preserve disabled styling. Use a native disabled button and exclude any
custom disabled states from hover and press feedback. In forced colors,
retain a visible boundary and use a pressed border when shadows disappear.
If managing pressed state manually, clear it on drag-off, release, cancel,
lost capture, blur and disable. Let native activation handle keyboard input.

## Crossfade icons in one slot

For Copy → Copied, reel 8 shows `filter: blur(2px)` to soften overlapping
outlines. Reels 11 and 20 pair a crossfade with scale and blur. Keep both
glyphs mounted in one `aria-hidden="true"` slot inside a named button.
Give exactly one glyph `data-current="true"`. This adaptation uses 150 ms
and .85 scale. The outgoing glyph shrinks and softens as the incoming one
sharpens to full size. Apply the filter only to the glyphs.

```css
.icon-slot {
  display: inline-grid;
  inline-size: 1.25em;
  block-size: 1.25em;
  place-items: center;
  pointer-events: none;
}
.icon-slot > svg {
  grid-area: 1 / 1;
  width: 100%;
  height: 100%;
  opacity: 0;
}
.icon-slot > svg[data-current="true"] { opacity: 1; }
@media (prefers-reduced-motion: no-preference) {
  .icon-slot > svg {
    transition: opacity 150ms ease-out, transform 150ms ease-out, filter 150ms ease-out;
  }
  .icon-slot > svg:not([data-current="true"]) {
    transform: scale(.85);
    filter: blur(2px);
  }
}
```

Switch both flags in one update after the copy succeeds. Keep the action
name stable and announce “Copied” once in a separate status region. On
failure retain the copy action and explain how to retry. Cancel a pending
reset on reuse or unmount. Ignore late results from superseded attempts.
Rapid reversal should continue from the current styles. At rest only one
sharp icon is visible. Reduced motion gets an immediate swap. If filtering
is expensive, compare opacity alone. Keep text and focus indicators sharp.

## Coordinate related states

- **Tooltips.** For incidental pointer hover, reel 12 uses 600 ms before the
  first tooltip and a 300 ms window after closing it to skip the next delay.
  Skip the repeat animation too. Reset on group exit and cancel pending work
  on dismissal. Preserve keyboard descriptions and touch access.
- **Expansion.** Grow the existing element in place. For an accordion, scope
  [`interpolate-size: allow-keywords`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/interpolate-size)
  to the component where supported. Transition an unpadded wrapper from
  `height: 0` to `auto` with `overflow: clip` during travel and
  `250ms cubic-bezier(.77, 0, .175, 1)`. Keep padding inside. Restore visible
  overflow on expansion so focus rings survive. Update `aria-expanded`,
  return focus before collapsing a focused descendant and make collapsed
  content inert. Fall back to an instant disclosure without animation.
- **Validation.** After an invalid submission, keep the associated error
  readable. An optional damped horizontal shake uses offsets
  `[0, -10, 10, -6, 6, -3, 0]` px over 360 ms. Skip it during typing and
  under reduced motion. Avoid changing layout or focus during the cue.
- **Theme.** A 300 ms background change with 150 ms text can lose contrast.
  Switch theme tokens in one update. If needed, temporarily set the affected
  color transition durations to zero through the style update, then restore
  them. Preserve unrelated transitions even on cancellation.

## Drag beyond an edge

For a custom carousel, keep the logical position clamped. Reel 12 shows a
12 px dead zone, diminishing returns and an asymptote of 64 px. Adapt it
to both ends using signed excess travel `pull` in CSS pixels.

```text
over = max(0, abs(pull) − 12)
offset = sign(pull) × 64 × over / (over + 150)
```

At 12 px the offset is zero. At ±162 px it is ±32 px. Apply only this extra
visual translation beyond the bound. On release spring the offset back to
zero. On cancellation clear it. Respect native scrolling and pointer capture
loss. Skip overshoot for reduced motion and keep non-drag controls available.

For a flick, carry measured release velocity into a physics spring with
compatible units. The reel also shows a 0.5 s, zero-bounce spring. Check
the actual API before combining these settings. For example,
[Motion's duration-based spring](https://motion.dev/docs/react-transitions#velocity)
ignores initial velocity. Compare a slow release with a fast flick.

## Optional emphasis

Pick one cue that explains a change. Keep recurring actions immediate.

- Stagger a short sequence by `index × 70ms` (reel 8). Cap the total delay.
  For a changing number, clip each tabular digit to one line and translate
  a vertical strip by one line per step. Expose the final value once.
- Reveal content with a wipe from `clip-path: inset(0 100% 0 0)` to
  `inset(0)`. Let a second line follow the first. Replace a skeleton in
  the same footprint. Keep loading status available without shimmer.
- To draw a check, normalize the SVG path with `pathLength="1"`, set
  `stroke-dasharray: 1` and animate `stroke-dashoffset` from 1 to 0.
  Preserve the native checked state. A single pulse can confirm success.
- For a transfer, combine horizontal travel with a short vertical arc.
  Reel 8 scales `1 → 1.3 → 1` with a stronger shadow at the apex. Reduce
  the peak near neighboring controls. A brief anticipation or follow-through
  belongs on the decorative layer. Keep the destination stable.
- For an icon with a springy response, compress the decorative shape
  horizontally as it stretches vertically, then settle to its original
  size. Try `scale(.96, 1.04)`, then `scale(1.02, .98)`, then `scale(1)`.
  Keep labels undistorted. In a like action let a small particle burst
  trail the heart while the selected state persists.
- For overlapping avatars, lift the hovered face and move its immediate
  neighbors a smaller distance. For a link arrow, extend the shaft while
  moving the head. Support focus-visible and keep the hit area fixed.
- For pointer tilt, normalize the pointer inside a stationary card as
  `u = (clientX − left) / width − .5` and likewise `v` for Y. Clamp each
  to ±.5. Set unitless `--u` and `--v` on the face. Try
  `transform: perspective(800px) rotateY(calc(var(--u) * 8deg)) rotateX(calc(var(--v) * -8deg))`
  and move a subtle radial highlight with the pointer. Reset on leave or
  cancel. Skip for touch or reduced motion.

## Diagnose jitter separately

1. Check the hit box. Under `@media (hover: hover) and (pointer: fine)`,
   style `.target:hover .face` so the target stays put. Keep actions available
   without hover. For stacked avatars, animate opacity on the group once.
2. Check changing widths, rounding, competing transforms and shifting origin.
   Reserve a slot for replacing content. For an exit, preserve its last
   position while siblings reflow. Prefer transform and opacity over repeated
   `top` or `left` updates for purely visual travel.
3. Profile frame delivery, layout and paint on the target device. Compare
   with filters off. If a layer change is implicated, test a temporary
   [`will-change: transform`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/will-change)
   before motion and remove it on finish or cancellation. It is a hint with
   memory and stacking costs. GPU promotion is never guaranteed. Icon blur
   softens a double image and cannot correct dropped frames or moving geometry.
