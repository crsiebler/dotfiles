# Execution economy

This is a bounded decision policy for the existing main-session dispatcher, not
a task registry, scheduler, replacement test harness or change to acceptance.
Use the runtime's actual supported capabilities and existing project tools.

## Budget and stop conditions

For each phase define the next measurable result (patch, focused check, receipt,
review, or commit), its deadline/timeout appropriate to the work, and ownership.
After two failures for the same cause without new material evidence, stop that
path. Do not repackage the same attempt under a new model, wrapper or agent.
After two unchanged observations of a live run, stop inspection and use a
supported blocking/event wait or checkpoint and yield. Never treat repeated
heartbeats, receipt hashing, context reconstruction or unchanged state as
progress. If the phase budget expires, checkpoint and report the blocker; only
materially new evidence or explicitly authorized continuation can open a new
bounded phase. Existing review and remediation pass limits are stricter where
applicable. Continue independent eligible work only within the remaining budget.

## Long checks and evidence

- Select one existing project runner, resource owner, immutable candidate
  identity, command, output directory, timeout and expected terminal receipt.
  Validate cheap prerequisites once (including test environment) before the
  full workload. Run targeted unit/contract checks while iterating.
- A long running process is not a model task. Launch once using an authorized
  supported yielding/blocking tool; retain its handle and wait for a meaningful
  completion or failure event. Dispatch truly independent non-conflicting work
  when eligible. If the tool offers neither an event nor a blocking wait with
  usable duration, checkpoint the handle and yield control instead of inventing
  a sleep/poll loop, daemon or scheduler. An uncertain launch requires ownership
  reconciliation before any retry.
- Use the existing runner's deterministic results and logs. If needed and within
  the assigned story, extend it minimally to produce a small machine-readable
  terminal receipt: candidate ID, run ID, owner, command/profile, timestamps,
  exit status or interruption, passing/failing and unrun cases, measured results
  and evidence paths. Raw detailed logs remain on disk. Read the summary, then
  targeted failing evidence; do not dump multi-megabyte logs into context.
- Classify a failure as product, fixture/environment, infrastructure or uncertain
  using the receipt. Retry only with an identified reason, bounded new evidence
  and verified candidate/ownership. Preserve existing valid results according to
  the governing verification contract; a changed candidate invalidates affected
  results and a missing receipt is never passing evidence. Do not restart an
  entire workload or rebuild a package merely because a coordinator lost context.
- Run complete required checks against the exact integration candidate at the
  declared verification gate. Do not reduce sampling, acceptance, native
  evidence, sanitizers or independent review to save time. Prefer the smallest
  focused debug check that establishes a repair before repeating a full profile.

## Context boundaries and handoff

Use one main dispatcher at a time. Keep a compact current checkpoint in the
existing progress journal, not a second tracker, containing only the next
action, last verified delivery, exact candidate/base/branch/worktree, dependencies,
owner and live handles, applicable checks/results and artifact paths, reviewer
ID and consumed passes, phase budget and blockers. Refer to older evidence
instead of copying it. Preserve all prior journal entries and completed stories.

At a verified story or phase boundary, assess context pressure and rotate when
repeated compaction or large context makes continued inference uneconomical.
At interruption or persistent blocker, write the checkpoint and
return control. Never start another dispatcher automatically. A fresh session
may take over only when explicitly authorized, the prior dispatcher is quiescent,
and ownership, live check handles, pending candidates and consumed review and
phase budgets are reconciled. The new main session starts with the checkpoint,
deltas, current story and applicable contracts; inspect earlier logs only when
needed for a gate. Never restart the plan or refresh exhausted review attempts
merely because of a new session.

## Useful concurrency and review

Use direct main-session implementation for small, routine or serial work.
Fill eligible capacity with at least two substantial independent tasks when
available and justified by the shared resource and integration queue limits.
Do not manufacture parallelism around a single exclusive device or test.
Use focused worker results, batch coordination, only changed state at handoff,
and a single integration lane. Keep the existing routine staged self-review,
bounded independent high-risk review, and independent final integrated review.
Do not add a second approval or review layer.
