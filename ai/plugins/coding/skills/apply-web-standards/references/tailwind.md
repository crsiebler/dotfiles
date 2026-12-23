# Tailwind CSS

Use this reference for an explicit Tailwind request or when the affected
styles or build use Tailwind. A sibling app's dependency is insufficient.
Keep the [browser interface](interface.md) and `design-interface` criteria.
In Tailwind projects, prefer existing components and utility classes for
new styling. Preserve established CSS boundaries and the caller's scope.

## Identify the version and the styles that ship

Trace the app's manifest and lockfile to its CSS entry, active build plugin
and shared presets. In a monorepo, identify which app compiles shared UI.
Keep its version and integration. If uncertain, qualify version-specific
advice. Do not install, migrate or rewrite configuration implicitly.

| Decision | Tailwind v3 | Tailwind v4 |
| --- | --- | --- |
| Locate the entry | Look for the `@tailwind` directives and active config. | Look for `@import "tailwindcss"` and any explicit `@config` bridge. |
| Reuse a token such as `bg-cta` | Look under `theme.extend.colors.cta` or the configured palette. | Look for `--color-cta` in `@theme`. Use `@theme inline` when mapping to a CSS variable resolved at the component. |
| Find missing utilities | Check `content` paths and template extensions, including shared packages. | Check automatic detection and ignored paths. Register omitted sources with `@source` relative to the stylesheet when authorized. |
| Light a face from above | `bg-gradient-to-b` | `bg-linear-to-b` |
| Transition scale and translation utilities | Include `transform` in a custom transition list. | Include `scale` and `translate` individually. |

See the v3 [theme](https://v3.tailwindcss.com/docs/theme) and
[content](https://v3.tailwindcss.com/docs/content-configuration) guides,
and the v4 [theme](https://tailwindcss.com/docs/theme),
[source detection](https://tailwindcss.com/docs/detecting-classes-in-source-files)
and [upgrade guide](https://tailwindcss.com/docs/upgrade-guide).

## Three-color rule in Tailwind

Map the surface, ink and primary CTA accent to the app's existing tokens.
The names below are examples that require matching theme definitions.
Use the same complete class strings across themes and change the paired
token values in the app's theme layer.

| Role | Example utilities |
| --- | --- |
| Page and ordinary content | `bg-surface text-ink` |
| Primary CTA button | `bg-cta text-on-cta enabled:hover:bg-cta-hover enabled:active:bg-cta-pressed` |
| Secondary action | `border border-ink bg-surface text-ink` |
| Inline link | `text-ink underline underline-offset-2 hover:decoration-2` |
| Selected row | `bg-selected text-on-selected` with a checkmark |
| Keyboard focus | `focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-focus` with a visible outline style |

Assign the CTA variant at the call site. Keep the shared button default
neutral. For a primary CTA that navigates, keep a real link and use
`hover:bg-cta-hover active:bg-cta-pressed` without the button's `enabled:`
guard. Only repeated instances of the same primary action may share the
accent. Omit it when there is no primary CTA. Keep selection, focus,
status and decorative utilities independent. Trace aliases to their actual
colors so a shared brand token cannot silently recolor unrelated elements.
Check the label against every CTA fill and gradient in both themes.

## Compose reusable variants

- Start with the project's semantic color pairs, spacing, type, radius,
  elevation and motion tokens. Keep its theme switching and breakpoints.
  Put common layout and focus styles on the component. Map independent
  size and intent options to complete class strings in a scanned file.
- Map destructive actions to a separate pair such as
  `bg-danger text-on-danger` when those tokens exist. Avoid building a
  class from fragments like `bg-${tone}`. Resolve conflicts by choosing
  one utility per property and state. Class attribute order cannot reliably
  settle competing declarations. Reuse the project's variant helper if any.
- For a measured exception use an [arbitrary value](https://tailwindcss.com/docs/adding-custom-styles)
  such as `rounded-[7px]`. Promote repeated design decisions to tokens.
  For a runtime swatch, validate the color, set a local `--swatch` and
  keep `bg-[color:var(--swatch)]` static. Avoid broad safelists.
- Use a component or template partial for repeated markup. Prefer scoped
  CSS for complex selectors, keyframes or geometry that utilities obscure.
  Avoid duplicating the theme or turning every utility group into `@apply`.

## Select dropdowns

Use the [native select and picker example](interface.md#select-fields-and-option-lists)
for both versions. Apply utilities such as `w-full min-h-11 rounded-lg border
px-3 py-2 focus-visible:outline-2 focus-visible:outline-offset-2` to the
field where supported by the theme. Preserve the native arrow and an
explicit focus outline style. Avoid a second icon from a forms plugin.
Choose one owner for field padding and borders.

Keep the feature query, paired `base-select` opt-in, picker surface, option
states and motion in scoped component CSS. Map those values to the same
theme tokens as the field. Classes on `option` alone cannot control an OS
picker. For an existing accessible component, style its actual popup and
option slots using its documented highlighted, selected and disabled states.
Check that a portaled popup receives the theme and generated classes.

## Controls and motion

Keep actions as buttons and navigation as links. Never underline button
text on hover, including text-only buttons and links styled as buttons.
Scope `no-underline hover:no-underline` to the control. For inline links
try `underline underline-offset-2 hover:decoration-2`. Preserve a visible
`focus-visible:` outline on both. Keep actions available on touch. v4 gates
`hover:` on hover capability by default. In v3 check the generated rule
and gate optional hover effects with a media query where needed.

For an optional raised primary CTA, keep the hit area stationary and move
only the face. This v4 example assumes one direct child and the semantic
tokens above. The translucent gradient stays fixed while the
fill changes. A highlight, lower edge and cast shadow create depth.
On press, shorten the [shadow layers](https://tailwindcss.com/docs/box-shadow)
as the face sinks. Release restores the hover or resting state.

```html
<button type="button" class="inline-grid rounded-lg no-underline hover:no-underline
  focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-focus
  disabled:opacity-50 enabled:hover:[&>span]:bg-cta-hover
  enabled:active:[&>span]:bg-cta-pressed
  enabled:active:[&>span]:shadow-[inset_0_1px_2px_#0003,0_0_0_#0000,0_1px_2px_#0002]
  motion-safe:enabled:active:[&>span]:translate-y-px
  motion-safe:enabled:active:[&>span]:scale-[.97]">
  <span class="pointer-events-none rounded-lg bg-cta px-5 py-3 text-on-cta
    bg-linear-to-b from-white/10 to-black/5
    shadow-[inset_0_1px_0_#fff5,0_2px_0_#0003,0_4px_8px_#0002]
    motion-safe:transition-[background-color,box-shadow,translate,scale]
    motion-safe:duration-150 motion-safe:ease-out">Save</span>
</button>
```

For v3, use `bg-gradient-to-b` and
`motion-safe:transition-[background-color,box-shadow,transform]`.
Stacked variants apply in reverse order compared with v4. A scoped
`.save:enabled:active > .face` rule can express the same state more
clearly. Keep optional movement and transitions inside the motion-safe
condition. Preserve instant fill and shadow feedback with reduced motion.
Use native `disabled` when appropriate. For `aria-disabled`, also guard
activation and suppress hover and press styling explicitly.

For [state variants](https://tailwindcss.com/docs/hover-focus-and-other-states)
and [transitions](https://tailwindcss.com/docs/transition-property), check
the generated selectors and properties in the project's production build
when authorized. Verify focus, contrast across the gradient, press while
hovered, release, disabled states and reduced motion. In inspection-only
work describe outstanding checks and keep the candidate unchanged.
