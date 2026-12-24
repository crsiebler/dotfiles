---
name: create-scene
description: Plan, compose, build or revise standalone 2D, 2.5D and 3D scenes. Use for illustrated backgrounds, layered parallax, dioramas, procedural environments, architectural visualizations, stills, cinematics and flythroughs. Use develop-game for playable changes, create-sprites for individual pixel-art sprites or sheets and create-gif for GIF assembly.
---

# Create a scene

Read [requirements](references/requirements.md). Identify the requested output,
style, intended audience, delivery constraints and existing sources. For a brief,
plan or critique, stay within that scope. Choose by the requested result. A
standalone composition can live in a game project. Use `design-game` for
player-facing design and `develop-game` for interaction, traversal or changes
to the playable camera. Individual assets belong to `create-sprites`,
`create-model`, `rig-model`, `animate-model` or `build-modular-kit`. Use
`create-gif` for assembling supplied frames into a GIF. Consult specialist
guidance as needed without starting another workflow.

## Choose how the scene represents depth

Use the brief, existing source and required views. Read only the applicable
guides. An isometric view can be drawn, layered or built from geometry. For
mixed scenes, combine the relevant checks where the elements meet.

| Representation | Guide |
| --- | --- |
| A flat canvas, tilemap or illustrated composition, even with editable layers | [2D scenes](references/2d-scenes.md) |
| Depth from relative layer motion, staged planes or a mix of artwork and geometry | [2.5D scenes](references/2-5d-scenes.md) |
| Spatial geometry, including a fixed view of a modeled world | [3D scenes](references/3d-scenes.md) |

## Compose and verify

1. **Direct the scene.** Turn the brief into [visible decisions](references/scene-direction.md).
   Name the subject, the physical event or story, what must survive revisions
   and what would spoil the intended look. Resolve only material uncertainties.
2. **Block out the scene.** Work on a project-local copy. Set scale and
   [frame the shot](references/cinematography.md) with rough shapes, layers
   or simple geometry. For generated detail or variants, keep a
   [reusable base](references/procedural-environments.md).
   Inspect the composition before investing in detail.
3. **Refine from evidence.** Use [matched previews](references/visual-iteration.md)
   to refine contrast, detail and any motion. Protect the strongest earlier
   result. Share early comparisons when useful. Continue against the brief
   within the agreed budget unless a required decision is missing.
4. **Deliver the requested format.** Follow [rendering and export](references/rendering-and-export.md).
   For an editable scene, verify it reopens with its dependencies. For a
   still or sequence, check the delivered media itself. Skip motion work for
   stills and full exports for preview-only requests.

Return paths to the requested outputs, source and useful comparisons, how to
reproduce the chosen view or sequence, and any unresolved defects or checks.
Distinguish what was authored, rendered, inspected and measured.
