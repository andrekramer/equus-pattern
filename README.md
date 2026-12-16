# The Equus Pattern
**Exploring a pattern in agency and learning**

**Sense ($N$) → Lift ($2^N$) → Retain ($2N$) → Squeeze ($N$)**

A narrow encounter can open a large space of possibilities. What should a learner carry forward when it has to act? In this shorthand, $2^N$ evokes the space of possibilities. $2N$ suggests pairs, duals and opposites, potentially including competing values. Their literal dimensions depend on the task and the representation.

## The universal explorer (WIP)

Can a population of transformations learn when to act? In [Four beats and two turns](four-beats.md), a nod and a wink leave the same average state halfway through a bar. Two beats later they produce opposite replies. The [Lean proof](lean/Equus/FourBeats.lean) checks the four-beat reply and its exact memory cost.

In the [first learning experiment](four-beats/README.md), 62 of 64 two-rotor teams learned when to enter from payoff alone. They started with random turns. The [identification proof](lean/Equus/TurnIdentification.lean) explains why exact play forces the two directions but leaves their common retention free.

[What happens when the order changes without warning?](four-beats/switch.md) Four-rotor teams adapted. Search momentum made little difference to early recovery. With six past winners saved, the very first selection on returning to the old order brought back an earlier winner in 187 of 256 runs.

The [two readings of one state](four-beats.md#one-evolving-state-one-choice) give a sharp complementarity bound. The [proof](lean/Equus/Complementarity.lean) shows why the R-rule factor is the largest possible shift of the second reading away from half at a fixed first reading.

## When the question changes

Can a learner change its mind in silence? Can an evaluator reconsider past behaviour under a different standard? [One research round with Advaita Agent](changing-questions/README.md) tests both questions. The [extended memory theorem](lean/README.md#when-the-question-changes) establishes what a fixed linear record preserves and how much extra memory future questions require.

How much of a missing answer did the system once know? [Observation and forgetting](lean/README.md#observation-and-forgetting) separates what the system never observed from what it could have preserved with more memory. In [Advaita’s Reflect study](changing-questions/README.md#3-what-should-a-reviewer-save-before-the-truth-is-known), a reviewer can save the timing of disagreements now and use independent evidence later to check which policy made fewer confident mistakes.

## How will the next label change the learner?

[Same prediction today, different response tomorrow](changing-questions/tomorrow.md) gives two balanced learners the same training opportunity. An update improves one forecast and worsens the other in expectation. Run `python3 changing-questions/tomorrow.py` for the exact example and a two-listener test of what it costs to forget a distinction.

## What's here

* [The essay](equus-pattern-post.txt) explores the four strokes, the workspace and the memory carried between observations.
* [The Architect’s Toolkit](tools.txt) compares mathematical operators for expanding, holding and compressing state.
* [The Python prototype](equus-pattern.py) illustrates the loop using complex phase rotation, QR lifting and boundary projection.
* [Two pitch changes](two-pitch-changes.md) introduces the [Lean proofs of the memory bound](lean/README.md) and a [standalone pitch exercise](lean/FirstSteps.lean).
