# R-Equus agent

**Can a learner discover when to change the way it learns in order to preserve what it is trying to achieve?**

The [starting idea](r-equus-loop-agent.txt) is that intelligence solves problems by other means and agency achieves goals by other means. In the first experiment we'll supply the goal. What the agent can change is how it pursues it.

## Where to pick this up

The [Four Equations assessment](../four-equations/assessment.md) gives us a way to measure the cost of a decision. Start by writing a short protocol for one hand and one gate. Decide what feedback the gate can see, how much history it can keep and when it can intervene.

The [three-response experiment](../four-equations/competition.md) gives us a puzzle. The same red probability $p=1/2$ could mean three things.

* **Fresh.** We've just opened a question and have little evidence.
* **Deadlocked.** We've been trying for some time and still miss the goal.
* **Successful.** The job calls for even odds and we're delivering them.

What is the least history of actions and outcomes that would let us tell these apart?

## What deserves a hand?

There is a fourth possibility. One hand may be averaging over two situations that call for different actions. If we try two choices equally often, one can win a third of the time and the other two thirds while the hand settles at 50%.

In the [proposed Monty Hall experiment](what-deserves-a-hand.md), the learner must point to a door. We give it no button marked *switch*. Does it need to remember [who chose the first door](what-deserves-a-hand.md#whose-choice-was-it), or just which door was chosen?

The hand can also [choose correctly with the wrong odds](what-deserves-a-hand.md#the-right-decision-for-the-wrong-odds). We test three things separately. Did the learner keep a useful distinction? How accurate were its forecasts? How often did it win?

## Plan of attack

1. **Establish the benchmark.** The [finite control proof](../four-equations/finite-horizon.md) gives the optimal cost and measures what a candidate policy pays above it.
2. **Build the smallest Action and Norm loop.** Action (A) updates a binary hand on each cue using the [R-rule gain](../four-equations/bayesian-evidence.md#what-geometry-gives-us) $g(p)=\sqrt{p(1-p)}$. Norm (N) reviews progress less often. It can leave learning alone, protect a response against drift, commit to a settled answer or reopen a question at even odds. Start with explicit rules so we can trace each decision.
3. **Test whether Norm earns its keep.** Compare the gate with a flat R-rule learner, a softened gain and a running average. Give each the same observations and memory allowance. Count the gate's history and charge for its interventions. Once we understand the hand-written rule, try [variation, selection and retention](../four-equations/README.md#can-vsr-select-its-own-rules) to learn when to intervene.
4. **Distribute the decision.** Compare one gate with a few gates that cooperate or compete under the same total budget. Can they reopen just the failing part of a response while preserving what still works?

## First experiment

Reuse the [two-state task](../four-equations/escape.md). Give two copies of a settled learner the same first surprising cue. In one copy the old regime continues. In the other the change lasts. Keep the switch hidden from both learners. Include starts near certainty and at certainty. [Passing on a firm answer and writing it back into the hand](../four-equations/escape.md#what-changed) have different consequences.

Count false alarms and unnecessary resets during steady periods. After a real switch, measure recovery time, whether recovery lasts and cumulative excess cost. **At the same steady error rate, can the gate recover sooner?** Then add the even-odds regime to see whether it leaves a successful $p=1/2$ alone.

## From differences to a space of states

Start with simple R-rule differences and the [one-hand gate](#first-experiment). Then try [Monty Hall](what-deserves-a-hand.md#the-proposed-monty-hall-experiment), where a comparison with the first touch can earn a hand. Only then ask [how a learner could build a Markov model from duals](markov-sconstruction.md).

In the proposed [three-state experiment](markov-sconstruction.md#three-states-two-colours), blue after red and blue after blue look identical. Should the learner give them separate hands? [Change the goal and keep the world the same](markov-sconstruction.md#change-the-goal-and-keep-the-world-the-same) to see whether it acts on that distinction, protects it for later or lets it go.

## When is it worth acting to find out?

Give [Alice the option to nod](../four-beats.md#what-if-alice-can-nod-back). Waiting tells her nothing about Bob's first gesture. A nod reveals it. In the [one-decision problem](../four-equations/forgetting-one-bit.md#back-to-four-beats) with equally likely gestures, [Lean verifies](../lean/Equus/FourBeatsCost.lean) that the missing bit costs $\tfrac12\log 2$ nats.

Now charge Alice for nodding. If the reply arrives before she chooses and the target stays fixed, the break-even price is about **0.347 nats**. Vary the price on either side of that threshold. Can the agent learn when to ask?
