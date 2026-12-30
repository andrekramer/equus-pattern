# Can earlier feedback protect a successful half? · Protocol

Fix this comparison before selecting any rules. The [proposal](two-timescales.md#the-four-way-experiment) splits recent direction from past success. We supply both candidate records. Norm learns how to use them through selection across generations.

## What changes

Keep [the original practice task](learn-norm-protocol.md), including its three starting hands, fixed jobs, 12 ticks, cue probabilities, delayed noisy bills, unit R-rule turn and protection boundaries. Keep the old job hidden. A release clears both accumulators and uses the triggering cue once from half. Clear both on an ordinary turn too. The last bill is replaced after every decision, initially set to pass. Only a hold earns credit for the protected response.

| Family | Fast record | Slow record |
| --- | --- | --- |
| run | Consecutive objections | None |
| momentum | Discounted cues | None |
| balance | Consecutive objections | Discounted reports |
| both | Discounted cues | Discounted reports |
| clock, momentum-clock | As in run, momentum | Discounted count of holds |
| long, fine | Longer run, finer momentum | None |

* **Fast.** Keep the old signed run capped at seven between ticks, or update signed momentum to the nearest integer to $2z/3+3x$ for colour $x=+1$ (red) or $-1$ (blue), capped at ±7 on storage. Compare the new strength in today's direction with the threshold before capping. At a settled colour a supporting cue cannot release. It clears the run but contributes to momentum. Two extra controls spend the spare three bits on the fast record. Long counts up to 63 with thresholds 1 through 12, 16 or never. Fine uses increments of 24, cap 63 and eight times the usual threshold.
* **Slow.** After a hold, round $4m/5$ to the nearest integer, add one on a pass and subtract one on a miss. Clip to ±3. The clock always adds one. Both start empty. At this precision the balance saturates quickly and the clock reaches three on its third hold. These are finite counters. No claim of an exact exponential tail.
* **Threshold.** Learn four base settings as before, 1 through 8 or never (encoded 9), depending on half or settled colour and last pass or miss. In the four families with a slow record learn two more settings, one per position, each from −2 through 2. Add the setting times the signed slow record to the base, clip to 1 through 9 and treat 9 as never. Zero ignores the history. Either sign is allowed. Long encodes never as 17.
* One angle plus four fast bits (seven for long and fine), one bill and zero or three slow bits. Count four or six fixed settings separately. Record holds, releases including resets, resets alone and turns. Show KL with and without a 0.01 nat charge per hold or release. No charge enters selection.

## Practice and transfer

Use 64 paired fresh seeds 820000–820063. Repeat the previous search budget per family and seed. Start 16 random rules. For 12 generations play all on 256 fresh runs, rank by realised misses with random tie breaks, keep four, mutate one setting in each of ten copies, add two random rules. Select among the final four on 2,048 more fresh runs apiece. Use the same jobs, cues and bill uniforms across families and candidates in a seed. Only the bill from the actual decision reaches the learner. Save the winner. Keep the [old feedback winners](learn-norm-rules.csv) as a reference.

Freeze all settings. For each seed simulate 1,024 independent test histories per start on separate streams. Use common random numbers across rules and for the two copies. Begin at half on a fair job, at 99% red or at certainty on a red job. Copy the complete state after 0, 12, 24, 60 and 120 quiet ticks. Force the first blue for both copies. Keep one job unchanged and turn the other blue for 12 ticks including that first blue. The new bill comes **after** the first decision. The learner sees no boundary. Share quiet prefixes across lengths.

## What would count

The primary comparison is **balance against run after 60 fair ticks**, over all histories. Also compare both against momentum, momentum against run and both against balance. Count the fraction holding throughout the quiet spell, then the fraction spending all 12 further steady decisions at the starting answer, time away, cumulative KL, sustained recovery probability and delay. Use the [original delay](one-hand-protocol.md#score-the-trade) with 12 charged for failure. Separately weight results for uninterrupted quiet survivors by how many reach the fork. At red starts also count any blue majority on steady red.

Report paired mean differences and approximate 95% intervals (mean ± 2 standard errors across the 64 independent seed pairs). Claim a strict improvement on protection without slower recovery only if the survival difference clears zero and the upper delay difference is at most zero. Also show whether a slowdown of a quarter decision can be excluded. Look at switch cost separately. Further comparisons are descriptive.

At 60 clear the slow or fast field alone at the fork. Keep the previous bill. Compare with the clock, and replay identical cue strings with different earlier reports, including alternating cues with repeated misses. For half at 60 compare recovery and switch KL at most the same steady alarm risk (any departure from half in the 12 decisions) and separately at most the same steady KL. Use the [earlier interpolation](one-hand-protocol.md#score-the-trade) over simpler family averages, including hold, the old winners, original and softened R-rules and exponential averages at rates 0.25, 0.5 and 1. Apply each reference throughout the quiet spell too. These are descriptive comparisons using test averages.

## What is the slow record worth at one choice?

Separately enumerate the original mixture **given a half start** (fair 3/4, red and blue 1/8 each). No forced cue or job change. At decision four group histories that held throughout by the four cues and the third bill. Split by the stored slow score. Force hold or release just here, then resume the frozen rule with each action's own future reports. Compute the [nested record price](nested-records.md) and the learned saving over the best short choice, both immediately and through decision 12. Include groups where the score is useless. Weight by reach before pooling. A bad choice can lose more than a useful distinction saves. Check the absolute margin identity and the clock's zero price.
