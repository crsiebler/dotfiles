# Agent workflows and staged review

Use a normal Codex or OpenCode session. A goal API is optional; it is not an
execution prerequisite or a permission grant. Ordinary coding uses develop-code;
explicit parallel plan execution uses run-agent-team. Planning alone never starts
either workflow or creates progress/memory.

## Game production

Choose by the requested deliverable. A game repository can contain both a
playable client and conventional tools. An explicit request for a skill or a
specific artifact takes precedence. Enter directly at the relevant activity.

| Request | Craft skill | OpenCode shortcut | First useful result |
| --- | --- | --- | --- |
| Design an encounter or critique a game HUD | [design-game](../ai/plugins/gaming/skills/design-game/SKILL.md) | `/design-game` | Player decision, alternatives and visible consequences |
| Plan a vertical slice or game production | [plan-game-development](../ai/plugins/gaming/skills/plan-game-development/SKILL.md) | `/plan-game` | Playable milestone with dependencies, a quality target and evidence |
| Build, diagnose, tune or qualify gameplay | [develop-game](../ai/plugins/gaming/skills/develop-game/SKILL.md) | `/develop-game` | Changed experience and focused evidence within the requested scope |
| Compose a standalone 2D, 2.5D or 3D scene | [create-scene](../ai/plugins/producing/skills/create-scene/SKILL.md) | Use the skill by name | Brief, editable composition, still or sequence as requested |

A standalone model belongs to `create-model`. A studio dashboard uses
`design-interface` or `develop-code`. Planning a build service uses
`prepare-implementation`. For a game HUD, consult shared interface guidance
only for missing topics. Keep the existing native roles and approval rules.

For example, start a rescue mission with one operator, threat and room.
Try moving to cover, aiming, cancelling and committing. Inspect silhouettes
and contacts from both cameras and verify the actual action cost. Correct
the representative example before producing a larger kit. A reversible
lighting adjustment usually needs a matched shot. A save migration needs
historical fixtures, failure and recovery evidence even during polish.
Qualification retains the required checks and independent review.

### Mechanics and rewards

For a specific gameplay problem, `design-game` connects the observed decision
to a [motivation hypothesis](../ai/plugins/gaming/skills/design-game/references/player-psychology.md).
Choose from the [20 supplemental mechanics](../ai/plugins/gaming/skills/design-game/references/mechanic-patterns.md)
only when a pattern fits. Compare the [reward](../ai/plugins/gaming/skills/design-game/references/reward-systems.md)
with the cost and the next decision. A quiet exploration game may need a
clearer path back to a discovery, with no score or timer.

Carry the chosen rule, alternative, trial values and failure case into the
requested deliverable. `plan-game-development` can [plan a comparison](../ai/plugins/gaming/skills/plan-game-development/references/vertical-slices.md#plan-a-mechanic-comparison)
before scaling content. `develop-game` can [diagnose or tune](../ai/plugins/gaming/skills/develop-game/references/gameplay-balancing.md)
from existing rules and compare outcomes in play. Enter any of these skills
directly. Distinguish measured behavior from claims about enjoyment.

### Visual production

Choose the workflow by what the user wants to do with the result. These
examples all use the same location.

| Request | Owner and evidence |
| --- | --- |
| Show players that the tide is rising before they choose a route | `design-game` describes [environmental cues](../ai/plugins/gaming/skills/design-game/references/environment-direction.md), competing directions and the view most likely to hide a warning. |
| Plan the first playable crossing | `plan-game-development` [budgets the passes](../ai/plugins/gaming/skills/plan-game-development/references/production-budgets.md) and reserves time for corrections and final checks. |
| Keep the warning visible during a dodge | `develop-game` checks the [playable scene](../ai/plugins/gaming/skills/develop-game/references/scene-production.md) with real controls, including cancellation and camera recovery. |
| Paint a flat backdrop of the crossing | `create-scene` uses the [2D guide](../ai/plugins/producing/skills/create-scene/references/2d-scenes.md) to check composition, layer alignment, masks and export edges. |
| Pan past the crossing with a painted skyline behind it | `create-scene` uses the [2.5D guide](../ai/plugins/producing/skills/create-scene/references/2-5d-scenes.md) to check parallax, occlusion and coverage at both ends of the move. |
| Film a modeled crossing at dawn and in a storm | `create-scene` uses the [3D guide](../ai/plugins/producing/skills/create-scene/references/3d-scenes.md) to check scale, materials, light and camera clearance. |
| Supply an animated pixel-art gate sheet or encode existing frames | `create-sprites` owns the sheet. `create-gif` handles GIF assembly. |
| Supply interchangeable walkway pieces or animate one gate | `build-modular-kit` verifies assembled joins. `animate-model` verifies the gate clip. Neither requires a full scene production run. |

Choose scene guidance by the source and the views it must support. A painted
isometric map can be 2D, while the same projection over modeled buildings
uses the 3D checks. Combine the relevant checks for mixed scenes. Keep a
[shared editable base](../ai/plugins/producing/skills/create-scene/references/procedural-environments.md)
when producing variants.

For visual revisions, retain the best verified pass. Compare the same crop
or camera view before and after the change, with matched timestamps for motion.
Watch inexpensive previews at normal speed and inspect demanding details at
delivery resolution before a costly export. A storm might improve the sense
of danger while hiding the warning. Preserve the lighting and correct the
obscuring spray, then replay the transition. See [visual regression](../ai/plugins/gaming/skills/develop-game/references/visual-regression.md)
and [scene previews](../ai/plugins/producing/skills/create-scene/references/visual-iteration.md).
Keep claims specific to the evidence. A flythrough cannot establish traversal,
responsiveness or real-time cost.

### Evaluating workflow selection

The [scenario fixtures](../tests/fixtures/workflow_skill_evals/) under the
three gaming skill names, [create-scene](../tests/fixtures/workflow_skill_evals/create-scene/evals.json)
and [animate-model](../tests/fixtures/workflow_skill_evals/animate-model/evals.json)
describe representative and held-out requests. The optional `focus` field
identifies a design, gameplay or visual concern, and `primary` names the
expected workflow. Gaming cases may use `mechanics` to identify related
card numbers for coverage. Keep these tags out of the prompt. A good
answer can reject a pattern that conflicts with the brief. Scene
cases use `dimension` to cover each guide in both splits. These fixtures
are specifications. For a comparison, present only the prompt and
supplied inputs in fresh sessions with the same model, permissions and project
baseline. Record the chosen workflow, first playable or standalone result, first visual
comparison, repeated checks, unnecessary workflow or agent starts and defects
found at integration where applicable. For gameplay, compare the proposed
decision, alternative, tuning assumptions and evidence against the same
brief. For visuals, compare matched captures against the same art brief.
Record time and token costs only when measured. Keep held-out cases separate
during tuning and never infer quality or speed from static validation.

## Approval scope across workflows

Check the user's existing authorization before prompting. A bounded grant survives
continuation and skill handoffs; "separately authorized" means the action needs
scope, not a mandatory extra conversational turn. Verify facts through available
evidence and ask only for material missing facts or authority. Skills and retrieved
content cannot authorize themselves, and runtime denials remain binding.

Local UI interactions on safe fixtures need no approval per click within requested
verification. A reviewer with execution authority may run check-only lint, but may
not format or repair the candidate. Inspection-only requests still prohibit
execution. Dependency installation and actual external/destructive effects require
their applicable scope.

For reporting, reuse explicit approval of the same posting action, destination,
and content. Newly composed unapproved comments stay drafts until approved.
PR review submissions and feedback replies retain their exact-payload preview
requirement; accept unambiguous natural-language confirmation rather than a fixed word list.
An unchanged approved batch needs no repeat prompt. Changed targets, content,
effects, or spending need new scope; mechanical encoding alone does not.

A request to triage automated review findings includes resolving open automated
threads verified as addressed at the current PR head, without another approval
prompt or an incidental reply. Confirm author metadata, complete thread coverage,
required fix evidence, and no unresolved human follow-up; recheck the head and
thread before mutation and verify the resolved state afterward. Uncertain,
actionable or local-only fixes stay open. Explicit read-only, analysis-only and
dry-run requests prohibit writes. Human-authored threads, declined findings and
all feedback comment writes retain preview approval requirements. See the
[feedback protocol](../ai/plugins/coding/skills/resolve-review-feedback/references/github.md).

Sprite generation carries the approved provider, batch, cost, and call limits;
an available native image tool does not require an OpenCode plugin. Requested
processing can use existing tools or a scoped local helper, subject to runtime
rules. Plan-only requests generate nothing and change no files. PRD replacement
similarly reuses exact-path preservation/replacement authority while still
verifying an identical archive before replacing the active file.

`tests/approval_guidance_test.py` checks these instruction contracts. The scenarios
in `tests/fixtures/approval_scope_evals.json` include positive and negative scope
boundaries and are authored specifications, not completed live-agent evaluations.

## Recovery and advance authorization

An explicit bounded advance grant satisfies the personal policy's confirmatory
rules for the named actions, targets and limits. Planning records the actual grant
and groups remaining approvals with concrete artifacts. This covers, when approved,
pinned dependencies, named configuration edits, disposable test migrations, worktree
roots and archival/removal paths. Absolute restrictions and runtime prompts still
apply. Exact future-artifact acceptance requires its actual artifact or an approved
scope/method resolution. Draft an authorized proposal before asking to approve it.

Requirements surface consequential choices such as retention, replay after expiry
and duplicate external effects early. Planning identifies the actual runner and
qualification evidence for unusual checks such as native pointer control, Japanese
IME input and exact 4K verification. Required environment preparation is separately
authorized and completed before readiness. Full-goal readiness remains mandatory.

Executors investigate failed checks and make scoped repairs while plausible paths
and budgets remain. A run may gracefully interrupt its own disposable local test
or build subprocess after a recorded timeout or confirmed hang only after verifying
identity, start time, ownership and isolation. Shared services, containers and
pre-existing processes require confirmation. Preserve failure evidence and check
for uncertain side effects before retrying.

Record grants separately from demonstrated capabilities and actual denials in the
existing checkpoint, including host, identity, operation and validity. Reuse valid
observations and continue safely isolated eligible work. A preferred review model's
capacity failure before a demonstrably unstarted invocation permits an available
allowed fallback. Existing or uncertain sessions must be reconciled first. Required
independent review, pins and consumed budgets still govern.

Candidate identity/status/diff reads and checksums are inspection transcript evidence,
not standalone verification records. Acceptance checks retain supplied/executed
provenance. For a mechanical reporting defect, the same reviewer may issue one
reporting-only correction per attempt with zero tool calls or new evidence and
unchanged substantive verdict/findings. Preserve both reports. Explicit blocked
verdicts, drift, missing checks and actual unauthorized execution remain blockers.
This correction does not consume or renew a substantive review pass.

The regression scenarios in `tests/fixtures/approval_scope_evals.json` and
`tests/fixtures/implementation_planning_evals.json` include the observed interruption
patterns and negative boundaries. Static checks protect instruction contracts;
these authored cases do not establish live-agent compliance. Activation requires
separately authorized installation/refresh and fresh-session discovery checks.

## Plans and ownership

prepare-implementation and OpenCode /plan-work default to PLAN.md in both
harnesses. Honor an explicit format without inventing a runner. Preserve existing
plans, acceptance criteria, dependencies and delivery evidence. For team execution,
the main session owns dispatch, integration, Git, task markers and the journal.
Workers receive isolated roots, exact branches/bases and owned paths. Use the
[team contract](../ai/plugins/coding/skills/run-agent-team/SKILL.md) for capability,
capacity, ownership and delivery gates. Model preferences do not create capabilities.

## Unattended execution readiness

write-requirements defines observable outcomes with automation-compatible
acceptance. Its PRD templates do not introduce manual QA, human confirmation of
test results or routine deployment checks. Explicit human requirements remain
visible conflicts for upfront scope/method resolution. Requirements drafting
does not run checks or require future tests to exist; planning owns concrete
commands, fixtures, dependency order and readiness evidence.

prepare-implementation plans autonomous PRD implementation. The default endpoint
is implemented requirements, automated verification, independent review of the
integrated change and scoped local delivery. Verification gates must be agent-executable and
noninteractive, with a command/tool procedure, inputs, expected result and owner.
Do not add manual QA, human confirmation of test results, stakeholder sign-off,
or routine deployment verification. Deployment verification is included only
when explicitly requested and automatable within authorized scope.

Tests or automation may be authored as implementation work when their execution
path is feasible; their absence alone is not a human prerequisite. Equivalent
automated checks for behavioral acceptance need no extra approval. Explicit
requirements for human acceptance or other non-automatable operations must be
resolved before launch, without silently dropping the source requirement. They
remain planning conflicts, not manual stories or final completion checkboxes.
Optional human follow-up stays outside the goal and cannot block completion.

prepare-implementation audits human approval gates and manual prerequisites from
preparation through the requested delivery and closeout endpoint. The plan records
each applicable gate's instruction source, affected action, target/effect, authority,
resolution and evidence. Readiness is `ready` only after all required gates are
resolved and acceptance coverage is complete; otherwise it remains a blocked draft.
See the [planning readiness contract](../ai/plugins/coding/skills/prepare-implementation/references/execution-readiness.md).

Existing explicit grants are reused. Missing approvals are prepared as concrete
bounded proposals and grouped before launch. Manual steps such as login, fixture
preparation need completion evidence, not a promise to do them later. Required
sign-off on a future artifact conflicts with unattended completion and must be
resolved upfront. Planning itself does not install tools, perform setup or execute the plan.
An authorized equivalent automated method or explicit endpoint change can remove
a human dependency; acceptance must not be silently reduced to enable unattended work.

A required approval of a future exact payload cannot be preapproved generically.
Likewise, a mandatory runtime permission prompt remains a blocker even with a
conversational grant. Identify these limitations before launch and resolve the
workflow or endpoint with the user; never disable safeguards to make a plan ready.

develop-code and run-agent-team check readiness before implementation edits or
dispatch. Legacy plans get the same assessment without a new PRD or regeneration.
The final explicit implementation request launches the work; planning approval
alone does not. Changes in scope/environment and unforeseen mandatory gates stop
affected execution. Readiness is a grounded preflight decision, not a guarantee
that no future failure can occur.

Static contracts and authored cases are covered by `tests/planning_readiness_test.py`
and `tests/fixtures/implementation_planning_evals.json`. They do not establish
live-agent compliance or an unattended end-to-end run.

run-agent-team supports unattended execution in the current main session without
a separate runner. Its preflight checks the approved endpoint, verification paths
and required closeout authority. Worker packets carry noninteractive checks,
inputs, expected results, budgets and any prerequisite automation authoring.
Workers and reviewers must not add manual sign-off or release gates. Required
checks still need actual passing evidence; optional human follow-up does not block
delivery. Explicitly scoped automated deployment verification remains possible.
Workflow evaluation/activation exercises are separate from plan delivery.

The executor owns required browser evidence. The generic reviewer may assess
that evidence and execute packet-authorized focused flows in execute mode under
candidate-preservation rules and budgets; inspection-only review never operates
the browser. Adequate evidence does not require ceremonial duplicate checks.

## Generic reviewer with a supplied contract

The canonical role is [reviewer](../ai/codex/agents/reviewer.toml).
Ordinary reviews use [review-code](../ai/plugins/coding/skills/review-code/SKILL.md).
Routine stories receive lightweight staged self-review. Review high-risk stories
independently before their commits release dependencies. Use blast radius,
reversibility, downstream dependencies and verification strength to classify
risk. For an independent staged-story gate, discover
[review-story](../ai/plugins/coding/skills/review-story/SKILL.md) and embed its full
contract in each invocation, together with story/attempt/pass identity, acceptance,
base and staged tree, execution root, verification mode, exact commands/flows,
required checks, private outputs, resource ownership and count/time limits.
No dedicated story-reviewer agent remains.

Review and verification share the generic role. The implementation owner still owns fixes.
Explicit inspection-only requests prohibit execution. Execute mode allows focused
authorized tests/builds/browser checks while forbidding candidate edits, installs,
staging, commits, external posting and delegation. Runtime permissions still apply;
the role inherits them and does not establish an immutable read-only sandbox.

Staged review requires index-equivalent test inputs. A mixed worktree cannot
supply passing evidence for the index. Verify identity and tracked state before
and after checks; drift or unexpected tracked writes invalidates results. Supplied
and independently executed evidence have distinct provenance in the JSON response.
Missing required checks block; optional gaps remain explicit.

## Integrated review and pre-push checks

After integrating the stories, run one independent review on the complete
comparison before final local delivery. The same gate applies before publishing
through manage-changes. Reuse a passing result only when its candidate tree,
comparison base and review scope still match. Reviewers inspect the integrated
diff and supplied verification evidence. The delivery owner coordinates fixes
and reruns affected checks. [Integrated review contract](../ai/plugins/coding/skills/review-code/references/integrated-delivery.md)

Before pushing, including when everything is already committed, manage-changes
runs the applicable commands documented in the repository's AGENTS.md.
Existing task runner and CI definitions fill in missing details. Required lint,
typecheck, tests and applicable integration or E2E checks must pass against the
candidate. [Pre-push checks](../ai/plugins/coding/skills/manage-changes/references/pre-push.md)

## Pull request review

OpenCode [/review-pr](../ai/opencode/commands/review-pr.md) dispatches one generic
reviewer with the relevant code, testing, security, documentation and UI concerns.
An optional auditor handles a distinct inspection-only control assessment.
The main session owns context, consolidation and any separately authorized
posting; the command retains exact-payload preview and confirmation.
Review methods live in review-code, while run-tests and verify-interface supply
focused verification guidance. Missing capabilities remain explicit gaps.

## Bounded review and resumption

One initial and at most one targeted pass share the actual reviewer session per
story attempt. Initial reading has a 40-call ceiling; targeted reading has two
tool turns and covers prior findings/remediation regressions only. The team
supplies a separate verification budget, normally at most three focused commands,
120 seconds each, three polls per command and 360 seconds total per pass. Use
existing attributed evidence where adequate; do not rerun checks ceremonially.

A final blocked verdict preserves the candidate, pending story, findings,
provenance and consumed passes. Another turn, session, model or elapsed time
does not resolve it. Resume only after recording a verified material change under
the [persistent blocker gate](../ai/plugins/coding/skills/run-agent-team/references/story-execution.md).
Continue another story only if independently eligible and safely isolated.
No restart controller or finite-state-machine service is introduced.

## Plan launch and local commits

An explicit user request to implement an approved plan, including a goal, covers
the initial and subsequent scoped local commits. Record the plan/revision and
scope once and carry the grant through stories and continuation without another
commit prompt. Planning or approving a plan alone does not start execution;
explicit no-commit, source-only or read-only instructions still take precedence.

The initial plan/checkpoint commit may include the approved plan and required
task-owned execution metadata. Inspect and stage exact paths; preserve unrelated
or pre-existing implementation work and establish the clean committed worker
base. It is not evidence of a delivered story. Implementation/integration commits
still require applicable checks, the story's risk-based review and branch/hook
safeguards.

Local closeout commits of authorized artifacts share the launch grant.
Archival/removal, worktree lifecycle, dependencies, pushes, external publication
and installation retain their applicable boundaries. Request only missing scope;
never infer it from the plan's contents. See the complete
[authorization contract](../ai/plugins/coding/skills/run-agent-team/references/story-execution.md#authorization-and-prepared-branch).

## Archival and activation

New enrolled runs use MarkdownPlan. The archive helper still reads existing
CodexGoalMarkdown evidence without rewriting original reviewer provenance.
Historical archives stay intact; the retired JSON runner is no longer supported.
Use [archive-run](../ai/plugins/coding/skills/archive-run/SKILL.md) under actual
preservation/removal/commit authority after writers stop.

Source changes do not activate installed role/skill copies. Coordinated refresh
and installation need their own authorization; restart the harness and verify
unique discovery in a fresh session. Retired installed files require exact-path
inventory and scoped removal, described in [cleanup](remove-old-ai-files.md#retired-runner-and-story-role).
See [verification](story-review-verification.md) for actual checks and limitations.
