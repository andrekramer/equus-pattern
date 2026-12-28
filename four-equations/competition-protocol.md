# Three responses, two places · protocol

The [two-hand experiment](roles.md) gave two hands two jobs. Keep the two possible actions and add a situation in which the best response is to give each action an even chance. Fix these comparisons before running the calculation. No parameters are fitted.

## What the learner sees

* **B, E, R** stand for blue, even and red. The optimal probability of a red action is 0.01, 0.50 or 0.99 respectively. Score each decision with the [same excess cost](escape-protocol.md) $D_{\rm KL}(k\Vert q)$ in nats. Only the scorer sees the optimum and the block boundaries.
* **Three cues.** At each tick a sensor independently names the regime with probability 0.90 and gives each other cue with probability 0.05. Even is a positive reading in its own right. Also run the two-hand test at accuracies 0.75 and 0.95, splitting errors equally.
* **Two cues.** First use the previous sensor, correct 90% of the time in blue and red, with a fair coin in even. Then use the main three-cue sensor but replace every E reading by an independent fair colour. This second control discards information from exactly the same channel. It gives 92.5% correct colours at the extremes.

## What changes on a tick

Use the [same nine angles and two trials](roles-protocol.md). All hands start at even odds. The first active slot is uniform. There is no assigned slot, motion bias or reset.

1. Before mutation, compare the hands by distance of their red probability from the cue's point, 0, 1/2 or 1. The closest hand wins. Keep the incumbent on ties, otherwise prefer a tied pending challenger, otherwise break ties uniformly. A switch requires the same challenger to win twice in succession. An incumbent win or a switch clears the pending vote.
2. Give both trials to the selected hand. Each proposes a fair one-step move, clipped to the grid. Accept only a strict improvement on this cue. Leave all idle hands alone. Use the resulting active probability for this decision. With only colour cues and two hands this recovers the old rule.
3. Compare two hands with three under the main three-cue sensor. The third adds a stored angle and enlarges the selector. It also starts at even odds, so check separately what happens when blue and red come first. Keep the cue and proposal budgets fixed.

## Which response goes?

Run all six orders of B, E and R, each block lasting 12 ticks. A stored response counts if its angle is at most one grid step from the relevant pole or midpoint. With indices 0 through 8 this gives red 0–1, even 3–5 and blue 7–8. The boundaries 2 and 6 count for none. This deliberately stricter test replaces the old colour majority. Report costs independently of these bands.

At tick 24 measure coverage of both regimes seen so far. Among **only those histories** measure which responses are present at tick 36. Distinguish the old pair alone, first and third alone, second and third alone, all three, and fewer than two. This measures endpoint coverage, allowing loss and repair. Count responses anywhere in memory, regardless of slot. Also run BRR with two hands and the main sensor to measure loss over the same time without a new job. Compare it with BRE.

## Can the learner use what remains?

From each full state at tick 36 fork three independent 12-tick futures, one per regime. Carry the selector across the fork. Average over all training histories, including those that failed at tick 24. Weight regimes and the six distinct training orders equally. Exclude BRR from these averages.

* **Frozen.** Block learning and let the selector continue. Report the chance the active response is in band on the last tick, and the expected cost over all 12 ticks. Compare with an oracle that immediately uses the cheapest stored hand for the true regime. Enumerate all fixed grid pairs to find the best such oracle over the three equally likely regimes.
* **Live.** Repeat allowing the usual two trials per tick. Compare the cost and final response with frozen recall, including the cost of relearning.
* **Mean.** On the same frozen two hands let the selector also choose their arithmetic mean in probability space. The mean is computed on demand. It has no votes pending at the fork. This adds a possible output and a larger selector, with no third learned angle. Use the same noisy cues and voting rule. Score the distribution used for the draw, without first committing to one constituent.
* For each mode also multiply the three final success probabilities **within each starting state** before averaging. This tests whether the same memory can serve three futures. Two frozen single-hand outputs cannot pass all three disjoint bands.

Propagate probability mass over all initial choices, readings, ties and moves. Check normalisation, enumeration of short histories, reflection, slot symmetry, agreement with the previous binary rule and the cost lower bounds.
