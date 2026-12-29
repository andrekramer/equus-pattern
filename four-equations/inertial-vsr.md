# Can a population change its mind when every hand is stuck?

A proposed extension of the [four equations](README.md#the-four-equations). The finite statements below are proposed Lean targets. Neither has been checked in this project.

## Two kinds of memory

A hand remembers its present angle. A population can remember several ways of responding, including one that has been losing. In [Four Beats](../four-beats/README.md), offspring can also inherit some of the direction in which their parent's parameters were changing. That is the inertia in the search. We can switch it off while keeping variation, selection and retention (VSR) in place.

When the old order of the beats returned, [learned retention and recall](../four-beats/retention.md#how-well-did-the-population-play) scored 93.51% correct after one batch of feedback, compared with 68.12% for ordinary inertial VSR. The [larger test of search momentum](../four-beats/switch.md#did-inertia-help-adaptation) found little evidence that it sped recovery. Those scores measure choices on a particular task. We want a separate test in which we know the optimal controller and can measure the cost of settling too soon.

## What was lost, and what was overlooked?

Fix one time and state in the finite control problem. Let $q$ be the optimal distribution over next states. For this first model, each candidate proposes one definite next state. Write $A$ for the nonempty set of distinct responses still available and $k$ for the probabilities with which the controller uses them. Hold the archive fixed when scoring this decision.

For $q(A)=\sum_{z\in A}q(z)$, the [excess cost](README.md#the-four-equations-for-any-finite-number-of-steps) at this visit can be split into two parts.

$$
D_{\mathrm{KL}}(k\Vert q)
= -\log q(A) + D_{\mathrm{KL}}\bigl(k\Vert q(\cdot\mid A)\bigr).
$$

- **What we kept.** The first term is the least excess cost possible with those responses. Extra copies of the same response add no probability mass to $A$.
- **How we choose.** The second term measures the cost of weighting the surviving responses poorly. Keeping an alternative gives us the option to use it.

This is the finite version of an idea from [truncated variational inference](https://arxiv.org/pdf/1610.03113#page=12). [Drefs, Guiraud and Lücke](https://www.jmlr.org/papers/volume23/20-233/20-233.pdf#page=4) use evolutionary search to find sets of latent states that retain posterior mass. Here the set consists of possible next steps. A population of full controllers needs a separate model. A single controller may already be capable of every step.

## A first Lean target with several trials

Use the [urn after the flash](README.md#why-the-path-matters). Leave the first draw alone. The optimal second draw is fair. Start with one hand frozen at red and room to keep one more.

1. Try $m$ variants before the second draw. Allow each proposal to depend on the whole search history, including inherited motion.
2. While blue is missing, require at least probability $\rho$ of proposing blue on the next trial, conditional on each possible history so far. For example, a fresh fair proposal with probability $0.4$ guarantees $\rho=0.2$.
3. Keep red and the first blue response found. On the second draw, choose uniformly among the distinct retained responses.

Call the resulting policy $K_m$. Score its transition probabilities for each realised archive, then average over searches. The proposed bound is

$$
\mathbb{E}_{\mathrm{search}}\bigl[J(K_m)-F(x)\bigr]
\leq (1-\rho)^m\log 2.
$$

At $\rho=0.2$, five trials would lower the upper bound from $0.6931$ to $0.2271$ nats. The policy randomises **at the draw**. If each search instead picks one permanent winner, each resulting deterministic policy pays $\log 2$ extra on the second draw, even if half the winners are blue. The bound counts control cost. We would report the trials and storage separately.

## What the two-state test found

In the [search experiment](discovery.md#does-the-search-rule-matter), the population starts with two red copies. With two local trials per tick, inheriting the last successful direction raised the probability of finding exact blue within 12 ticks from 69.58% to 92.28%. It also raised the cost of the reversal to red. Here a hand can propose a probability between zero and one. The retained-set formula above applies to definite responses.

## What would count as evidence for inertia?

The bound allows correlated trials. It gives no special credit to momentum. A population that varies only the learning rate of a hand frozen at red has no way to reach blue. To test that idea, give variants an ordered parameter such as an angle. Compare inherited motion with zero inherited motion at the same mutation scale, fresh proposal rate, storage and number of evaluations. Separately switch off protection for the alternative.

Measure time to first discovery, whether the response survives until needed, and excess cost when it is used. Try both a continuing change and a reversal. A direction worth inheriting on the way out could be costly on the way back.
