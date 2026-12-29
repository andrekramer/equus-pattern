# What should a learner leave alone?

*An assessment of the [Four Equations](README.md) work in [Equus](../README.md)*

A sensor watches the second of two draws from an urn. It flashes. Should we change the odds on the first draw?

No. We put the first ball back, and the sensor never saw it. Yet we can change the first draw, get the final answer exactly right and pass any test that looks only at the last ball.

That small mistake gave us a way to test a much larger idea. We set out to ask what propagation, free energy, inference and control have in common. **We ended up with a way to charge a learner for unnecessary changes, decision by decision.** In one small experiment, protecting an idle response cost an extra 0.285 nats while conditions favoured red. It saved 14.282 nats when blue returned.

## The price of getting there

The urn is 80% red. The sensor flashes with probability 20% for a red second ball and 80% for a blue one. Red and blue each contribute $0.16$ to the probability of seeing a flash. Given the flash, the second ball is equally likely to be either colour.

Suppose we want to generate fresh pairs consistent with the flash. We can choose the odds on each draw and pay for changing them. We charge for changing the odds using relative entropy, also called KL divergence. We also charge the negative log likelihood of the flash given the last ball. Natural logarithms give us a unit called a nat.

| Red on the first draw | Red on the second draw | Cost above the optimum |
| ---: | ---: | ---: |
| 80% | 50% | 0 |
| 50% | 50% | $\log(5/4) \approx 0.2231$ nats |

[Lean checks the exact penalty](two-draw-urn.md). The entire penalty comes from the first draw.

### What survives for a longer walk?

The [finite-horizon proof](finite-horizon.md) covers any number of steps, including zero. Start from a known state. The passive walk follows a fixed matrix of strictly positive transition probabilities on a finite set of states. Each endpoint has a real cost $C$. The controller may choose any transition probabilities at each time and state, including zero. At each step it pays the KL divergence of its chosen probabilities from the passive ones.

Under those assumptions, four calculations give the same value.

| Calculation | How we get the value |
| --- | --- |
| Propagation | Multiply the endpoint weights $e^{-C}$ backwards through the transition matrix, then take the negative log at the start. |
| Free energy | Average the same weights over passive paths and take the negative log. |
| Variational inference | Minimise expected terminal cost plus KL from the passive path law over all path distributions. |
| Optimal control | Minimise expected terminal and transition costs using only the current state and the time remaining. |

Both minima are attained. For a positive likelihood $L$ and $C=-\log L$, the unique optimal distribution over whole paths is the Bayesian posterior. A controller that knows the model can generate it one move at a time. It can leave the earlier path behind. Learning the model from experience is a separate task.

For Equus, the most useful part is the [excess-cost identity](../lean/Equus/FourEquations.lean). Write $K$ for the candidate policy, $Q^K$ for the distribution of paths it generates, and stars for the optimum.

$$
J(K)-F(x)
=D_{\rm KL}(Q^K\Vert Q^\star)
=\sum_{t=0}^{N-1}\mathbb E_{Q^K}
\left[D_{\rm KL}\!\left(K_t(\cdot\mid X_t)\Vert K_t^\star(\cdot\mid X_t)\right)\right].
$$

Here $J(K)$ is the expected total cost and $F(x)$ is the best achievable cost from the starting state $x$. The learner's own visits determine how much each mistake counts. We can ask *where* it paid too much, even if it ended up in the right place.

This settles the finite question in our [project note](project-note.md). The continuous heat equation, physical work in joules and agents with a restricted menu of actions all require further assumptions.

## Why 0.2231 keeps coming back

Imagine a fair cue that tells a controller whether to favour red 80–20 or blue 80–20. Erase the cue before it acts. Its best shared choice is even odds. [Forgetting the cue](forgetting-one-bit.md) costs at least $\log(5/4)$ extra nats.

Now imagine predicting genuinely fair draws with an 80–20 forecast. The [extra log loss](shared-bit.md#what-does-the-tangent-gap-measure) is the same. In the urn, the forgetting problem and this prediction problem, we have put the **same two distributions in the same order** into KL. Reverse the order and the loss is about 0.1927 nats. The three appearances of 0.2231 have one mathematical explanation.

There is a useful generalisation. If the cue swaps probabilities $p$ and $1-p$, with $0<p<1$, the least cost of forgetting it is $-\log(2g(p))$, where $g(p)=\sqrt{p(1-p)}$ is our R-rule gain. In the [shared-bit price model](shared-bit.md#starting-at-even-odds), $p_h=e^{2h}/(1+e^{2h})$ and the price curvature is $U''(h)=12g(p_h)^2$. Starting at even odds gives

$$
-\log(2g(p_h))=\tfrac12\log\frac{U''(0)}{U''(h)}.
$$

Forgetting a cue that barely changes the action is cheap. Forgetting a cue that calls for opposite near-certainties can be very expensive. The cue occupies one bit in either case.

## Can the hand actually learn?

The R-rule represents a probability by the angle of a hand, $p=\cos^2\theta$. [Lean verifies](../lean/Equus/RRuleGeometry.lean) that $g(p)$ measures how fast the forecast changes per unit of Fisher–Rao distance. Using that gain to damp the turn is a design decision. At certainty the original hand cannot move.

The [Bayesian check](bayesian-evidence.md) exposed another limit. Suppose the prior is 80% red. A flash four times as likely for blue brings the Bayesian answer to 50%. Even with a target chosen to match the initial Bayesian response, one full turn gives about 54.44%. Nine smaller turns guarantee an error below one percentage point in this example.

For an interior prior, let $\ell$ be the log likelihood ratio for red against blue. Matching the first-order response requires a signed signal of $-\ell/2$ when the step size is the fraction of evidence applied. The hand encodes the signal as $\sin(a-\theta)$ for target angle $a$. A first-quadrant target exists exactly when $-2\sqrt p\leq\ell\leq2\sqrt{1-p}$. At the same 80% prior, reverse the evidence to favour red four to one and the required target is already out of reach.

Split one observation equally across $n$ turns. Provided the recomputed target fits at **every** turn, [Lean bounds the final probability error](bayesian-evidence.md#how-fast-do-smaller-turns-approach-bayes) by $|\ell|(e^{|\ell|/2}-1)/(16n)$. That guarantee covers one observation. Its extension to a changing stream of observations remains open.

## What did the learner keep?

A hand stuck at red can still belong to a learner capable of choosing blue. Our [first two-state test](escape.md) supplied a second hand already set to blue and let a selector switch between them. The next question was whether the learner could find that response and keep it through a spell when it was useless.

In the [reserve experiment](discovery-protocol.md), one hand stayed red. A second hand started red and could move on a nine-position grid. The optimal probability of choosing red was 0.99 in red conditions and 0.01 in blue. Only the scorer knew which applied. A sensor named the favoured colour correctly 90% of the time. After two consecutive contrary readings the selector switched hands. When training was allowed, the reserve had two chances per tick to try a neighbouring position and keep it if it gave the current cue a higher probability.

We ran three blocks of 12 ticks each. Blue gave way to red, then blue returned. After the first block we copied the learner. During red, one copy protected the reserve whenever it was idle. The other kept training it. Both copies used identical rules on the return to blue.

| Measure | Protected while idle | Trained even when idle |
| --- | ---: | ---: |
| Chance it favoured blue at the end of red | 87.37% | 1.71% |
| Cost during red | 5.27 | 4.99 |
| Cost when blue returned | 7.38 | 21.67 |
| Return cost if we froze both hands but allowed selection | 11.34 | 51.93 |
| Return cost if we erased the reserve and resumed search | 23.83 | 23.83 |

Costs are expected excess nats over each 12-decision block. These are [probability-weighted calculations](discovery.md#what-survived-the-red-interval) over finite histories. For each decision we charged KL from the chosen distribution to the optimal one. The figures exclude the work of searching. We calculated the differences in the opening paragraph before rounding the table entries. The hands here change by trial and selection. A comparison of the R-rule against the optimal controller over a whole walk remains open.

**Erasing the reserve erased the advantage.** Freezing learning on the return made the advantage larger. Those two replays help separate remembering an answer from being quick to learn it again. We chose when to change the protection rule and guaranteed that blue would return. If blue never returned, the cost of keeping blue might never be recovered.

[Removing the fixed red hand](roles.md) let two initially neutral hands learn opposite preferences. [Adding a third job](competition.md) exposed the limit. Among pairs that had stored blue and red, 93.26% still held both colours after another block of red. Only 0.21% did after a block calling for even odds. Sometimes the useful thing to preserve is the very response that is currently losing.

## What this contributes

The flash gives us reason to revise the odds on the second draw and none to change the first. A run of red cues poses a harder version of that question. It may be time to act on red. Is it also time to overwrite what we learnt about blue?

The Equus proofs and experiments give us two ways to investigate that distinction. The proofs let us trace excess cost to particular decisions, even when the final answer is right. The experiments let us separate recall from relearning. We can freeze the hands to see what the learner can still do with its stored responses, then erase the reserve in a separate run to see how much it would cost to start again.

### How this builds on earlier work

* **Control and inference.** [Todorov](https://proceedings.neurips.cc/paper/2006/hash/d806ca13ca3449af72a1ea5aedbed26a-Abstract.html) gives the linear formulation of KL control. [Kappen, Gómez and Opper](https://arxiv.org/abs/0901.0633) formulate control as inference over trajectories. Our [Lean 4 proofs](../lean/Equus/FourEquations.lean) connect matrix powers to path probabilities, construct an optimal policy and give the excess cost of any competing policy in the finite model. [CSLib Frontier](https://www.cslib.io/cslib-frontier/CslibFrontier/Probability/DonskerVaradhan.html) already documents the Gibbs minimum and exact excess. [Mathlib](https://leanprover-community.github.io/mathlib4_docs/Mathlib/InformationTheory/KullbackLeibler/ChainRule.html) documents a KL chain rule.
* **Forgetting.** Set $\alpha=1/2$ in [van Erven and Harremoës, Theorem 30](https://arxiv.org/pdf/1206.2459#page=17). The minimum average KL from one shared choice to two targets is their [Bhattacharyya distance](https://encyclopediaofmath.org/wiki/Bhattacharyya_distance). For complementary binary targets the Bhattacharyya coefficient is $2\sqrt{p(1-p)}$. Taking its negative log gives our answer.
* **Curvature.** [Feng, Proposition 19.1](https://arxiv.org/pdf/2612.21913#page=127) gives the general variance and prediction-loss formulas, and [the paper uses the same four-to-one example](https://arxiv.org/pdf/2612.21913#page=11). We checked the binary formulas in Lean and connected them to the gain and the forgetting problem. The proof takes the scalar price formula as given.
* **Bayesian updates.** The [square-root geometry of probabilities](https://arxiv.org/pdf/2304.14885#page=14) and the [connection between tempering and Fisher–Rao descent](https://proceedings.mlr.press/v235/chopin24a.html) underlie the comparison with Bayes. With the matching signal our hand takes an Euler step along the exact Bayesian angle trajectory. The $1/n$ bound follows from the usual accumulation of local Euler errors.

## Follow-on questions

When should a learner protect a response? [Anderson and colleagues](https://arxiv.org/abs/1905.08848) studied how to reuse trained predictors when conditions recur. In our experiment we knew that blue would return. We could vary the chance of a return, keep it hidden from the learner and compare a learned rule with two simple alternatives. One always protects the idle hand. The other keeps training it.

What happens when the hand cannot make the required turn? The [range of possible targets](../lean/Equus/BayesianEvidence.lean) limits when the [error bound](../lean/Equus/BayesianConvergence.lean) applies. We could measure how much error remains when the hand uses the nearest angle it can reach. Does taking more, smaller turns still help? An exact binary Bayesian update is cheap enough to serve as a comparison.

The [next agency experiment](../r-equus-agent/README.md) starts with one hand and a gate that can let it learn, hold it still or reset it to even odds. Two copies of the learner receive the same first surprising cue. For one it is a false alarm. For the other it marks a lasting change. Can the gate help the learner recover sooner and pay less overall at the same steady error rate? A fair comparison with a running average and the original and softened R-rules would count the gate’s memory and interventions within the same budget.

The harder test comes when even odds is itself the goal. A hand at 50% could be starting out, stuck or doing its job perfectly. How much history does the learner need to tell those three situations apart?

## Reproducing the assessment

The [reviewed revision](https://github.com/andrekramer/equus-pattern/tree/3a21c2925e2a6fe1b58d08363da94ae16de496a6) completes all 14 items in the [Lean checklist](README.md#what-lean-4-checks). The experimental results are separate Python calculations. After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
python3 -B -m unittest discover -s four-equations
for study in escape discovery roles competition
do
  python3 -B "four-equations/$study.py" | diff - "four-equations/$study.csv"
done
cd lean
lake build Equus
lake env lean CheckGibbs.lean
lake env lean CheckFourEquations.lean
lake env lean CheckPriceCurvature.lean
~~~
