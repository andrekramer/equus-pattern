# What evidence should turn the hand?

Suppose a sensor flashes just as often for red as for blue. If I thought red was 80% likely before the flash, I should still think so afterwards. Where should the R-rule put its target? **At my current angle.** A target of 50% would pull my forecast away from 80% even though I learnt nothing.

Write the turn as $\theta'=\theta+\eta\sqrt{p(1-p)}\,u$. In the original rule $u=\sin(a-\theta)$. For positive likelihoods $L_R$ and $L_B$, let $\ell=\log(L_R/L_B)$. When $\eta$ is the fraction of evidence applied, the unique fixed signal that gives a Bayesian update to first order at an interior prior is

$$
\boxed{u=-\tfrac12\ell.}
$$

A positive log likelihood ratio favours red. The minus sign appears because red has probability $p=\cos^2\theta$, which increases when the hand turns towards zero.

## What geometry gives us

Use the [original rule](../lean/Equus/GeometricAllowance.lean) with no softening and $0<\theta<\pi/2$. Write $g(p)=\sqrt{p(1-p)}$. The forecast changes at $dp/d\theta=-2g(p)$. The Fisher information is the expected square of the derivative of the log probability.

$$
I(\theta)=p(\partial_\theta\log p)^2+(1-p)(\partial_\theta\log(1-p))^2
=\frac{(dp/d\theta)^2}{p(1-p)}=4.
$$

So $ds^2=4\,d\theta^2$ and $|dp/ds|=g(p)$. The original gain is the speed of the forecast per unit of Fisher–Rao length. **Using that speed to damp the turn is an extra choice.**

For a fixed target $a\in[0,\pi/2]$, the squared Hellinger distance is half the squared distance between the two square-root probability vectors. It is $H^2=1-\cos(\theta-a)$. In one coordinate the natural gradient divides the ordinary derivative by $I(\theta)$. Hence

$$
-\nabla_F H^2=\tfrac14\sin(a-\theta),\qquad
\theta'=\theta+4\eta g(p)(-\nabla_F H^2).
$$

This is an exact identity for the existing angle update. It tells us what objective a turn towards a fixed target follows. We still need to decide how to encode fresh evidence.

## Matching one small update

Hold the prior and the observation fixed. Use $t$ both as the step size $\eta$ and as the fraction of the log likelihood ratio applied. The forecasts are

$$
B(t)=\frac{p e^{t\ell}}{p e^{t\ell}+1-p},\qquad
R(t)=\cos^2(\theta+t\,g(p)u).
$$

At $t=0$ both equal $p$. At $t=1$, $B(1)$ is the ordinary Bayesian posterior. Differentiating at zero gives

$$
B'(0)=p(1-p)\ell,\qquad R'(0)=-2p(1-p)u.
$$

One factor of $g(p)$ comes from turning the hand and the other from reading it. Since $p(1-p)>0$, **$R(t)-B(t)=o(t)$ if and only if $u=-\ell/2$.** The error divided by the step size tends to zero. This statement uses the same scale for both steps.

There is a second way to see the direction. Weight the two log likelihoods by the current probabilities, $M(\theta)=p\log L_R+(1-p)\log L_B$. Then $\nabla_F M=-g(p)\ell/2$. A natural-gradient ascent step on $M$ gives exactly the angle step with this signed signal.

## Can the original target supply it?

As the target angle $a$ runs from $0$ to $\pi/2$, the signal $\sin(a-\theta)$ increases strictly from $-\sin\theta$ to $\cos\theta$. This gives an exact condition for a first-quadrant target to exist and a formula for the unique target when it does.

$$
\boxed{-2\sqrt p\leq \ell\leq 2\sqrt{1-p}},
\qquad a=\theta+\arcsin(-\ell/2).
$$

The target depends on the **prior as well as the likelihoods**. Allowing any real angle relaxes the bound to $|\ell|\leq 2$. Supplying $-\ell/2$ directly in place of the sine works locally for every finite $\ell$ and changes the original rule. For a large turn the updated angle can leave the quadrant.

## The urn after a flash

In the [urn example](README.md#why-the-path-matters), $p=0.8$, $L_R=0.2$ and $L_B=0.8$. The first-quadrant range is approximately $[-1.789,0.894]$. A flash four times as likely for blue gives $\ell=-\log 4$ and fits the range. The matching target is about $70.445^\circ$. Reversing the likelihoods gives $+\log 4$, outside the range.

| Fraction of evidence $t$ | Bayes | R-rule with the matching target |
|---:|---:|---:|
| 0 | 0.800000 | 0.800000 |
| 0.01 | 0.797773 | 0.797777 |
| 0.1 | 0.776895 | 0.777370 |
| 1 | 0.500000 | 0.544433 |

The table uses the unrounded target. The [earlier test](feasibility-review.md#does-the-rotor-approximate-bayes) aimed at the normalised likelihood itself. These calculations show what changes when we match the initial slope. A full turn can still miss the posterior. The proof assumes an interior prior, and the [unsoftened hand freezes at certainty](../lean/Equus/GeometricAllowance.lean).

**How much does splitting the turn help?** Keep the total evidence fixed. For $n$ turns, take $\eta=1/n$ each time and recompute $g(p)$ and $a=\theta+\arcsin(-\ell/2)$ from the current hand before each turn. Each turn uses the same $\ell$ because the factor $1/n$ already scales the evidence.

| Turns | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Final red probability | 0.544433 | 0.521320 | 0.513854 | 0.510233 | 0.508104 |

Five equal turns are the first to get within one percentage point of the posterior in this example. Every target stays in the first quadrant. This is a numerical check for one prior and one flash. A general error bound for repeated turns remains open here.

## Check the proofs

* [RRuleGeometry.lean](../lean/Equus/RRuleGeometry.lean) derives the Fisher information, the gain and the Hellinger step directly from the project's forecast and update.
* [BayesianEvidence.lean](../lean/Equus/BayesianEvidence.lean) proves the two first-order equivalences, the natural gradient for the observation, both range bounds and the unique first-quadrant target. The two tables illustrate the formulas numerically.

After [setup](../lean/README.md#check-the-general-memory-theorem), run these commands from the repository root.

~~~sh
cd lean
lake build Equus.RRuleGeometry Equus.BayesianEvidence
~~~
