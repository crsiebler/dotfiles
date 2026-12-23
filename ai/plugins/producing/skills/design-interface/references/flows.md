# Flows and controls

## Help people decide

Put the information needed for a decision beside the control. For example,
show a card's expiry warning in the payment row with “Update card”. A large
promotional banner can be easy to overlook. Place common options first,
group alternatives under meaningful labels and keep the full set reachable.
Avoid hiding costs, refusal, cancellation or other consequential choices.
For long lists, consider search or filtering before adding another menu.

For example, compare a grid of 24 choices with six common options and
“View all 24”. Keep the full set searchable and preserve any current choice
outside the shortlist. Verify that uncommon choices remain findable. Treat
the counts in reel 17 as an experiment. Avoid presenting a recommendation
as the user's selection.

Use larger, reachable targets for frequent actions. Keep destructive actions
apart from routine ones, including in the narrow layout and keyboard order.
Give irreversible choices a clear consequence and a way out. Preserve
existing confirmation and undo behavior.
For example, use `margin-inline-end: auto` on a leading Delete action in
a flex row to separate it from Save. Allow the row to stack. Keep compact
icons inside larger targets, for example `min-inline-size: 44px` and
`min-block-size: 44px`. Compare actual travel from the preceding control,
including one-handed use. Avoid overlapping expanded hit areas.

## Design both states of a select

Keep the platform picker for ordinary choices. Design the closed field and
the open list together. Where the system draws the list, preserve its
familiar interaction and allow it to use platform styling.

- **Closed field.** Align height, type, padding, border and radius with
  adjacent inputs. Keep a persistent label, room for the selected value
  and one trailing chevron. Distinguish focus, error and disabled states.
- **Open list.** Use the field width as a starting point. Match surface,
  border and radius tokens, with a tight contact shadow and a softer cast
  shadow. Allow room for long labels. Fit the available space above or
  below, scroll long lists and keep the active option visible.
- **Options.** Give each row a comfortable target. Use a subtle hover fill,
  a visible keyboard focus indicator and a persistent checkmark on a
  base-color tint for selection. Keep the CTA accent out of the list.
  Moving the pointer must not commit a choice.
  Keep disabled rows legible, muted and unavailable.
- **Opening.** If the app controls the list, try a 150–180 ms ease-out fade.
  Accept input immediately, skip motion when requested and preserve focus.
  Use a searchable picker when finding a choice requires filtering.

## Show real progress

- For known steps, connect the sequence visually and name the current step
  in text and semantics. Show the destination and remaining work. Distinguish
  “Step 2 of 4” from “2 completed”. Account for skipped or conditional steps.
- Start with a genuinely useful, easy step when dependencies allow. Credit
  completed work on return. Prefill only appropriate known values, let people
  correct them and preserve safe input when moving back.
- Zero is honest when nothing is done. Never invent a head start, percentage,
  time estimate or next task. For unknown duration show the activity and an
  indeterminate state. On completion offer a useful next action and a clear
  stopping point. Respect a decision to leave.

For an ordered flow, use an ordered list with `aria-current="step"` on
the current item and decorative connectors between steps. For equal units
of work use `remaining = total − completed` and `fraction = completed / total`
when the total is positive and known. After eight of ten, show “2 to go”.
Recalculate when the applicable path changes. For unequal steps label the
count as steps. Avoid suggesting the same fraction of time remains.

For address entry, offer a postcode lookup where available, let the user
choose and edit the result, and keep manual entry reachable on no match,
timeout or unsupported regions. Preserve corrections across Back and Retry.

## Forms, status and recovery

| State | Design response |
| --- | --- |
| Ready | Persistent labels, useful examples and verbs that describe the effect, such as “Pay $24” or “Save address”. |
| First use | Explain what belongs here and offer a permitted starting action. For empty search results offer to change or clear filters instead. |
| Pending | Acknowledge activation immediately. Keep the layout stable, expose busy status, prevent duplicate submissions and offer cancellation if supported. |
| Success | Confirm the actual outcome after acknowledgement. Keep a readable result beyond a pulse or transient toast. |
| Failure | Identify the problem in text, associate it with the field or task, keep safe input, and offer a specific correction or retry. Avoid exposing private data. |
| Interrupted | Reflect confirmed cancellation or uncertainty. Ignore stale responses for a superseded view. Reconcile uncertain writes before retrying. Preserve a safe way back. |

An optimistic toggle can respond immediately when reversible. Restore the
prior state and explain a rejected update. A payment, deletion or import
needs reliable status before claiming completion. A disabled button alone
cannot enforce permissions or prevent duplicate writes.
Use `aria-busy` on the updating region and a separate status region for
announcements. Associate field errors with `aria-describedby` and set
`aria-invalid="true"` while invalid. For a first-use Projects list, offer
“New project” only when permitted. On access loss remove stale private
content and explain the available next step without exposing account details.

## Navigation and focus

Use familiar native controls. For ordinary site navigation use a disclosure
button with an expanded state and real links. Support click, tap, Enter or
Space on the button, Tab through links and Escape to close and return focus.
Keep the panel open while focus is inside. A true application menu has its
own arrow-key contract. Preserve established semantics.

When a diagonal pointer path crosses a sibling, first check for a physical
gap or unstable hit area. Prefer the project's existing hover-intent logic.
If needed, adapt the five-point example for fine pointers only.
The reel's fixed 500 ms wait delays every switch. A triangle to the nearest
edge can miss a diagonal route to a displaced panel or block a stationary
sibling. Use `clientX` and `clientY` with `getBoundingClientRect()` so
pointer samples and panel corners share viewport coordinates.

1. Measure the open panel after placement, including flips. Form the convex
   hull of the previous pointer point and the four panel corners.
2. Compare the next point with that **previous** region before rebuilding it.
   While approaching the panel inside the region, briefly defer hover changes
   to crossed siblings. Recompute as the pointer moves. Release on reversal,
   departure or arrival. Never intercept clicks with an invisible overlay.
   For an axis-aligned panel, compare squared distance to its nearest point.
   Clamp x to [left, right] and y to [top, bottom] to find that point.
   Defer only while distance decreases. Handle panel entry first.
3. If movement stops over a sibling, recheck the current target after a short
   pause (try 50 ms). Honor the intended sibling. Cancel stale timers on
   renewed movement, explicit activation, dismissal, layout changes or unmount.
   Keyboard and touch actions bypass pointer prediction.

Test straight, diagonal, stalled and reversed paths in both opening directions.
Check zoom, scrolling, touch and rapid switching. Hover content should be
dismissible, hoverable and persistent while in use.

For a blocking dialog, dim the background and make it inert. Name the dialog,
move focus to an appropriate element inside, contain Tab navigation, support
dismissal and restore focus to the opener or a logical successor. Avoid trapping
focus in a nonmodal popover.
For a native modal use `showModal()` and style `::backdrop` independently.
Check the foreground against the composited result. Dimming alone leaves
background controls reachable in a custom dialog.

## Trust at the interface

Keep material terms and relevant policy links discoverable. Use accurate copy,
genuine reviews and authorized imagery. Describe urgency in words only when
real. Ask for necessary information, distinguish optional purposes and make
declining or revisiting a choice straightforward. Check what actually happens
when tracking or an embed is declined before claiming it is blocked.
Map each collection point to its approved purpose, relevant privacy, cookie,
refund or terms link and a real contact path. Check keyboard access to
accept, decline and change options, and the corresponding loading, blocked
and fallback states for embeds. Use meaningful image alternatives and mark
pure decoration with empty alt text.

Flag missing policy decisions, unsafe disclosure or authorization dependencies
to the responsible owner. Preserve access checks and avoid leaking account
details in error messages. A screenshot cannot establish legal compliance,
security or actual data handling. Stay within the requested UI scope.
