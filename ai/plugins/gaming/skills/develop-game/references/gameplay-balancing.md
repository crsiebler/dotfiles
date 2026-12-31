# Tune a gameplay decision

Use the existing rules, intended experience and requested scope. For a
diagnosis, report the evidence and next test within the allowed limits.
For tuning, compare the smallest change that could improve the decision.
Keep unrequested mechanics out of the build. If the request leaves a
design choice open, consult the relevant pattern in `design-game` when
available. Keep the work in the current development mode.

## Establish a comparison

1. Locate the decision, available information, cost, payoff and recovery.
   Follow the [authoritative state](gameplay-programming.md) from input
   through simulation and presentation. Check for a bug before changing
   values. An invisible warning and a short reaction window need different
   fixes.
2. Choose a useful outcome and a failure to guard against. Record the
   baseline and trial values with units. Match the checkpoint, device,
   route and seed across builds. Change one factor where practical.
   Replay the alternative and a boundary where the preferred choice should
   change. Include learning and practiced play when evidence is available.
3. Check cheap rule boundaries first, then exercise the affected moment with
   actual controls. Use existing fixtures or authorized observations.
   Do not introduce analytics, collect player data or change live economies
   just to obtain a measurement.

## Pick only relevant evidence

| Decision | Compare | Watch for |
| --- | --- | --- |
| Take a risk or bank | Net gain per attempt and per minute, including failed runs and recovery | A single safe farming policy, lost banked gains or automatic cash-out removing the decision |
| Spend or conserve | Cost, refill time, action availability at zero and at capacity | Waiting or taking damage becoming the best source of resources |
| Chain or time an action | Qualifying hits, streak length, expiry reason, early and late input offsets | Repeated moves sustaining a chain, frame-dependent windows or inaccessible cues |
| Read a threat | Time from distinguishable cue to last viable response, active hit interval and recovery | Animation, occlusion or locked controls consuming the warning |
| Choose a build | Picks per eligible offer, outcomes by loadout, individual and combined effects | Unequal exposure, feedback loops, missing counterplay or a compulsory combination |
| Chase or recover | Gap before and after help, time to disengage, safe route from the edge | Profitable deliberate losses, unavoidable expiry damage or an unreachable safe area |
| Retry or compare a run | Retry input to first controllable frame, valid checkpoint splits and restored state | A fast transition with locked input, false progress, ghost collisions or stale events |
| Explore or rest | Clue visibility, alternate route time, reachable exits, time between threats | A shortcut skipping required state or a timer consuming the intended break |

For a timing change, define the clock, reference event, total window and
inclusive or exclusive edges. Exercise just inside, on and outside both
edges. Vary supported frame rates, pause, interruption and enabled assists.
Check normal-speed playback with reduced motion and alternative cues.

## Check variable rewards

Identify eligible events, base outcome, random draw, counter owner, reset
rule and persistence. For a guarantee on eligible event N, force misses
through N−1 and check that event N awards once. Test an earlier success,
an ineligible event, the first draw after reset and a natural success at
the boundary if the implementation still draws there. Check skip, retry
and reload with disposable state. A reveal must not commit a second award.

For a constant independent chance `p` before that guarantee and a reset
on every success, the expected long-run fraction is
`p / (1 - (1-p)^N)` for `0 < p <= 1`. At zero chance it is `1/N`.
Check the actual schedule before applying this model. A guarantee after
N misses would instead pay on attempt N+1. Track caps, currency sinks,
duplicates and interactions with other bonuses.

Use targeted seeds to reproduce boundaries. To estimate rates, sample
across seeds separately and report eligible attempts, awards, wait lengths
and variation. A single seed or short streak cannot establish fairness.
Avoid demanding an exact theoretical average from a random sample.

## Decide what to retain

Report baseline and trial outcomes alongside the alternative and failure
case. If a gain disappears when failed attempts count, revise the proposal.
Respect explicit targets. Distinguish a verified invariant, observed
behavior, player feedback and an untested prediction about enjoyment.
When evidence is missing, say which decision it leaves open.
