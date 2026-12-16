---
name: animate-model
description: Author or revise Blender animation clips on an existing 3D model, armature, or articulated prop. Use for keyed motion, skeletal actions, loops, contact timing, and checking exported clips for a game.
---

# Animate a 3D model

Read [requirements](references/requirements.md) for live and background Blender
options. For a planning request, describe the poses, timing and verification.
Use `create-model` for static geometry and `create-sprites` for 2D sprite-sheet
animation.

1. **Inspect the motion target.** Identify the file, object or armature, bind
   pose, controls, existing actions and slots, NLA tracks, frame rate, and clip
   names. Read the project's rig and export contract when a runtime clip is
   requested. Check that the required joints or object pivots exist. A hinged
   prop can use object transforms; a skeletal character needs a compatible rig.
   If rigging or retargeting is required, identify the missing input and resolve
   that scope before changing the skeleton.
2. **Define the clip.** Record its purpose, duration, effective frame rate,
   start/end convention, loop behavior, root-motion policy, and contact events.
   Derive names and timing from the consumer. For example, a one-second cycle
   at 24 fps spans 24 frame intervals. A duplicate closing pose is useful for
   authoring; including it twice in looping playback can introduce a hold.
3. **Author on a working copy.** Use a new named action or duplicate the action
   being revised. Bind the correct target and action slot. Preserve existing
   actions, rest transforms, bone names, weights, and unrelated scene content.
   Before replacing an action's only user, retain it on the working copy
   (for example, set its fake user so Blender saves the action).
   Block the defining poses first, then refine spacing, transitions, arcs and
   interpolation. Key the intended channels. For an in-place clip, check root
   displacement separately from the motion of the hips or body.
4. **Inspect motion over time.** Scrub or render key poses and intermediate
   frames from the intended camera. Inspect planted contacts in world space for
   sliding or penetration. For a loop, play two cycles or sample across the seam
   to check pose and velocity continuity. For one-shot motion, check anticipation,
   impact or contact, and the final settle as appropriate.
5. **Verify the delivery format.** Save and reopen the editable animated
   `.blend` in a separate session. Check that the new and prior actions are
   available and bind to their intended targets. For an
   export, select the intended action and target hierarchy; exclude unrelated
   actions and NLA tracks from the export while retaining them in the source.
   Check the exporter's clip naming option when it merges active actions into
   one clip; the emitted name can differ from the Blender action name.
   Bake constraints or other unsupported channels on an export copy if needed.
   Use the consumer's skeletal or object-animation import path and any required
   sidecar. Reopen the export independently and check clip names/count, duration,
   target bindings, sampled transforms, and the loop or final pose. Report the
   source and export paths, clip range and fps, checks performed, and any
   untested runtime behavior.
