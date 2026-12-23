---
name: verify-interface
description: Verify rendered UI behavior, visual design, interaction feedback, accessibility and browser errors.
---

# Verify Interface

Read [requirements](references/requirements.md) before selecting external tools or
running helpers. Dependency setup is separately authorized.

Read [browser guidance](references/browser.md). Identify the affected flow,
URL, expected behavior, viewport, and safe test data. Default to Google Chrome;
use other browsers for explicit requirements, browser-specific reproduction, or
relevant compatibility coverage. Report the browser/channel actually verified.

When verifying rendered layout or interactions, discover the advertised
`design-interface` skill and consult only its relevant guidance. Reuse criteria
already supplied by the caller. Consulting the skill adds no design workflow
or extra verification pass. Skip design guidance for diagnostics alone, such
as checking console or network errors.

For rendered UI checks, enforce the three-color rule by default using
`references/checks.md#palette-and-appearance-checks` from the discovered
`design-interface` bundle. Apply its exceptions and evidence criteria.
During the authorized flow, inspect visible uses of the CTA accent
on each affected screen across relevant themes, viewports and interaction
states, including hover, focus, press and selection where relevant.
Report each confirmed violation as a failed design check. Identify the
element, expected role, observed color, theme, viewport and state. Cite
a screenshot or attributable rendered styles. Mark unobserved states
or missing criteria as coverage gaps. Never infer a pass from missing evidence.

Derive observable checks within scope from the project brief, existing design
system and matching design references. For layout, compare hierarchy, spacing,
type and color at affected sizes and states. For navigation, forms or motion,
exercise relevant transitions, interruption and recovery with the requested
input modes. A still frame cannot establish timing or interaction behavior. Tie
failures to observed impact or unmet requirements. Keep optional visual
suggestions separate from pass/fail results.

Respect a requested backend or authorized existing session. Otherwise prefer an
available Playwright CLI for routine web checks. Read only the reference for
the selected backend.

| Backend | Reference and selection reason |
| --- | --- |
| Playwright CLI | [CLI](references/playwright-cli.md): concise commands and selective evidence reads |
| Playwright MCP or library/tests | [Playwright](references/playwright.md): exposed MCP tools or established project automation |
| Computer Use | [Computer Use](references/use-computer.md): connected browser session or native UI interaction |

Inspect actual tool schemas or installed command help; these interfaces are not
interchangeable. Missing tooling does not authorize installation or enabling a
connection. Choose another available, authorized backend when suitable and report
the change; never bypass a denied action by switching tools.

Navigate and exercise the real interface. Use accessibility/DOM snapshots for
structure, screenshots for layout, and console/network evidence for failures.
Check relevant keyboard, focus, loading, empty, error, and responsive states.
For accessibility verification, read [Playwright and axe-core checks](references/playwright-accessibility.md)
alongside the assessment reference below. Use existing project automation for
repeatable axe scans; a DOM/ARIA snapshot is not an axe result. The generic
`reviewer` can execute authorized checks under the supplied review contract.
Report steps, expected/observed results, evidence, and gaps. If browser tooling
is absent, state verification is blocked; source inspection is not a browser pass.

Use a user-provided authenticated session when needed; never ask for passwords
or tokens in chat. Local UI interactions within the requested verification, using
safe test data, do not require a new approval per click. Inspect effects before
submitting: external writes, payments, destructive actions, and changes to real
data need explicit scope. Carry existing bounded interaction authorization
forward; preview and ask only for effects outside that grant. Explicit
inspection-only requests do not authorize browser interaction.

For accessibility assessment, load [the focused reference](references/accessibility-assessment.md) only when relevant.
