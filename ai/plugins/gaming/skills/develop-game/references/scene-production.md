# Build a playable scene

Start at the first uncertain step. Use the existing project, art direction
and target settings. Identify what the player must notice, decide and do,
and one visual property to preserve. Check the active camera, lighting,
quality settings and effects on a test frame before tuning a feature that
may be disabled or unavailable.

1. **Play the blockout.** Build enough simple geometry for the approach,
   decision and exit. Use the actual actor, collision and controls. Compare
   the usual route with a difficult view such as backing into a corner or
   entering from below. Resolve scale, framing, clipping and navigation
   before dressing the space.
2. **Finish one area.** Show how a place works through wear, maintenance,
   damage or occupation. Shape foreground depth without masking the action.
   Check light and material response on nearby surfaces and the silhouette
   of the next objective. Keep common geometry editable. For weather or
   time variants, isolate overrides and seed generated detail so a change
   can be replayed without rebuilding the base.
3. **Watch the transition.** Use a cheap preview at normal speed to catch
   rushed turns, flicker, sliding contacts or distracting particles. Exercise
   actual inputs through the reveal, interruption or skip, then regain control.
   Check camera recovery, aim, HUD, cue timing and player state as applicable.
   Repeat with target settings where preview quality can conceal defects.
4. **Correct and compare.** Use [matched captures](visual-regression.md)
   before repeating a pattern across the level. Recheck the base and an
   affected variant. Keep earlier successes visible while fixing the largest
   discrepancy. Inspect difficult details at delivery scale before a costly
   bake or batch. Offer previews for steering when useful. Proceed against
   agreed criteria within scope unless a decision is genuinely unresolved.

Verify the integrated result through [focused play](playtesting.md). Use
[profiling](optimization.md) for real-time cost claims. A rendered camera
path alone cannot establish visibility under free input, collision, frame
pacing or recovery. Preserve required qualification for the actual candidate.
