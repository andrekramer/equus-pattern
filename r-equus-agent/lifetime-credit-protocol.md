# Which discount deserves credit? · Protocol

The [lifetime experiment](lifetime.md) charged the chosen cap for all twelve decisions. What can a bill tell us about the choice of cap if all three caps would have done the same thing? Adapt the [Four Beats decision score](../four-beats/decision-credit-protocol.md) to this sequence of decisions.

## What Norm can observe

Freeze the [existing hands](lifetime-rules.csv). Choose cap 0, 1 or 2 once per job before seeing the starting hand. Keep one physical hand. Start three balances at zero and mark all caps as possible. At each cue compare the decisions of the caps still possible, before the bill arrives. Drop any that would issue a different answer from the chosen cap. Update the survivors using **the one actual report**. A discarded cap stays out for the rest of this job. A later coincidence of answers cannot restore its missing history.

This takes two more three-bit balances and a three-bit mask. The angle, latest report and fast cue record agree wherever the histories still agree. The simulator may precompute the three paths for scoring. Verify the observed record independently by following just the chosen path with its reports. Never supply a discarded path's outcomes, the hidden job, a change flag, a boundary, the KL loss or the starting hand of the next job to the selector.

## Three ways to count a bill

Let $p$ be the cap lottery before a job, $A$ its draw, $C_t$ the survivors through decision $t$, $Y_t$ the actual miss indicator, and $b=1/12$ a fixed reference rate of one miss per job. For each cap $i$ sum

$$
S_i=\sum_{t=1}^{12}\frac{\mathbf{1}\{i\in G_t\}}{\sum_{j\in G_t}p_j}(Y_t-b).
$$

* **Whole** sets $G_t=\{A\}$ throughout. It assigns the entire bill to the chosen cap.
* **Split** uses all three until the first disagreement, then just the chosen cap. This removes the common beginning.
* **Shared** uses $G_t=C_t$. Two surviving caps share credit until they too separate. Keep counting consequences through the last decision.

Terms equal for all three can be dropped. Each class of identical decision histories has a common bill at that tick and is sampled with its total probability. Thus for each rule the expected difference $S_i-S_j$ over the lottery equals the difference in full miss totals on that job's fixed tape. The reference cancels. The shared rule averages out the identity of the draw within each surviving class.

Use the preceding **48 jobs**, including those with zero differences. Start all scores at zero. Pick a minimum total, breaking ties uniformly. Play it with probability 0.9 and each other cap with probability 0.05, from the first job. The actual probability of cap $i$ is $0.05+0.85/k$ if among $k$ tied minima and $0.05$ otherwise. Record two score differences per job for a rolling implementation. Compare costs without charging for memory.

Also replay the [original 48-job trial rule](lifetime-protocol.md#two-ways-to-revise-a-cap) unchanged, then change just its bill to the number of misses from the first split onward, zero on unanimous jobs. Both use ordinary per-cap sample means with priority for absent caps. Include the six-bit score, the three constant caps and the separately trained fixed gate.

## Tests on fresh lives

Keep the [previous test design](lifetime-protocol.md#test-without-a-boundary-signal), including both orders, 64 fresh lives per order per hand and 128 jobs per spell. Use NumPy streams `[seed, 300 + 10 * order_index + balanced]` with the 64 training seeds, quiet first at index zero. Share jobs, cues, report uniforms and choice lotteries. Repeat with whole jobs shuffled within each life and with the balanced change law. Use cue runs as primary and momentum as a check. No refitting.

1. Count jobs with any disagreement and decisions from the first disagreement onward. On a separate **uniform lottery** over the same jobs, compare whole, split and shared scores on identical draws. For the first 48 jobs of each spell estimate the three pairwise mean bill differences. Score mean squared error against the actual differences on those same tapes, averaged over pairs. Give the cheapest estimated cap the remaining 80 jobs of that spell, averaging ties. Measure the KL saving over a uniform cap there. This probe knows the boundaries and tests the quality of credit in isolation.
2. In continuous play give Norm no boundaries or resets. The primary cost comparison is **shared against whole** in nats per job, counting every decision and all exploration. Check separately against the original trial rule, the best fixed cap on each hand in hindsight pooled over both orders and the separately trained gate. Report the intermediate split rule and the two trial means even if they fare differently.
3. Measure the cap shifts between the last 32 jobs of successive spells, the fraction of lives with both shifts strictly in the expected directions, and the saving against randomly placing each life's realised cap counts. Compare with shuffled jobs. A better estimate, a better timed choice and a lower total cost are separate claims.

Average the two orders equally within seed. Use paired differences across the 64 seeds, with approximate 95% intervals of two standard errors either side of the mean. Report the controls as diagnostics. No stopping or tuning on the fresh results.
