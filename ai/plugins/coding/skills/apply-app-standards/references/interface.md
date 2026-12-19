# Platform interfaces

Use the relevant `design-interface` principles and checks within the caller's
scope. Translate the intent into platform controls, units and user settings.
Treat web pixel values, filters and timing examples as optional starting
points. Check only affected targets and report which ones were observed.

## Graphical controls

- Measure the visible face separately from its hit area. Use platform target
  sizes, safe areas and system text scaling. Derive nested corners in one
  coordinate space. Respect the platform's shape and elevation conventions.
- Prefer native pressed feedback. Keep the action, accessible name and focus
  stable while swapping a decorative glyph. Use supported haptics sparingly
  and preserve perceivable feedback without vibration or motion.
- Respect reduced motion and contrast preferences. Let direct manipulation
  follow the gesture. Use the native scroll physics before adding custom
  resistance. Release or cancel cleanly on interruption or navigation.

## Adapt to the target

| Target | Implementation and evidence |
| --- | --- |
| SwiftUI / UIKit | Keep view identity through state changes. Use Dynamic Type and system motion preferences. Check VoiceOver focus and large text when a result replaces a pending action. |
| Jetpack Compose | Hoist interaction state to the appropriate owner. Preserve item identity and one actionable semantics node. Check font scaling, TalkBack, interrupted gestures and system animation settings. |
| Flutter | Keep the control mounted across state swaps. Animate its child, preserve semantics and respect platform motion settings. Dispose controllers and ignore completions after disposal. Exercise rebuilds and interrupted navigation. |
| Electron | For renderer UI, reuse the browser interface guidance from `apply-web-standards`. Keep focus predictable across window and dialog changes. Preserve main, preload and renderer security boundaries. |
| PowerShell GUI | Preserve tab order, access keys and focus while controls update. Marshal results to the UI thread and restore available actions after failure or cancellation. |

## Terminal interfaces

For a TUI, use only the applicable flow and recovery guidance. Preserve
keyboard selection across redraws, wrap messages to terminal width and
pair color with explicit status text. Skip graphical treatments. Check
narrow terminals, retries and cancellation when execution is permitted.
