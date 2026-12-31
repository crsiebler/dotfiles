---
name: develop-game
description: Implement, diagnose, tune or qualify playable games across engines. Use for gameplay systems, difficulty, reward balance, in-game HUDs, camera, rendering, animation integration, visual regressions, game feel and playable vertical slices. Use create-scene for standalone 2D, 2.5D and 3D compositions. Excludes design-only work, scheduling, standalone asset creation and application or tooling changes.
---

# Develop a game

Read [requirements](references/requirements.md). Start from the requested
outcome, existing project rules and current playable build. Respect diagnostic,
read-only and source-only limits. Check any approved plan's readiness and
required reviews. Preserve unrelated work, player data and explicit acceptance.
For an unattended plan with missing prerequisites, identify affected work
and keep any blocked step pending. A direct change needs no new plan.
No skill authorizes installation, spending, delegation, publishing or
destructive operations.

Choose the lightest mode that answers the request. Use production for ordinary
playable features. Use only relevant references and switch modes when the
requested outcome changes.

| Mode | First useful result | Evidence |
| --- | --- | --- |
| Prototype | One controllable choice or interaction | Try it and its alternative. Label stand-ins. |
| Production | A complete playable increment | Exercise real inputs and affected rules. |
| Polish | One visible or audible improvement | Compare matched captures or playback and refine. |
| Qualification | A candidate evaluated against release requirements | Follow [qualification](references/qualification.md). |

## Work from the playable result

1. Identify the scene, starting state, camera and input that expose the
   problem. Reuse a current baseline or capture it if authorized. For a defect
   establish the failing behavior. Pick the smallest consequential change.
2. Implement it in the existing project. See [gameplay](references/gameplay-programming.md)
   for rules and input, [gameplay balancing](references/gameplay-balancing.md)
   for tuning difficulty, decisions or rewards, [visual production](references/visual-production.md)
   for art, motion and presentation, or [optimization](references/optimization.md)
   for measured bottlenecks. Consult only missing specialist guidance by
   advertised name. Keep one implementation workflow.
   For a playable location follow [scene production](references/scene-production.md).
3. [Play and inspect](references/playtesting.md) the changed moment as soon
   as it is reachable. Compare the actual result with the intended experience.
   Fix the largest remaining discrepancy and check again before multiplying
   assets or extending the pattern. If play is unavailable, complete safe
   independent work and state exactly what remains unevaluated.
   For changes across views or time, use [visual regression checks](references/visual-regression.md).
4. Verify affected contracts in proportion to their risk. Keep explicit
   release gates, independent review and repository checks. Schedule broader
   regressions at shared integration boundaries. A material adjustment alone
   does not call for a campaign replay.

Report what the player can do or perceive now. Link the working build or
entry steps and relevant evidence, identify remaining defects and separate
measured outcomes from judgments. Keep long logs out of routine updates.
