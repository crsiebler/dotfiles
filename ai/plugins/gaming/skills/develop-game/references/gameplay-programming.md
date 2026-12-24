# Gameplay programming

For a rule change, trace one input through validation, simulation, presentation
and persistence. Identify the authoritative owner of cost, state and randomness.
Check one legal case and a meaningful rejection or interruption. Use a focused
regression for a reproducible defect. Keep a preview reversible and commit once.

- **Input and camera.** Check press, hold, release, focus loss and cancellation
  where relevant. Test entering and leaving constrained views near obstacles.
  Keep rendered aim, targeting and hit resolution consistent.
- **Simulation.** Follow timing through pause, animation skip and variable frame
  rates. Keep gameplay independent of presentation timing where the design
  demands it. Compare equivalent seeds and commands for deterministic systems.
- **Continuity.** Use disposable copies for save or migration work. Exercise
  historical state, a damaged input, interruption and recovery. Check that
  restored rewards, inventory and actor identity match the intended state.

Consult matching language, web or application standards for specific questions.
Retain security, compatibility and data integrity checks across all modes.
Route independent engineering assessments to `review-code` within their scope.
