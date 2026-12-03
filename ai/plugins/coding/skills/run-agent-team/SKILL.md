---
name: run-agent-team
description: Execute an authorized coding plan autonomously with parallel agents in the normal main session, isolated worktrees, automated verification and bounded review. Use for explicit multi-agent requests; not planning-only work, simple edits, or installing a separate runner.
---

# Run Agent Team

Read [requirements](references/requirements.md) and the
[team execution contract](references/team-execution.md) before execution.
Dependency setup, installation, publication and live model experiments remain
separately scoped.
Use trusted runtime identity and inspect actual native capabilities. This skill
is AI harness agnostic; no particular harness or custom primary is required.
Do not start a new controller,
scheduler, service, or task registry.

## Harness-specific entry (conditional)

Use the active harness's supported skill-selection mechanism. Read the
[Codex CLI entry](references/codex.md) only for a Codex CLI skill invocation.
For other harnesses, inspect their actual entry and native delegation controls;
never assume those CLI commands or synthesize missing tools.

## Entry and ownership

Invoke this workflow explicitly in the normal main AI session.
Do not make requirements, planning or ordinary coding methods call it implicitly.
An explicit user request to implement an approved plan, including a goal,
authorizes its initial and subsequent scoped local commits without another
approval prompt. Follow [commit authority](references/story-execution.md#authorization-and-prepared-branch)
for initial plan/checkpoint contents, continuation and exclusions. A bare goal
label or planning request does not authorize execution.
An adequate approved story plan is required input. If missing, report the exact
input gap; do not invoke a planner or regenerate the plan. Normal coding skill
discovery applies when coding begins; no development skill or coordinator role
is an orchestration prerequisite.

The main thread is the sole integration owner and the only dispatcher. It owns
native worker/advisor/reviewer calls, version control, worktree lifecycle,
shared integration files, merging/conflict writes, staging, review coordination,
commits, canonical task markers, append-only progress and bounded memory.
Delivery ownership does not require doing every source repair: follow the
[handoff and remediation rules](references/team-execution.md#handoff-and-remediation)
to return substantial bounded repairs to a worker with exclusive write ownership.
Follow this skill directly. No custom coordinator selection, nested
delegation or primary-agent switch is required. The five custom roles supply task
contracts, not another dispatcher. Do not proxy-spawn for a child, delegate
orchestration or run competing dispatch loops. Before taking over a
prior run, verify its former dispatcher is quiescent and reconcile all live
worker/reviewer IDs, assignments and consumed budgets. Uncertain ownership blocks
takeover.

## Preflight and dispatch

Before implementation edits or worker dispatch, check the approved plan's
execution-readiness record against the actual scope, environment and capabilities.
All applicable approval gates and manual prerequisites must be resolved for
unattended launch; a blocked record is not an executable handoff. Reuse unchanged
grants and verified evidence. For a legacy plan without a record, assess these
gates before starting without regenerating the plan or invoking a planning skill.
Do not defer known human dependencies into a story. New mandatory gates stop
affected work; conversational approval never bypasses runtime permission prompts.

In the existing checkpoint, record authorization separately from demonstrated
capability: target host/environment, acting identity, scoped operation and limits,
user grant, successful capability evidence, actual denials and validity conditions.
Reuse unchanged grants and observations across turns. Recheck when identity, target,
environment, permissions or evidence validity changes. A denial blocks the denied
operation; assess independently authorized operations against their own evidence.
Never change identities or routes to evade a denial. Ask only when the next required
action lacks authority or capability, rather than repeatedly reopening settled facts.

Apply [autonomous execution scope](references/story-execution.md#autonomous-execution-scope)
at launch and in every worker/reviewer packet. Carry the approved implementation
endpoint forward without adding manual QA, human test confirmation or release
gates. Unattended work in the current session is supported; it does not require
a separate runner, daemon or controller.

Use one compact capability/ownership preflight. Inspect actual callable native
worker/model/follow-up/session controls, installed pins and capacity. Require
direct worker/reviewer controls and same-session continuation for the applicable
early and integrated review gates. Apply [reviewer binding](references/story-execution.md#reviewer-binding):
use native role selection when supported, otherwise supply the complete reviewer
contract to an independent agent. No extra approval is needed solely because a
role-selection parameter is absent. Record selection
evidence and unknown effective settings
honestly; never install settings, bypass pins or omit the supplied review contract.
A file or role label proves no invocation capability. No capability-probe agents.

Keep one main session for coordination; rotate only through a reconciled,
authorized handoff under [execution economy](references/execution-economy.md).
Preferred models are
`gpt-6.1-sol` for coordination, `gpt-6-luna` for implementation and `gpt-6-astra`
for review, conflict analysis, architecture and cross-domain analysis. These are
preferences, not execution prerequisites. Follow the fallback and explicit-user
constraint rules in [runtime selection](references/runtime-selection.md).
Unknown coordinator model telemetry or a different installed reviewer model alone
does not block execution. Preserve the reviewer contract and all gates;
never bypass a role pin to obtain a preferred model. Stay within existing
advisor/review/remediation allowances and actual model-use scope. Do not silently
switch the main thread's model or install settings.
A model change does not reset review attempts, add a second gate or grant an
autonomous retry. Role definitions remain reusable without model pins.

Read [execution economy](references/execution-economy.md) before dispatch and
qualification. Record a phase budget and compact checkpoint.
Stop admission on the affected path at the no-progress gate; continue only
independent eligible work within its phase budget. Do not supervise long
commands with repeated inference. Use existing deterministic runners and
terminal receipts, not a second orchestration layer.

Default to a target of up to four implementation workers; honor explicit user
limits and actual runtime/resource capacity. Apply
[capacity and queue control](references/task-concurrency.md#capacity-and-queue-control):
reserve required review capacity, distinguish observed occupancy from uncertainty,
and record a small explicit integration queue limit in the existing checkpoint.

When two or more eligible independent substantial coding tasks exist and the
grant, resources, capacity and queue limit permit, fill eligible capacity up to
the worker target before waiting for results, dispatching at least two. Refill available
capacity from ready tasks at the concurrency contract's event checkpoints.
Prioritize qualification, remediation and delivery when the queue is saturated;
useful concurrency and verified delivery matter more than occupied slots.
Do not split tiny work merely to manufacture parallelism. Serial exceptions
require an exact recorded reason:
dependency chain, overlapping ownership, exclusive resource, insufficient capacity,
unavailable capability/authority, integration queue pressure, or work too small
for useful partitioning.
Dispatch-before-wait is the operational rule; observed wall-clock overlap is a
separate verification result.

## Execute and deliver

Read this bundle's [story delivery](references/story-execution.md),
[concurrency](references/task-concurrency.md) and
[runtime selection](references/runtime-selection.md) contracts. Resolve resources
relative to this advertised installed bundle. For required independent story
review, separately discover review-story and embed its complete contract with
each story reviewer packet. For final integrated review, separately discover
review-code and load its references/integrated-delivery.md from the advertised
bundle. This workflow owns delivery. No planning or alternative execution
workflow is invoked.
At full completion discover archive-run for its executable archival capability;
resolve its helper/API contract from that loaded bundle, never sibling paths.
For enrolled runs, verify/bind metadata before the first checkpoint under actual
scoped authority; preserve existing manifests. Planning remains independent.

The Markdown checklist workflow uses the existing approved checklist and explicit prepared
branch, rejecting main/master/detached HEAD. The main thread validates missing
references, self-dependencies and cycles, then prepares clean task worktrees
under its lifecycle grant. Workers edit/check only assigned roots/paths.
The main thread owns admission, integration and shared state.
Worker packets identify feasible compilation/focused checks, required build hooks
and private outputs. Require actual check results before handoff; an explicit
source-only result remains unqualified until the required checks pass.

Read the exact existing approved plan and revision. Preserve story IDs, dependency
edges, acceptance criteria and completed evidence. Validate all references,
self-dependencies and cycles; use Kahn-style readiness ordered by priority then
document order. Release a predecessor only after verified integration checks,
bounded review and its authorized integration commit. A worker result or isolated
branch commit never satisfies that dependency.

Require clean committed task worktrees with explicit absolute paths, exact
non-main branches, approved full bases containing delivered prerequisites and
nonoverlapping owned paths. Verify actual containment, including symlinks, before
writes. Do not assume native spawn allocates a worktree or binds cwd; inspect
actual controls and verify the assigned root before writes. Use assigned paths
and working directories for files, Git and checks. Never copy dirty work to make a baseline.
Use private outputs and existing project controls for shared builds/caches/host
resources; serialize conflicts if exclusion cannot be established.

Integrate one bounded candidate at a time through the shared checks and risk-based
review. Use lightweight staged self-review for routine stories. For high-risk
stories and explicitly required early review, directly invoke an independent
agent bound to `reviewer` with the full story protocol/profile and preserve its
session. Allow one initial and at most one targeted pass per independent story
attempt. Do not add a worker
staged review, extra coordinator approval or reviewer-of-reviewer cycle. Apply
the loaded review-story reporting-only correction rule for mechanical report
defects, preserving the same reviewer/candidate, evidence and consumed passes.
Follow pre-commit evidence and provisional marker finalization; report delivered
completion only after a successful authorized integration commit. Keep evidence in progress,
not plan narratives or a new registry.

On failure, preserve candidate/history and block its dependent subgraph; continue
only safely isolated eligible work. Reconcile uncertain spawn/results through
native session state before any retry. Never duplicate a possibly-live owner.
Resume from observed plan revision, roots/branches/bases, live IDs, delivery
commits, reviewer session/passes and resource ownership. Take over prior dispatch
only after its owner is quiescent and the handoff is reconciled. Dispatch,
integration and canonical state remain owned by the main thread. Apply the
persistent blocker gate before further story work or review. Persistent
final review blockers require material-resolution evidence, not a new agent/model.

After all story commits land and writers are quiescent, run the independent
integrated review before declaring full delivery, even if the endpoint is local.
Use the approved delivery base if specified, otherwise the verified committed
baseline of the run. Supply the complete base-to-candidate change, plan criteria
and integration check evidence. Use the same independent binding safeguards as
for story review, with the integrated delivery contract in place of the story
packet. The main thread owns scoped remediation and verification. Commit required
fixes under the existing scope and use the bounded targeted follow-up on the
result. Keep existing story commits and markers as history if the integrated
gate blocks, and report the plan as pending final delivery.

Once integrated review passes, perform required archival under the shared
contract and actual authority. Report pending closeout
rather than fabricating success. No implicit push, post, install, deployment,
worktree removal or global configuration change.

Report actual dispatch/integration owners, task/session/model selection evidence,
parallel/serial decisions, worktree/base/path assignments, delivered commits,
checks/review, preserved blockers and archival status. Use
[verification](references/verification.md) only for separately scoped workflow
evaluation or activation, not additional per-plan delivery gates.

For coordination advice, load [the focused reference](references/coordination-advice.md) only when relevant.
