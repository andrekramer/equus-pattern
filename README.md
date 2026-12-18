# The Equus Pattern
**Exploring a pattern in agency and learning**

**Sense ($N$) → Lift ($2^N$) → Retain ($2N$) → Squeeze ($N$)**

A narrow encounter can open a large space of possibilities. What should a learner carry forward when it has to act? In this shorthand, $2^N$ evokes the space of possibilities. $2N$ suggests pairs, duals and opposites, potentially including competing values. Their literal dimensions depend on the task and the representation.

## The universal explorer (WIP)

A nod means “come in” and a wink means “wait”. In [**Four beats and two turns**](four-beats.md), the partner gives those cues a bar early. The listener puts each gesture into two rotating pairs of numbers. Halfway through the bar, a nod and a wink leave the same average state. Two beats later they produce opposite replies.

The Lean proofs check [the reply and its memory cost](lean/Equus/FourBeats.lean) and [why exact play forces the two turns](lean/Equus/TurnIdentification.lean). Reading [one evolving state in two ways](four-beats.md#one-evolving-state-one-choice) also gives a [sharp complementarity bound](lean/Equus/Complementarity.lean). The R-rule factor is the largest possible shift of the second reading away from half when the first is fixed.

### What can a population learn from playing the duet?

1. [**When to come in.**](four-beats/README.md) Starting with random turns, two-rotor teams learned when to enter from payoff alone in 62 of 64 runs. The median turns were 45.01° and 134.98°.
2. [**How to recover when the order changes.**](four-beats/switch.md) The partner switched from 1 2 3 4 to 3 4 1 2 and back without warning. Four-rotor teams adapted. Search momentum made little difference to early recovery. Keeping six past winners helped when the original order returned.
3. [**Which losing teams to keep.**](four-beats/retention.md) We removed the separate archive. Inertial variation, selection and retention (VSR) learned rules for letting teams sit out and bringing them back. After one batch in the restored order, 353 of 384 populations chose an inactive team to lead. **In 207 cases that team had never led before.**

Each team sitting out took a place that could have gone to a new variation. The population recovered a familiar order faster, but learned a new one more slowly. These retention experiments used just two orders.

**When the payoff falls, how can the listener tell whether it has been here before?**

### Which question is worth asking?

In [a duet with no tune supplied](four-beats/reciprocal.md), Alice and Bob each learn to predict the other. In 508 of 512 runs they could predict every reply as the duet continued. Only 95 pairs could do so from all 16 possible starting positions. **How much can we disagree about a duet we play perfectly together?**

Alice can try a different note and listen for Bob’s answer. Both players learned [when to experiment](four-beats/explore.md), especially when [a missing note could cost them later](four-beats/curiosity.md). [Disagreement within a player’s own population](four-beats/disagreement.md) helped identify where its leading prediction might be wrong.

In [What will an answer be worth?](four-beats/answer-value.md) each listener replayed the duet with one answer hidden. How many more mistakes did it make on the same recorded performance? When we directed the players to ask the question they expected to help most, hiding the answer cost them an average of 1.12 correct predictions, against 0.85 for a random alternative. With fresh training and test duets the figures were 1.23 and 0.96.

**Could curiosity emerge from the consequences of asking?** The listeners learned a little about which answers they would use. When rewarded only for correct predictions, they showed no reliable advantage from learning to favour those answers. Always asking the highest ranked question slightly reduced accuracy over the whole duet.

[Inertial Idealism](four-beats.md#inertial-idealism) offers a possible interpretation. [A question for 2027](four-beats.md#which-agreements-survive-learning) brings the duet back to AI safety. If two learners agree on every beat today, what happens when we give them both the same unexpected note and one chance to learn?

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
