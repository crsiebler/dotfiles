---
name: build-modular-kit
description: Build or extend a reusable Blender environment kit of interoperable pieces such as walls, corners, doorways and floors. Verify grid placement, rotated joins, material continuity and assembled layouts for game use.
---

# Build a modular environment kit

Read [requirements](references/requirements.md). Use `create-model` for a
standalone prop. Use this workflow when pieces must be interchangeable or
assemble into multiple layouts.

1. **Define the interfaces before detailing.** Read the project grid, unit,
   orientation and export conventions. Record the module list, footprint, grid
   stride, wall thickness and height, pivot, connector location/direction,
   allowed rotations, material scale and any doorway or actor clearance.
   Distinguish a tile center from an edge or corner pivot. Establish which
   piece owns the corner volume so a turn introduces neither a gap nor a
   double wall. Derive tolerances from the project's scale.
2. **Prove a small layout first.** Block out a straight, a turn and an opening
   (or the equivalent interfaces for the requested family). Put pivots and
   connectors on the grid. Instance these masters into a separate assembly.
   Build a run and a closed loop using integer grid steps and allowed rotations
   alone. Correct the source module if a join requires a hand-adjusted offset.
3. **Finish the family.** Share materials where intended and maintain texture
   density, trim alignment and normal direction across seams. Keep distinct
   variants identifiable at game scale. Add collision, levels of detail or
   engine metadata only when required by the consumer.
4. **Test combinations.** Check straight-to-straight, straight-to-corner,
   doorway-to-wall and opposite-facing placements. Measure connector position
   error and opposed facing directions in world space; inspect assembled
   corners, floors and trim for gaps, overlapping faces, z-fighting, lighting
   seams and texture discontinuities. Measure clear opening width and height.
   For a requested traversal claim, use the target actor's actual collider and
   movement in the target engine. Dimensions alone are a geometric check.
5. **Deliver reusable parts.** Save named editable masters and a separate
   demonstration assembly. Export only the requested modules, with consistent
   local origins, hierarchy and scale; keep demonstration instances out of
   individual exports. Reimport the exported parts and repeat the representative
   joins. Deliver paths and a placement table listing each module's footprint,
   pivot, sockets and rotations, with measured results and remaining limits.
