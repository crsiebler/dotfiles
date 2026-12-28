---
name: rig-model
description: Build or revise a Blender deformation skeleton, locomotion IK/FK controls, anatomical joint limits, mesh weights and attachment sockets for an existing 3D character, creature or articulated model. Verify bind pose and export compatibility.
---

# Rig a model

Read [requirements](references/requirements.md). Use this workflow when the
missing deliverable is a rig or a corrected skin. For motion on a compatible
rig use `animate-model`; for new geometry use `create-model`.

1. **Establish compatibility.** Identify the mesh, existing armatures, linked
   data, shape keys, actions and the target consumer. If the project has a
   skeleton template, read its joint IDs, parenting, rest axes, handedness,
   root-motion convention, influence limit and socket transforms. Keep a
   compatible skeleton when revising weights. A rig replacement that breaks
   existing clips or attachments needs explicit scope.
2. **Work on a sibling file.** Inspect transforms, scale and rest shape. Isolate
   the target and make shared mesh/armature data independent before editing.
   Align deformation joints to actual pivots and keep names and bone roll
   consistent across mirrored limbs. Separate authoring controls from exported
   deformation joints. Preserve required hierarchy and bind matrices.
   For locomotion rigs, follow the [joint and control checks](references/locomotion-rig.md)
   before binding or revising controls. Keep weight-only work within scope.
3. **Bind and refine.** Choose rigid parenting for rigid pieces when the
   consumer accepts it, or skin them to one joint. For organic joints, distribute
   influence through the bend. Inspect *all deforming vertices* for zero weight,
   unknown groups, nonfinite or negative weights and excess nonzero influences.
   Check each vertex's weight sum against the consumer's normalization target
   and tolerance, including vertices already within the influence limit.
   Where pruning is required, retain the dominant allowed influences, normalize
   the retained weights, and inspect the resulting deformation. Recheck affected
   seams, clothing and asymmetrical details after mirroring.
4. **Qualify movement and attachments.** Use temporary test poses on a copy:
   neutral, flexion, extension and twist at representative joints. Inspect for
   collapse, separation and stray vertices from the intended camera. Attach a
   simple asymmetric marker to each required socket to check both position and
   forward/up axes through motion. Restore the intended rest or default pose
   and exclude test poses and markers from a production export.
5. **Check the delivered rig.** Save and reopen the editable source. For an
   export, reimport the actual delivered file in isolation and compare joint
   hierarchy, bind pose, per-vertex weight sums, maximum influences and
   attachments to the contract. A socket may live in a project sidecar; check
   it through that consumer when applicable. Report source/export paths,
   measurements, inspected poses, compatibility limits and any pending engine
   playback or visual checks.
