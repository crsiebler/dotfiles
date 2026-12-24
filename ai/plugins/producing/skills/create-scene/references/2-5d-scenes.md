# Stage a 2.5D scene

Identify how the viewer perceives depth. A painted skyline might scroll
behind a pier. A cutout figure might cross a modeled bridge. Establish the
allowed view range, projection and reference plane before placing detail.
Keep the supplied art style consistent across flat and spatial elements.

1. **Anchor the layers.** Register planes to a common origin and scale.
   Record draw order, pivots, depth and any masks. Align feet, shadows and
   ground contact with the reference surface. Check foreshortening and light
   direction where drawn shapes meet geometry.
2. **Plan depth and movement.** For parallax, choose relative travel from
   apparent distance. Near layers usually traverse more of the frame than
   distant ones. Use one source of displacement per layer so projected motion
   and manual offsets do not double the effect. Keep rigid attachments on
   the same motion path. For a fixed diorama, establish depth by overlap,
   scale and shadow without inventing a camera move.
3. **Cover the entire view.** At each extreme of pan, zoom and tilt, map the
   visible area back onto each layer. Extend artwork into exposed regions,
   including behind moving occluders. Check repeat seams, thin plane edges,
   transparency sorting and sudden changes of which object draws in front.
4. **Test the illusion.** Inspect the most crowded overlap and the widest
   reveal. For motion, watch at normal speed in each supported direction,
   including reversals and loop boundaries. Look for drift, jitter, sliding
   contact and gaps. If a requested angle exposes an unfinished side, extend
   the source or use spatial geometry. Report any remaining view limits.

For example, keep a pier lamp attached to its post during the pan. The far
shore should move more slowly, and the water behind the post must still
cover the frame as the post leaves it.
