# Compare visual passes

Use the smallest repeatable comparison that can reveal the defect. A local
surface change may need one matched view. For action, camera or effects that
change over time, capture a sequence and inspect it at normal playback speed.

## Reproduce the moment

- Keep the best verified pass as a separate baseline with its revision,
  assets, capture settings and paths. Keep a failing example when diagnosing
  a regression. Label a first capture as provisional if no baseline exists.
- Record the checkpoint, seed, route or input trace, camera pose and lens,
  lighting, viewport, quality and device. Keep them fixed except for the
  variable under study. Use the project's existing capture or replay tools.
- Choose timestamps or simulation ticks around anticipation, peak change
  and recovery. Reset to the same state, allow identical warm-up, then
  advance from that state to each sample. Replay stateful effects in order.
  Confirm that events align before comparing frames. When timing itself
  changes, preserve elapsed times as well as the corresponding event views.
- If exact replay is unavailable, match by visible landmarks and events
  across comparable attempts. Record the variation and limit conclusions.
  Never force live input onto a fixed clock just to match an offline view.

## Make a decision

Compare the same full views side by side, then crop the suspect region at
target resolution. Check the intended gain and a feature at risk elsewhere.
For example, a brighter flare may now hide the opponent's wind-up. Review
playback for how long the cue disappears and try responding in play. Pixel
differences can locate a change but cannot decide whether the cue still works.

Identify the pass, time, visible loss and player consequence. Change one
cause while protecting named successes, then repeat the affected samples
and input. Keep failed attempts distinct. Promote a candidate only after
the defect improves and protected cues survive. If it regresses, retain the
earlier best as the reference and build the next attempt from a safe working
copy. Preserve unrelated edits and any required evidence.

Report the comparison paths, observed tradeoffs and unverified cases.
Bound further passes by remaining budget and new evidence. A missing capture
or mismatched setup leaves that comparison unresolved.
