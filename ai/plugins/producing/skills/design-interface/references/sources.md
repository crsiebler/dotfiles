# Source examples

The examples below summarize selected demonstrations from 20 Instagram Reels.
Times are approximate navigation cues in the reviewed recordings. The linked
guides adapt the techniques to project constraints. Treat creator preferences,
study figures and timing suggestions as hypotheses. Accessibility criteria are
linked separately in [design checks](checks.md). No video or account is needed
to use the skill. The table records source cues. The guides supply worked
adaptations, including the button shadows, icon timing and scale, linear
radius blend, signed drag equation and pointer tilt math. These are examples
to test in context. Favor the target's measured behavior and supported APIs.

| # | Reel | Time | Observation and application | Guide |
| --- | --- | --- | --- | --- |
| 1 | [theecommguy](https://www.instagram.com/reel/Df3Oi9Atj63/) | 00:00–00:58 | 00:00 tabular digits, 00:09 Play offset 15%, 00:14 outer radius minus padding, 00:21 black at 12%, 00:26 three shadow layers, 00:30 balanced text, 00:38 top-left origin, 00:44 .4 s strong ease-out, 00:50 fade stops at 15% and 85%, 00:54–58 press to .96 with a top highlight. | [visual](visual.md), [motion](motion.md) |
| 2 | [agenticmatt](https://www.instagram.com/reel/Dfuz5dpGQxC/) | 00:35–01:03 | Expose the finish, credit a head start, order easy steps first, count down remaining work and show a next goal. Credit only verified progress. | [flows](flows.md) |
| 3 | [designmotionhq](https://www.instagram.com/reel/DgVo33kB_Tt/) | 00:02–00:50 | 4/8/16/24/32/48 px scale. Use 8/16/32 for tight, default and section spacing. At 00:40 compare a 16 px label with 8–12 px padding and a 48 px title with 32 px of space. Inspect an 8 px grid. | [visual](visual.md) |
| 4 | [charles.unemployed](https://www.instagram.com/reel/Dg2mDu4Rx75/) | 00:04–00:35 | Share alignment lines and hues, check metadata and preview, frame delivery, label fit, eased gradients and slashed zeros. Fade overlaps together, extend highlights past text, respect system styles, focus, reflow, small type and urgency copy. At 00:29 compare 100svh with 100dvh. Tint shadows and hang quotes. | [visual](visual.md), [motion](motion.md) |
| 5 | [aniakubow](https://www.instagram.com/reel/DcwFH02NF3i/) | 00:20–00:42 | Generate noise with feTurbulence, displace the backdrop with feDisplacementMap, then blur 3 px, saturate 180% and light the top edge with a 1 px inset shadow. | [visual](visual.md) |
| 6 | [ariakitjs](https://www.instagram.com/reel/DgdtYwuCZlV/) | 00:21–01:18 | A 500 ms close delay feels slow. The near-edge triangle misses some routes. At 00:56 connect all four corners to the pointer, redraw on movement and recheck after a 50 ms stop. | [flows](flows.md) |
| 7 | [diego.a.does](https://www.instagram.com/reel/Dfc-Q-0yy0W/) | 00:00–00:20 | Pair cream/ink with burnt orange, navy/white with hot pink or charcoal/sand with electric blue. The example uses contrast to highlight the main action. | [visual](visual.md) |
| 8 | [charles.unemployed](https://www.instagram.com/reel/DgQVS1SR235/) | 00:00–00:47 | 00:00 press .97, enter .95, skip repeat tooltips and anchor popovers. 00:07 compare 400/180 ms, instant keyboard moves, stationary hover parent and 44 px target. 00:17 ease-out for entry/exit, ease-in-out for travel, hover media query and custom curves. 00:26 Copy/check blur 2 px. 00:28 stagger 70 ms, exit in place, arc, scale 1→1.3→1 with shadow, rolling digits. 00:37 separate will-change demo for shaky transforms. | [motion](motion.md) |
| 9 | [bendoescareer](https://www.instagram.com/reel/Df7ehKURrLy/) | 00:00–00:19 | Anticipation, squash, follow-through, arc, edge resistance and secondary reaction. Compare target distance, choices, salience, feedback under 400 ms and short motion under 300 ms. 00:14 reverse in flight, tilt toward pointer, skip repeated effects and emphasize completion. | [motion](motion.md), [flows](flows.md) |
| 10 | [charles.unemployed](https://www.instagram.com/reel/DfSbDWhR2bi/) | 00:00–00:29 | Audit habitual pills, styled words, tight tracking, excessive rules, opacity variants, bordered containers, diagrams, verbose copy, faux code, section numbers, eyebrows, mono type and gradients. Keep useful structure. | [visual](visual.md) |
| 11 | [jonahwest.ai](https://www.instagram.com/reel/Dg8ERhYIRP2/) | 00:00–00:25 | 00:00 pointer tilt with glare, staggered digits, soft text swap, confetti and stretching actions. 00:06 scale/blur icon swap, success check, neighboring avatar lift, spring overshoot, decaying shake. 00:13 clear dissolve, skeleton crossfade, trailing line and shimmer. 00:20 menu morph, faster toast exit, like particles, arrow extension and drawn checkbox tick. | [motion](motion.md) |
| 12 | [charles.unemployed](https://www.instagram.com/reel/Df2jIVJxcTM/) | 00:00–00:47 | 00:02 .97 dialog entry over 250 ms, 00:06 press 150 ms, 00:09 shake 360 ms, 00:13 directional slide 350 ms, 00:20 intrinsic height 250 ms, 00:26 transform toast 300 ms. 00:32 suppress theme transitions, 00:36 tooltip delay/skip 600/300 ms, 00:42 spring and velocity, 00:46 bounded pull with 12/64/150 px constants. | [motion](motion.md) |
| 13 | [murphmaxxing](https://www.instagram.com/reel/DfsWbkrB6vN/) | 00:02–00:39 | Application security examples, including access enforcement and ambiguous identifiers. Keep authorization outside the UI. Handle denied access without exposing protected information. | [flows](flows.md) |
| 14 | [ariakitjs](https://www.instagram.com/reel/DgVq7kDSK1N/) | 00:12–01:50 | Equal 12 px radii leave a wider diagonal gap. 00:40 subtract 4 px padding for 8 px. 01:08 count a 1 px border for 7 px. 01:35 floor at half the outer radius, then return to the child token between one and two outer radii of inset. | [visual](visual.md) |
| 15 | [aniakubow](https://www.instagram.com/reel/De16ULetFoR/) | 00:20–00:49 | Compare dark gradient bands with a static feTurbulence SVG tile on an overlay pseudo-element at roughly 15% opacity. At full opacity inspect the grain itself. | [visual](visual.md) |
| 16 | [designmotionhq](https://www.instagram.com/reel/Dgsz_x1Bd42/) | 00:03–01:11 | Compare 24 px spacing and zinc 900 on 950 with stacked rules. Use one divider per boundary, 6–8% white for subtle decoration, a 56 px text inset and horizontal table rules. Preserve focus, selection and identifiable fields. | [visual](visual.md), [checks](checks.md) |
| 17 | [motion_ui_interface](https://www.instagram.com/reel/Del7XTgsuwI/) | 00:03–01:30 | Show 32% of the next card, dim behind the modal, place warnings in context, offer postcode selection, connect steps and compare 24 choices with a shortlist of six. | [visual](visual.md), [flows](flows.md) |
| 18 | [charles.unemployed](https://www.instagram.com/reel/DgIYTG0xNrM/) | 00:00–00:59 | 00:05 button padding 10/20 px, regular body text, tinted gray, Delete apart from Save, 1.1 heading line height and layered shadows. 00:21 sentence case, tinted ink and baseline alignment. 00:31 persistent labels, shared hue, toast padding 12/24 px and specific verbs. 00:44 heading margins 48/8 px, muted dark accents, aligned numbers, stacked text gap, empty-state action and prominent landing CTA. | [visual](visual.md), [flows](flows.md) |
| 19 | [niki.aroca](https://www.instagram.com/reel/DfqOgGco3yg/) | 00:03–00:27 | Check relevant policies, consent, collection, analytics and embeds. Review text alternatives, contrast, keyboard forms, labels, real reviews, claims, contact details and image rights. Flag unresolved policy questions. | [flows](flows.md), [checks](checks.md) |
| 20 | [theecommguy](https://www.instagram.com/reel/DgOXXIOtR2O/) | 00:00–00:48 | 00:00 pulse on success, 00:05 expand in place, 00:09–14 crossfade Copy/check with scale and blur, 00:15 edge resistance, 00:20 masked reveal, 00:25 dim behind focus. 00:30 reduce frequent motion, enlarge nearby targets, simplify choices. 00:44 the tenth tip is feedback under 400 ms. | [motion](motion.md), [flows](flows.md) |

## Resolving differences

- **Corners (1, 14).** Shared centers solve the tight case. Once the gap is
  large, favor the component's own identity.
- **Decoration (5, 7, 10, 15).** Begin with readable roles and brand choices.
  Add a material effect only to solve a visible problem or express a specific
  art direction.
- **Separators (16, 17).** Remove redundant boxes around settings. Keep the
  connector when it explains the order of steps.
- **Motion (8, 9, 11, 12, 20).** An occasional confirmation may warrant an
  expressive transition. Frequent controls need prompt, stable feedback.
  Separate blur during state swaps from the layer hint in reel 8. Measure
  first feedback separately from duration. Check spring velocity handling
  against the installed animation API before applying reel 12.
- **Progress and trust (2, 13, 19, 20).** Acknowledge actions promptly and
  reflect actual system state. Never infer completion, access or consent from
  presentation.
