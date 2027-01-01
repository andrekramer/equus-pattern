# Markov matrices from learned distinctions

**Can Norm make a new distinction before it knows what the distinction is worth?** In [Monty Hall](../r-equus-agent/monty-hall.md) we supplied four possible comparisons. In the [next experiment](markov-sconstruction.md#how-a-state-could-earn-a-hand) we supply a stream of colours and one way to extend a history. Norm starts with one hand. Can it build the three useful rows of a Markov model?

There is a catch. In the proposed chain, today's colour alone gives a 50% chance of red next. Keeping that apparently useless distinction lets the learner ask how it arrived at blue. The answer changes that chance to 90% or 10%. Compare a rule that demands an immediate gain with one that lets a new question survive one more trial. These are [predictions to test](markov-sconstruction.md#what-would-persuade-us).

## What we learnt from one hand

[When is half the right answer?](../r-equus-agent/assessment.md) asks when Norm should protect a successful forecast or let the hand move again. [What deserves a hand?](what-deserves-a-hand.md) asks when one forecast hides two situations that call for different answers.

## From differences to a space of states

[Building a Markov model from duals](markov-sconstruction.md) connects the [four strokes of the Equus loop](../enriched-four-strokes.md#one-possible-update) with a growing matrix. [Action and Norm](markov-sconstruction.md#one-matrix-at-two-timescales) can work at different speeds on the same rows. A later comparison could test whether inheriting the direction of a successful change helps Norm search.

In the proposed [three-state experiment](markov-sconstruction.md#three-states-two-colours), blue after red and blue after blue look identical. Should the learner give them separate hands? [Change the goal and keep the world the same](markov-sconstruction.md#change-the-goal-and-keep-the-world-the-same) to see whether it acts on that distinction, protects it for later or lets it go.

[What survives a single split or collapse?](markov-sconstruction.md#what-survives-a-single-split-or-collapse) A proposed Lean 4 theorem asks which price to keep when two destinations become one. Adding their weights preserves mass. The [Chevron result](../r-connections/README.md#positive-assent-on-two-slots-is-a-boost-and-a-scale) suggests how to preserve free energy and measure the exact cost of choosing the wrong split.

[Back to the R-Equus agent](../r-equus-agent/README.md)
