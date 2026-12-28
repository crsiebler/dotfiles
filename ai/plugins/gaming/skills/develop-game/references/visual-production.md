# Visual production

Work from the actual gameplay camera and the closest supported view. Identify
one visible defect before editing. Keep the same lighting, pose, seed and view
for comparison unless one of those is the variable being changed.
For a new scene, establish the [first playable blockout](scene-production.md)
before judging detail. For successive passes, [compare the same moments](visual-regression.md).

| Concern | What to inspect in play |
| --- | --- |
| Character | Silhouette, proportions, joint deformation, eye line, armor clearance and grip |
| Environment | Scale, believable use, joins, traversal clearance and foreground occlusion |
| Materials and light | Surface response, shadow contact, focal contrast and readability in motion |
| Animation | Weight transfer, planted feet, anticipation, impact, interruption and recovery |
| Camera and HUD | Sight lines, clipping, reticle alignment, action cost, focus and return of control |
| Audio | Timing at impact, competing voices, spatial cues, silence and caption equivalents |

Preserve editable sources and export only the intended runtime content.
For asset tasks discover `create-model`, `rig-model`, `animate-model`,
`build-modular-kit`, `create-sprites` or `create-gif` as appropriate.
For 3D character locomotion, consult `animate-model` before generating keys.
Carry the researched gait, joint limits, IK plants, FK recovery and upper-body
timing into playback. Match stride speed to actual controller travel. Rerun
automated foot slide, joint snap and loop continuity checks on sampled runtime
motion, including blends and speed changes. Report missing runtime evidence.
Use `create-scene` for a standalone backdrop, layered scene or filmed
sequence. Scrolling, occlusion and camera changes that affect play stay here,
including transitions to and from a cinematic.
For audio, use the runtime’s required provider and respect the project’s
source and spending limits. Consult `create-audio` only for compatible tasks.
Consult `design-game` for missing creative criteria and `design-interface`
for specific shared accessibility or layout checks. Do not start separate
design or release cycles for a reference lookup.

Compare a representative finished example in the game before batch export.
A correct import can still show sliding feet, intersecting gear or an unreadable
threat. Describe the observed defect and correct it at the source.
