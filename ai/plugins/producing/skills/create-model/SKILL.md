---
name: create-model
description: Create or revise an editable 3D model in Blender from a brief, reference, or existing scene. Use for props, modular environment pieces, mesh and material changes, and verified static game-asset exports.
---

# Create a 3D model

Read [requirements](references/requirements.md) to select an available Blender
backend. For a planning request, give the modeling sequence and acceptance
checks. Use `animate-model` for motion on an existing asset and `create-sprites`
for pixel-art sheets.

1. **Establish what the asset must do.** Read the project art brief and the
   target importer's contract when applicable. Identify the subject, dimensions
   and units, intended viewpoint and viewing distance, pivot, material treatment,
   and requested deliverables. Take budgets and export settings from the consumer.
   For an unspecified visual detail, make a reversible choice and state it.
2. **Identify the working copy.** Inspect the scene path, save state, collection
   hierarchy, and target objects before editing. In a shared scene, work on a
   separate copy of the asset and make mesh or material data single-user before
   changing it. Preserve the source file, unrelated objects, and unsaved work.
   Use a fresh project-relative destination for a requested variant. If the
   asset depends on other objects or files, keep the dependencies it needs.
3. **Block out at the intended scale.** Establish footprint, height, silhouette,
   and contact points before adding detail. For modular pieces, check a pair
   snapped together at the intended grid interval. Inspect front, side, and
   intended gameplay views; resolve floating parts or an unreadable silhouette
   while the geometry is still simple. For characters intended to walk or
   run, preserve measurable limb lengths, joint pivots, heel and toe contact
   surfaces and clearance through the planned stride. Pass dimensions and
   rest axes to `rig-model`. If motion is requested, use `animate-model` for
   biomechanics research and gait planning before any locomotion keys.
4. **Finish the editable model.** Name objects and materials for their roles.
   Keep useful modifiers editable. Check normals, shading, and texture scale;
   add UVs or bake procedural materials when the target format requires them.
   Measure the evaluated geometry in world space, including modifiers and parent
   transforms. Set the origin to the requested pivot without moving the mesh.
5. **Deliver and check the result.** Save the editable `.blend`. When an export
   is requested, export just the intended hierarchy and dependencies. For a
   static asset, use the intended evaluated pose, disable animation export, and
   check that the exported file contains zero clips. Reimport it
   into a fresh scene or run the target importer. Check dimensions, orientation,
   pivot, object count, materials, and texture resolution against the brief.
   Inspect a preview at gameplay scale. Report the paths, measurements, and
   actual visual/import checks; distinguish a Blender round-trip from an engine
   import. State any check the available tools could not perform.
