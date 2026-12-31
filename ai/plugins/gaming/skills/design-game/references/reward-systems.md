# Reward systems

Start with the action worth doing and the [motivation](player-psychology.md)
it might support. Trace one instance from the cue and player choice to the
payoff, the opportunity forgone and the next decision. Consider what the
player would practice if they pursued the reward as efficiently as possible.

## Choose the payoff and timescale

| When | Possible reward | Check |
| --- | --- | --- |
| Immediate action | Sensory feedback, a precise hit, evidence of mastery | Does the player know what they did, even with sound off or motion reduced? |
| Encounter | Relief, a rescue acknowledged by a partner, supplies or a choice of tools | Is success useful if the player already has enough supplies? |
| Several encounters | A new capability, route, discovery or way to express a play style | Does it open a different decision in familiar content? |
| Long term | Personal mastery, community recognition or a lasting change to the world | Does it preserve future challenges and respect stopping points? |

Use the timescales that fit. For each consequential reward, specify eligibility,
value, frequency, visibility, whether it stacks, when it becomes safe and what
survives failure, exit and reload. Distinguish information about performance
from resources that change future power.

## Choose a schedule

- **Guaranteed.** Give a reliable result for a valid action. Use this for
  core progress when a long unlucky run would block play.
- **Performance-based or conditional.** Reward precision, variety or an
  optional constraint. Keep ordinary success viable. Show qualifying rules
  before the decision and explain the outcome afterward.
- **Cumulative.** Count eligible contributions toward a visible milestone.
  Define overflow, spending and reset. Avoid taking away earned progress
  when the player takes a break.
- **Variable.** Vary an earned bonus when surprise fits. Make ordinary
  outcomes useful and consider a bound on unlucky streaks. Explain material
  odds, eligibility and guarantees honestly. Avoid paid random rewards,
  misleading reveals and pressure to keep playing.
- **Discovery-based.** Reward curiosity with knowledge, access or a reusable
  ability. Let the player apply the discovery somewhere else.

## Check the economy

Compare gains, costs, time, failure losses and recovery across competing
strategies. Include players with few resources and players near the cap.
Check whether rapid repetition, idle waiting, intentional losses or stacking
bonuses outperforms the activity the game is trying to encourage. Consider
adjusting the eligibility rule before increasing the payout.

For an optional route, compare expected net gain per attempt and per unit
of time including failed attempts. A faster route with a larger prize can
erase the safer choice. Check both learning and practiced play. Some rewards,
such as information or a new route, need a qualitative comparison too.

### Example of a bounded random bonus

Suppose each eligible chest always grants materials. After any rare bonus,
start a fresh count. Each of the first 29 chests has an independent 5% bonus
chance. If all miss, chest 30 grants the bonus once. An early bonus also
resets the count. These are example values, subject to the economy.

With chance `p` and a guarantee on attempt `N`, the expected wait is the
sum of the chances of reaching each attempt,
`1 + (1-p) + ... + (1-p)^(N-1)`. Here it is about 15.71 eligible chests.
The long-run rate is therefore about **6.37 bonuses per 100 chests**.
Budget for the guarantee and check long waits as well as the mean. The
calculation assumes one bonus at most per chest, a constant chance before
the guarantee and a reset after every award. Recompute for changing odds,
multiple pools or different reset rules.

Let players skip the reveal and resume without losing or duplicating an
award. Preserve a meaningful ordinary reward even if the bonus never
matters to a particular build.

In one casual game study, [Phillips et al. (2018)](https://hcirxiv.org/2018.chiplay.42/)
found evidence for benefits of reward variety and differences between
players. Treat variety as an option to test against a simpler design.
