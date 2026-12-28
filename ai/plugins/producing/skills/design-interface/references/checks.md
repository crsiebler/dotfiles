# Design checks

Choose the smallest set that can disprove the proposed improvement. State
the starting conditions, action and expected result. Record actual observations
separately. A screenshot supports visual findings only for the state it shows.

## Palette and appearance checks

Use the [project palette](visual.md#give-color-a-job) and the brief to
assess hierarchy, state recognition and readability. Shared colors are
valid across roles. Flag an issue when evidence shows a usability problem,
a contrast failure or a conflict with an explicit project requirement.

For palette changes, specify automated contrast checks for each supported
theme, including high contrast where offered. Record the foreground, actual
backdrop, state and applicable threshold for each pair. Include muted copy,
field labels, validation, selected options, action faces and focus against
adjacent surfaces. Use the thresholds below or stricter project targets.
Composite translucent layers and check the least legible region behind
content on gradients or images. Compare before rounding.

Switch while a draft is open. Check focus, first paint, intermediate frames
and final state, then reload. Passing endpoints can still fade through
unreadable colors. Prefer switching paired colors together immediately.
Distinguish calculated results from observed rendering and flag unverified
combinations.

## Worked examples

- **Nested corners.** Inspect the straight gap and the diagonal arc with
  padding held at 4 px. A 12 px outer radius gives an 8 px inner radius
  without a border and 7 px with a 1 px border. Change density and check
  the [wide-gap treatment](visual.md) against the component token.
- **Button and link hover.** Hover the label and padding of a button, a
  button-styled link and an inline link. Only the inline link should show
  an underline. Inspect broad selectors such as `a:hover` and shared label
  styles for leaks. Check visible focus with Tab and recognition without
  hover on touch. A disabled button should never lift or depress.
- **Select field.** Open near a viewport edge with a long selected label.
  Compare hover, keyboard focus, selection and disabled rows. Try arrow
  keys, typeahead, Escape, confirmation and touch. Check scrolling, zoom,
  reduced motion, focus after dismissal and the value submitted. Exercise
  the system picker fallback separately. Record any unobserved platform UI.
- **Raised pairs.** Compare the edge, cast shadow and face position of
  filled and outlined actions in equivalent states on the same surface.
- **App bar.** Reverse scroll midway, return to the top and tab through
  the bar at narrow and wide widths. Look for jumps, clipped focus,
  residual padding or a glowing edge. Repeat with reduced motion.
- **Carousel.** In every theme, check first, middle and last slides across
  changing images. Identify the current slide without hue and confirm
  keyboard focus stays visible when it moves away from the current dot.
- **Copy button.** Compare rest, press, drag-off, release and keyboard
  activation. The face depresses while the target and ring stay fixed.
  Try success, failure, rapid reuse and an old reset firing late. Inspect
  the [icon swap](motion.md) mid-transition and at rest. Check for a
  double outline, size jump, lingering blur or false success announcement.
  With reduced motion, the result stays clear without scale, blur or delay.
- **Interrupted motion.** Reverse the panel while opening, flip placement
  and move slowly across the hover boundary. Inspect the origin and final
  focus. Separate a changing target from irregular frame delivery. For a
  carousel, pull both ends, release slowly, flick and cancel. Verify that
  visual overshoot never changes the selected item past its bounds.
- **Billing table.** Totals shift as balances refresh. Preserve density and
  comparison across rows. Use a stable amount column, aligned tabular figures
  and consistent precision. Change 99.90 to 1,000.00 and back in the longest
  supported locale. The action column should stay still and the value remain
  readable. Check the narrow layout before removing table guides.
- **Checkout.** Start on step two with a saved address, go back, edit it and
  trigger a validation error. The current step and remaining work stay accurate,
  safe input persists and the error names the field and remedy. A pending
  payment cannot display a receipt. Verify with safe fixtures only.
- **Command picker.** Open, filter, move rapidly through results, clear and
  dismiss. Focus and selection should follow each keystroke immediately.
  Repeat with reduced motion and no matches. Escape returns to the opener.
- **Marketing page.** Compare two variants with identical content. Remove
  decorative labels and dividers in one. Can the reader identify the product,
  the evidence for its claim and the primary action? Report a design hypothesis
  until actual user evidence supports a preference or conversion claim.

## Stress the relevant states

| Risk | Exercise | Expected result |
| --- | --- | --- |
| Layout | Narrow and wide views, zoom, long translations, mobile browser chrome, on-screen keyboard | Actions remain reachable. Content grows without accidental horizontal scrolling. A deliberately scrollable table or strip has a visible affordance. |
| Input | Keyboard only, touch, mouse, rapid reversal and dismissal during motion | Logical order, visible unobscured focus, no traps, stray clicks or reopened panels. |
| Perception | Both themes, busy imagery, forced colors and reduced motion | Labels, focus, current state and feedback survive without color, blur or motion alone. |
| Data | Loading, first use, empty search, denied access, slow failure, retry and late response | No fake success, exposed data or stale override. Recovery is clear and safe. |
| Semantics | Inspect names, roles, labels, headings, errors and status announcements with available tools | Visible labels match accessible names, decorative images are ignored and meaningful images have equivalents. |

## Web accessibility reference points

Apply the target's requirements. These selected [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
AA checks do not constitute a full audit. For native apps use the corresponding
platform guidance and units.

- [Text contrast](https://www.w3.org/TR/WCAG22/#contrast-minimum) generally
  requires 4.5:1 for ordinary text and 3:1 for large-scale text. Check actual
  backgrounds and applicable exceptions.
- [Non-text contrast](https://www.w3.org/TR/WCAG22/#non-text-contrast) calls for
  3:1 against adjacent colors for visual information needed to identify active
  controls and states, subject to exceptions. Decorative separators have a
  different purpose.
- [Pointer targets](https://www.w3.org/TR/WCAG22/#target-size-minimum) generally
  need 24 by 24 CSS px or an applicable exception, including qualifying spacing.
  Aim for 44 by 44 or larger for comfortable touch use when feasible. Expanded
  targets must not overlap neighbors.
- Check [reflow](https://www.w3.org/TR/WCAG22/#reflow) at 320 CSS px for
  vertically scrolling content, accounting for essential two-dimensional
  layouts. Try minimum height with a small viewport unit for a stable mobile
  hero, or dynamic sizing when following the visible viewport matters.
- Compare complex behavior with W3C examples for
  [disclosure navigation](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/)
  and [modal dialogs](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/).
  Verify the actual component and assistive technology behavior where authorized.
