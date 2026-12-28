# Prepare a rig for locomotion

Use the target anatomy, scale, movement references and rig specification.
For an existing skeleton, inventory its capabilities first. Reuse compatible
controls. Report missing controls and any required rig changes outside scope.

1. Map each deformation joint to its control, neutral pose, local axes and
   rotation order. For each side, record signed minimum and maximum degrees
   for allowed rotation and lock prohibited axes. Include hip swing and twist,
   knee flexion, ankle roll, trunk and neck rotation, shoulder swing, elbow
   flexion/extension, forearm twist, wrist flexion and radial/ulnar deviation.
   Check mirrored signs by posing each axis. Keep twist out of the elbow hinge.
   Use the applicable intersection of anatomical and mechanical ranges.
2. Where controls are in scope, enforce the limits in the correct local
   space for both FK and the IK solver. Test neutral, near-limit and attempted
   over-limit poses. Inspect the evaluated bones for hyperextension, flips,
   mesh collapse and interference. A control's displayed range alone cannot
   establish the deformed joint stays in bounds.
3. Give each support leg a foot IK target, stable knee pole and usable heel,
   sole and toe pivots. Check reach without unintended stretch. Provide a
   hip-led FK recovery chain. Match the solved ankle, knee and hip transforms
   in both directions before blending IK/FK influence. Compare the deformation
   pose on both sides of the switch. Check plant stability as the pelvis moves.
4. Check independent pelvis and chest yaw, neck and head compensation,
   and separate shoulder, elbow and wrist timing controls. Preserve any
   required grip. Pass the control map, contact offsets and measured limits
   to `animate-model`. Use temporary unkeyed poses for a rig-only check.
   Before generating gait keys, follow that skill's biomechanics research
   and per-movement plan. Keep rig tests out of delivered clips.
