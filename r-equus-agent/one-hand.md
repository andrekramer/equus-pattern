# When should a hand reopen?

**A gate can get the hand back on the right side sooner. Whether it also saves anything depends on what we charge for mistakes.** Start at 99% red and show the learner a blue cue. At the same risk of a false alarm, the three-cue gate recovers in 2.75 decisions on average. The fastest combination of flat rules takes 2.97. Yet the cheapest combination spends 11.30 nats during a lasting change, against the gate’s 12.77.

## One surprise, two futures

In the [two-state task](../four-equations/escape.md), the best probability of choosing red is 0.99. Suddenly the sensor says blue. It could be wrong. Or the best red probability could have fallen to 0.01. The sensor is right nine times in ten. The learner sees only its readings.

Give both copies of the learner the same first blue. In one, red continues. In the other, blue lasts. Include all 2,048 possible continuations of length 11, weighted separately in each world. These are expectations over the full test, up to rounding.

**Action** turns a single hand by the [R-rule](../four-equations/README.md#the-geometry-of-the-r-rule). **Norm** protects a hand at least 95% sure of either colour. Three consecutive objections reopen it at half. Action then takes one turn on the third cue. A supporting cue clears any pending objection.

| What follows the first blue? | Tick 1 | Tick 2 | Tick 3 | Tick 4 | Tick 5 |
|---|---:|---:|---:|---:|---:|
| Only red | 99% | 99% | 99% | 99% | 99% |
| Only blue | 99% | 99% | 17.52% | 7.26% | 4.06% |

These are the probabilities of choosing **red**. From exact certainty the first two entries become 100%. On the third blue the two starting hands become identical. Without reopening, the [zero gain at certainty](../lean/Equus/GeometricAllowance.lean) defeats any number of contrary cues.

## What counts as recovering?

A false alarm means favouring blue even once while red continues. A sustained recovery begins with the first decision of a final uninterrupted blue majority lasting at least three ticks. Count decisions before that run, charging 12 if it never happens. The three-cue gate first favours blue after 2.60 decisions on average. Allowing for relapses takes this to **2.75**. It recovers by this test in **98.92%** of switches.

Every decision also costs $D_{\rm KL}(k\Vert q)$ nats above the optimum, with the chosen probability $k$ first. Sum all 12 decisions. The gate can spend heavily before moving at all. Two decisions at 99% red against 1% red already cost **9.01 nats**.

We compared 501 flat rules per starting hand. Each uses one fixed update without a gate. The choices include slower turns, three softened gains, running averages and holding still. To match an alarm rate between settings, assign each learner one of two rules by lottery before the run. Choose the best mixture separately for each column of interest. No learner tries both.

| Start | Same false-alarm risk | Steady cost | Sustained wait | Switch cost |
|---:|---|---:|---:|---:|
| 99% | Three-cue gate | 0.119 | **2.75** | 12.77 |
| | Fastest flat mixture | 0.377 | 2.97 | 12.24 |
| | Cheapest flat mixture on a switch | 0.548 | 3.51 | **11.30** |
| 100% | Three-cue gate | 0.238 | **2.75** | 13.04 |
| | Fastest flat mixture | 0.498 | 3.38 | 13.35 |
| | Cheapest flat mixture on a switch | 0.553 | 3.66 | **12.19** |

Every row has a **1.714%** chance of a false alarm given blue first. Reverse the question. To match the gate’s 2.75 decisions of wait, the flat rules need at least **5.13%** alarms from 99% red and **6.78%** from certainty.

![Across five matched alarm rates the gate recovers sooner. Only the two-cue gate also pays less during the switch.](one-hand.svg)

Two blue cues buy both gains from 99% red, at the price of **17.22%** alarms. Requiring four cuts alarms to **0.163%** and raises switch cost to **19.41** nats. Without conditioning on a first blue, the three-cue gate raises **0.908%** alarms and takes 2.86 decisions to recover, against 2.96 for the fastest matched flat mixture from 99%.

### What if steady mistakes are expensive?

An alarm treats 99% and 51% red alike. Both favour red. Moving from one to the other can still be costly while red is right. This suggested a second comparison **after seeing the results**.

Give the flat rules the gate’s steady **cost** allowance of 0.119 nats from 99% red. Their shortest wait is now **5.66** decisions and their lowest switch cost **22.08** nats. The gate beats both. From certainty the corresponding flat figures are 3.84 decisions and 15.62 nats. A gate that protects a good answer has a particular advantage when every small departure matters.

## What did the gate contribute?

Keep the three-cue test and start at 99% red. Change what happens on confirmation or when the hand settles.

| Rule | Alarm | Steady cost | Sustained wait | Switch cost |
|---|---:|---:|---:|---:|
| Original hand, no gate | 0.758% | 0.266 | 3.83 | 13.06 |
| Release from the old position | 0.000093% | 0.003 | 9.04 | 34.83 |
| Reopen at half | 1.714% | 0.119 | 2.75 | 12.77 |
| Also write settled colours back as certainty | 1.714% | 0.237 | 2.75 | 12.92 |
| Flip directly to the complementary probability | 1.714% | 0.262 | 2.66 | 11.80 |
| Bayesian reference with the model supplied | 1.233% | 0.237 | 2.82 | 8.92 |

Releasing the old hand on the third blue leaves it at 96.09% red. Protection immediately returns. Even with uninterrupted blue it takes until tick eight to favour blue. From certainty it stays stuck. Reopening lets even a committed hand recover.

**Some of the work is in the counter.** A simple flip with the same counter recovers slightly sooner and more cheaply, though it costs more on steady red. It knows the two solutions are complements. The Bayesian reference knows the sensor, both optima and prior odds of 1 to 99 for a lasting switch. If the posterior probability of the blue regime is $b$, the action has red log odds $(1-2b)\log 99$. This is the posterior mean of the two target log odds, which minimises expected control KL. The [protocol](one-hand-protocol.md) details these extra assumptions.

The gate uses one angle and a signed count. From 99% red it makes **0.0173 unnecessary resets** per steady run after the surprise, with 11.91 holds. On a switch it averages 1.002 resets and 8.51 holds. A separate charge of 0.01 nat per hold or release brings the two bills to **0.238** and **12.87** nats. That price is illustrative. No cost feedback reaches Norm.

## Can Norm leave a good half alone?

Now start at half. In one world half is exactly right and each colour is equally likely. In the other, blue is right and the sensor is 90% reliable. Let the first cue vary normally. The same gate protects half until either colour repeats enough times.

| Evidence required | Kept half throughout fair runs | Cost on fair runs | Sustained wait for blue |
|---|---:|---:|---:|
| Let half turn immediately | 0% | 3.960 | 0.41 |
| Three alike | 11.38% | 1.958 | 2.86 |
| Four alike | 45.26% | 0.933 | 4.35 |
| Five alike | 72.75% | 0.386 | 5.89 |
| Six alike | 87.55% | 0.150 | 7.40 |

Only **466 of 4,096** fair strings avoid three identical readings in a row. Even a perfectly successful half eventually loses protection with probability one for any fixed run length. Each fresh, disjoint block of $h$ fair readings has chance $2^{1-h}$ of being unanimous.

How little memory does this test require? While the hand stays at half, the three-cue gate must distinguish five histories. It may have no cue yet, one red, two reds, one blue or two blues pending. Any two of these can be told apart by continuing the longer run, or either run on a tie, just far enough to release it. So an exact deterministic implementation with no external clock needs **three bits** beyond the stationary hand. The largest gate tested needs four.

That tells us the memory needed to detect a run. We still supplied the rule for interpreting it. A fresh half and a successful half start in exactly the same state here. **What feedback would let Norm learn when a streak actually threatens the goal?**

## Reproduce

From the repository root with Python 3.9 or later, run

~~~sh
python3 -B -m unittest discover -s r-equus-agent
python3 -B r-equus-agent/one_hand.py | diff - r-equus-agent/one-hand.csv
python3 -B r-equus-agent/match_one_hand.py | diff - r-equus-agent/one-hand-matches.csv
python3 -B r-equus-agent/plot_one_hand.py | diff - r-equus-agent/one-hand.svg
python3 -B r-equus-agent/one_hand.py --start 1 --trace BBBRRR
~~~

The [calculation](one_hand.py) groups histories by first cue and total blue count. In the [scores](one-hand.csv), use `first=B` for the shared surprise and `first=any` for ordinary histories. `soft001`, `soft01` and `soft1` use gain offsets 0.001, 0.01 and 0.1. The suffix is the learning rate for flat rules or the run length for a gate. An update counts even if the gain vanishes. Releases include resets. The half probe includes three example rates per family.

The [matching program](match_one_hand.py) gives the [settings and lottery weights](one-hand-matches.csv). Draw rule B with probability `weight_b`. Rows with `budget=steady_cost` are the extra comparison. The [chart](plot_one_hand.py) uses only the primary alarm matches. The [tests](test_one_hand.py) check the previous scores, replay short histories independently and check the supporting lines of the matched comparisons.

[Back to R-Equus](README.md)
