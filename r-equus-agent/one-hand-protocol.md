# One hand and a gate · protocol

Can a slow review help a single [R-rule hand](../four-equations/README.md#the-geometry-of-the-r-rule) recover sooner at the same false-alarm risk? Fix these comparisons before running the calculation. The rules are hand-written. Only the experimenter compares settings.

## Replay a surprise

Use the [two-state test](../four-equations/escape-protocol.md). Start settled at red probability 0.99 or 1, with no pending objection. Either red continues ($q=0.99$) or blue takes over before tick one ($q=0.01$). The sensor independently reports the favoured colour with probability 0.9. Only the scorer knows $q$. Read one cue, update, issue one red probability $k$ for the decision. No draws, scores, dates or reports of a change reach the learner.

Weight all 4,096 strings of length 12 under each regime. **Primary comparison** — condition both branches on the same first blue. Weight the remaining 11 cues normally. Also report ordinary unconditioned runs, a single blue followed by red, and uninterrupted blue. We have no preferred mixture of the two branches for the main test.

## What Norm can change

Action stores one angle $\theta$, with $p=\cos^2\theta$. A turn adds $\eta\sqrt{p(1-p)}\sin(a-\theta)$, where $a$ is zero on red and $\pi/2$ on blue. Use $\eta=1$ under the gate. Pass on the resulting probability.

* Protect a settled answer ($p\geq0.95$ or $p\leq0.05$) and an exact half. Leave any other hand free to turn on each cue.
* While protected, count consecutive objections. Only the opposite colour objects to a settled colour. Either colour can start a run against half, and changing colour starts the count again at one. Supporting a settled colour clears the count.
* Norm requires **three** like objections for a review. Until then hold the protected hand still. At review reopen at half, clear the count and let Action take one ordinary turn on the triggering cue. Releasing half also uses that one turn. Never replay earlier cues. Protection resumes as soon as the hand qualifies. Repeat with thresholds 2, 4, 5 and 6.
* At three compare letting the hand turn from its old position on review, disabling protection at half, and committing every settled colour to the exact endpoint (including at initialisation). As a separate control give the same counter a shortcut. On confirmation replace a settled $p$ by $1-p$. This uses knowledge of the symmetry of the two jobs. It has no answer to a change away from half.

All policies may carry one scalar and four bits between ticks. The signed count from $-5$ to $5$ fits. The gate tests for protection and updates a counter each tick, with at most one review and one turn. There is no second hand, search, cue buffer or look ahead. Count holds, releases, actual resets, commitments, flips and ordinary updates separately. Report control cost alone, then show the effect of an illustrative 0.01 nat charge per hold, release, commitment or flip. A reset is included in a release. Arithmetic costs can differ.

## How strong are the comparisons?

* Use the original hand and soften just the gain by substituting $(p+\epsilon)/(1+2\epsilon)$ with $\epsilon=0.001,0.01,0.1$. Also use an exponential average moving a fraction $\eta$ towards the red indicator. Try rates 0.01 through 1 in steps of 0.01 for each family and include holding the starting answer. This includes the [previous](../four-equations/escape.md) rates 1 and 0.25. The controls may use the full budget. They need no counter.
* Separately give a Bayesian reference the sensor model, both optima and prior odds of 1 to 99 for a lasting switch before any cues. The regime then stays fixed. Update the odds by 9 for blue and $1/9$ for red, including the first cue. Use posterior mean **log odds of the optimal action** as the log odds of $k$. This minimises conditional expected control KL. Its prior concerns the regime, independently of the learner's starting hand.
* Repeat from half with fair independent colours and $q=1/2$, then from the same half under lasting blue. Use ordinary histories. Compare the chance of keeping half throughout, cost and delay in leaving it when needed. No special cue identifies a successful half. This probes the price of protecting half given that position. It does not supply a way to recognise a successful job with certainty.

## Score the trade

Sum $D_{\rm KL}(k\Vert q)$ in nats over the 12 decisions, with the action first. An alarm is **any** blue majority ($k<1/2$) during steady red. Count the wait before the first blue majority and whether blue wins the last tick. For **sustained recovery** count the decisions before a final uninterrupted blue majority lasting at least three ticks. Charge 12 decisions of wait if the event never occurs. Report the success probability as well. An early crossing followed by a relapse loses credit for that crossing.

For each starting hand and gate threshold compare against the best flat rules at **at most the same alarm probability**, separately for sustained wait and switch cost. Reverse the comparison for minimum alarm probability at most the same sustained wait. Allow an independent lottery over two fixed settings chosen once before a run to interpolate discrete trade-offs. Report the settings and weights. The lotteries describe achievable population averages. Each individual runs one rule. Show infeasible matches explicitly. No tuning on a realised history. Compare the steady cost as well, since identical alarm probabilities can hide very different errors.

Check the sensor weights and short histories independently, reproduce the previous rules at their original rates, check certainty, symmetry, shared prefixes, event counts, the Bayesian action and the matching calculation.
