# From biomechanics to a keyed gait

## Before the first key

Research the actual movement before generating or revising locomotion keys,
including procedural blocking, retiming and retargeting. Inspect primary
biomechanics work, motion capture or frame-steppable footage with a known
timebase. Match anatomy, pace, grade, load, footwear and intent. For an
invented creature, explain the closest observed analogue and departures.
Record a link or asset ID, relevant table or time range, observation, and how
it changes the poses or timing. Separate measurements from artistic choices.
If relevant evidence is unavailable, state the gap and keep the gait unkeyed.

For human walking, these are starting points for comparison.

- Cadence and step length changed with speed in [Kavanagh, table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2674051/).
- Stride length affects pelvis and thorax coordination [Huang et al.](https://pubmed.ncbi.nlm.nih.gov/20171890/).
- The head can lead a turn while gaze remains controlled [Raphan et al.](https://pubmed.ncbi.nlm.nih.gov/11710455/).
- Shoulder and elbow peaks showed more than one timing pattern [Hejrati et al., equation 3 and discussion](https://stacks.cdc.gov/view/cdc/230877/cdc_230877_DS1.pdf).

Research other movements separately. A walk study cannot supply a sprint,
climb, quadruped trot or fixed wrist delay.

## Define each movement

Make a separate record for every walk, run, strafe, transition or variant.
For straight travel, adapt the [example JSON](gait.example.json) and run
the [plan check](motion-checks.md). All example numbers are synthetic.
For other paths retain the same evidence and parameters in project units.

| Record | Decide before blocking |
| --- | --- |
| Timing | Effective fps, frame interval, loop or one-shot, cadence in steps/min, which contacts count as steps, and steps per full stride. |
| Travel | Stride length in metres between successive contacts of the same foot, direction, speed and root-motion or in-place playback. For changes of pace, map these by phase. |
| Posture | Signed torso lean in degrees from vertical in the travel plane, measured on a stated pelvis-to-chest axis. Record changes on braking, loading and push-off. |
| Support | Per-foot strike, loading, stable plant, heel lift, toe-off, recovery and next strike. Identify the anchored point and surface for each phase, double support or flight where applicable. |
| Limits | Signed local min/max degrees per joint and side, neutral pose, order and axis mapping. Cover hip, knee, ankle, spine, neck, shoulder and forearm rotations, elbow flexion/extension, wrist flexion and radial/ulnar deviation. |
| Follow-through | Record pelvis and chest yaw peaks, gaze target, shoulder peak and two signed offsets in frames or cycle fractions, shoulder to elbow and elbow to wrist. |

Compute seconds per stride as `60 × steps_per_stride / cadence_spm`.
Multiply by effective fps for frame intervals. Divide stride length by
seconds per stride for travel speed. At 120 steps/min, two steps/stride,
1.2 m/stride and 24 fps, one stride spans 24 intervals at 1.2 m/s.
Frames 1–25 include the closing pose. Play frames 1–24. Reconcile rounded
timing with controller speed and retime contacts and offsets together.

Map anatomical ranges to the rig's neutral pose and mirrored axes. Use the
narrower of supported anatomy, equipment clearance and rig limits. Enforce
them in FK and IK, then check the evaluated pose. If controls or axes are
missing, consult `rig-model` within scope before attempting to compensate.

## Build and refine the movement

1. Place the pelvis over the support pattern. Key weight acceptance, push-off
   and clearance. Keep the travel root independent of pelvic sway and lift.
2. Match the IK target and knee pole to the incoming FK pose. Lock the
   contacting point to the ground or moving support in IK. Roll through heel,
   sole and toe as observed. Transfer the pivot when the point of support
   changes. Keep the knee tracking consistently and avoid reach singularities.
3. At release, match FK to the solved leg, then blend the influence out.
   Drive recovery from the hip in FK, fold and extend the knee and arc the
   foot clear of the ground. Match back into IK before the next load. Compare
   transforms either side of each switch for a pop or stretch.
4. Turn the pelvis with the advancing leg and layer torso counter-rotation.
   Tune amplitude and phase to the reference. Stabilize the head through
   neck compensation against a world-space gaze target. Preserve intentional
   vertical motion and look-ahead on turns.
5. Time shoulder swing against the opposite leg where anatomically appropriate.
   Stagger the elbow and wrist peaks by the measured or designed offsets.
   Ease through reversals, wrap delays across the seam and preserve grips.
   Compare silhouette, hand arcs, head motion and weight transfer at speed.
   Recheck limits, contacts and [automated measurements](motion-checks.md)
   after baking, retiming, compression or export.
