# Focused playtesting

Reproduce a short player journey from a safe save, seed or checkpoint.
Use real controls for the behavior under test. Fixtures may establish setup.
For browser interaction follow the project's `verify-interface` guidance.
Match device, input, quality, viewport and starting state between comparisons.

- For lighting or a material, compare the same shot at gameplay distance.
- For animation, sound or camera, inspect playback through the transition
  and return of control. A still cannot establish timing.
- For HUD changes, include the relevant busy or blocked state, an alternate
  supported input and legibility against the moving scene.
- For balance and navigation, repeat the decision with a meaningful alternative
  or boundary. Use targeted seed samples and measure the changed outcome.
  See [gameplay balancing](gameplay-balancing.md) for unintended incentives
  and recovery checks.
- For retry and personal records, compare early and late losses with a valid
  finish on disposable state. Check displayed progress against the course
  and verify which records survive. Repeat the restart and measure from
  retry input to a working action in ticks or elapsed time. Replay the same
  inputs with different ghosts or none to check that playback cannot steer,
  collide, trigger events or change the result.
- For shared renderer changes, check representative consumers and measure
  affected workloads. For persistence, prioritize loss and recovery scenarios.

Separate observations from hypotheses. Record the input, expected effect,
observed result and next adjustment. Retain the smallest useful comparison.
Use test summaries and targeted failure excerpts. Reuse valid evidence.
Investigate unexpected differences before rerunning. Bound retries by new
information and the user's budget. Preserve failures and avoid exhaustive
suites during unrelated iteration.
