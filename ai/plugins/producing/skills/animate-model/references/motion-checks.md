# Automated motion checks

Set tolerances from the rig scale, approved motion, effective frame rate and
consumer precision before keying. Run measurements on evaluated transforms
at every playback sample, including between authored keys, through switches
and across the loop boundary. Increase sampling for fast or subframe changes.
Check the reopened editable action and repeat on independently imported
delivery data, including any runtime motion reconstruction. Measure the
actual exported range and preserve the intended playback speed.

## Straight, constant-speed Blender gaits

Copy the [example plan](gait.example.json) into the project for each movement.
Replace all fixture values. Follow [locomotion](locomotion.md) for how to
choose and justify them. Resolve [check_locomotion.py](../scripts/check_locomotion.py)
from the loaded skill. With `skill_dir` set to its absolute root, check the
plan before authoring, then measure a working copy with the action active.

```sh
python3 "$skill_dir/scripts/check_locomotion.py" --plan walk.json
blender --background --factory-startup --disable-autoexec walk.blend \
  --python-exit-code 1 --python "$skill_dir/scripts/check_locomotion.py" -- walk.json
```

The first command checks inputs and derives stride intervals and speed.
`plan_only` cannot verify sources, joint coverage or motion. In a Blender
session the same script exposes `validate_plan(plan)` and `check_clip(plan)`.
Inspect the returned status when using these functions. The CLI prints
one JSON report among Blender's logs and fails on a violated threshold or
invalid input. It restores the frame and does not save the file.

- Specify the exact armature, active action and effective fps. For multi-slot
  actions supply the active slot identifier in `slot`. Isolate the action
  from other NLA tracks on a working copy. Keep the sample range within
  the bound slot's keyed or baked interval. Reconcile any frame shifts
  on import, including the contact windows. Evaluate with constraints
  enabled. Include the duplicate closing sample at
  `end` for a loop, even when the player excludes that frame. The range must
  cover whole strides to the nearest frame for a loop. A one-shot
  uses its actual end with `loop: false`.
- Use a nonzero world direction vector. `in_place` adds the planned travel
  to contacts only. `root_motion` measures world contacts directly and
  subtracts planned net travel from the endpoint position difference.
  Set metres per Blender unit correctly in the scene.
- List every plant for every foot. Each `offset` is a bone-local point in
  Blender units. Use the actual contacting surface, splitting heel, sole and
  toe windows as needed. Start and end are inclusive. On loops, start greater
  than end means a single plant spanning the seam. Use at least two distinct
  samples per window. Exclude swing and intentional rolls about another point.
- `limits_deg` gives signed [minimum, maximum] pairs for the specified
  rest-relative local XYZ Euler axes. Map each axis to anatomy first.
  In the example, X is elbow flexion or wrist flexion and wrist Z is
  deviation. Supply both sides and all applicable axes on the actual rig.
  `follow_through_frames` gives shoulder-to-elbow and elbow-to-wrist offsets.
  Compare these peaks and torso lean to the plan during playback.

## What must pass

| Metric | Maximum measured error or rate |
| --- | --- |
| `slide_m` | 3D distance of a planted marker from its initial anchor in metres, including cumulative drift and unintended lift. |
| `limit_deg` | Degrees outside any declared signed range, allowing only numerical tolerance. |
| `speed_deg_s`, `jump_deg_s` | Shortest local rotation per second and change in that angular velocity vector between consecutive intervals. Check every deform bone and any additional named joints. |
| `jump_m_s` | Change in world-space linear velocity between adjacent intervals to catch sudden joint translations. |
| `seam_m`, `seam_deg` | Loop endpoint world position and orientation mismatch after intended travel. |
| `seam_m_s`, `seam_deg_s` | Difference between the last incoming and first outgoing linear and angular velocity vectors. Calibrate finite-difference tolerances at the sampling rate. |

For turning or accelerating paths, moving supports, different joint
conventions, subframe sampling, runtime blends or other actions outside the
helper's scope, run equivalent automated checks in the project. Reconstruct
the actual travel transform over time, measure contacts in support space and
align both poses and velocities by the intended cycle transform. For a prop
loop, measure the moving object transforms. For an action without foot plants
or a one-shot without a seam, mark just those checks inapplicable.

Keep peak values, thresholds, frame and bone or object names with each result.
Correct the motion or a demonstrated measurement error, then rerun. Missing
samples, unavailable tooling and failed checks leave the clip unverified.
Preview the result at speed for style, believable weight, gaze and follow-through
even when the numbers pass.
