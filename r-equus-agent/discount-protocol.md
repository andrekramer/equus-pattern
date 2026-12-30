# When should Norm discount success? · Protocol

The [four-way study](four-way.md) let Norm change the effect of a balance on the decision threshold. The rate at which the balance forgot old reports was fixed. Here we vary the chance that the job changes during practice. Can selection learn to discard credit specifically after a miss, and does doing so pay?

## A hidden change during practice

Keep the [original starts and noisy bills](learn-norm-protocol.md). At half the starting job is fair with probability 3/4. The alternative is red or blue with equal probability. At 99% red and at certainty the starting job is red with probability 3/4 and the alternative is blue. In each case one quarter of runs already start on the alternative job.

Draw a potential boundary uniformly after 3 through 8 of the 12 decisions. Independently, change jobs there with probability **0, 1/4, 1/2 or 3/4 per run**. A change swaps the starting job and its alternative for the remainder. At most one change can occur. This is neither a per-tick hazard nor a signal to the gate. The cue and bill on a tick follow the current job. The stored bill comes from the previous decision. There is no forced first blue in practice.

Frequent swaps also make the alternative more common. Include a second 50% condition, called *balanced*. Swap one third of initially aligned jobs and every initially misaligned job. The two flows each have probability 1/4. The job proportions at each tick are then the same as with no changes. This changes the relative frequencies of the two directions of change. Compare with both zero and ordinary 50% practice.

## Same hand, different ways to forget

Keep the [four-way settings and budget](four-way-protocol.md#what-changes). Use both the run of cues and damped momentum. For each, train four families.

* **Latest** uses the last bill with no balance.
* **Original** learns the effect of the balance on the threshold, with the original fixed discount.
* **Common** also learns one cap on old positive credit for every hold.
* **Separate** learns a cap after a pass and another after a miss. The two settings can be equal or in either order.

The gate sees the cue, acts, issues its probability and only then learns whether the action passed. After a hold, update the signed three-bit balance by

$$
m' = \operatorname{clip}_{[-3,3]}\big(\min(\operatorname{round}(4m/5), c_y) + y\big),
\qquad y=+1\text{ for a pass},\quad y=-1\text{ for a miss}.
$$

Each cap can be 0, 1 or 2. It limits **earlier positive credit**, before counting the new report. Negative evidence is unaffected by the cap. Two reproduces the original update since rounding maps three to two. At full confidence a miss therefore leaves −1, 0 or +1. Clear both accumulators on release and on ordinary turns. The last bill is always replaced. No gain or threshold constraint favours forgetting after a miss.

The four families have 4, 6, 7 and 8 fixed settings respectively. The moving state remains one angle and 5 or 8 bits. We supply the possible update rules. Within a run the chosen settings are frozen and only the records change. No learner is told the practice probability, clock, target, boundary or unchosen costs.

## Search and held-out tests

Use 64 new seeds 830000–830063. Keep the [selection budget](four-way-protocol.md#practice-and-transfer) of 57,344 candidate runs per family, condition and seed. Rank on realised misses. Couple starts, alternative colours, potential change times, switch uniforms, cue uniforms and bill uniforms across conditions and families. Reuse the search stream for a given family and seed across conditions. No test histories enter selection.

1. **Does training change how Norm uses a miss?** Primary comparison for the separate-cap gate with cue runs is 75% against 0%. Record the two caps, how often the miss cap is lower, and a behavioural check. Give each winner four alternating cues RBRB with three passes then a miss. Check the threshold for the next cue and the decision on a further blue. Compare with the same rule forced to keep the pass cap after that miss. Keep the last miss visible. Compare both copies only where the hand held the first four decisions. Report reach. Check momentum as a replication.
2. **Does the timing pay?** On 2,048 new runs per seed and test condition integrate the actual KL charges over all 12 decisions. Test each frozen cohort under every practice law. At 75% compare separate against independently trained common, original and latest. Also tie the learned miss cap to the pass cap without retuning any other setting. This intervention tests reliance. A win over the retrained common family is stronger evidence of a useful timing rule. A frequency effect on the old gate alone could come from retuning thresholds.
3. **Does it transfer?** Reuse the four-way held-out streams in seed order, with all three starts and 0, 12, 24, 60 and 120 quiet decisions. These are fixed benchmarks. After copying the complete state, force the same blue, then follow 11 further decisions under steady or lasting blue jobs. Report the chance of holding all 60 fair decisions, continued protection, sustained delay including failures, and steady and switch KL. Include early departures. Also compare histories on which both the 0% and 75% winners held half for all 60 decisions. Check the effect of tying the two caps on these forks.

Use paired differences by independent training seed, with approximate 95% intervals of mean ± two standard errors. For the main question look for more frequent selective discounting after change practice, an effect on reachable decisions and lower fresh cost at 75% than with a learned common cap. Distinguish these results if they disagree. A shorter delay accompanied by lower survival is a trade. Other rates, alternative families, controls and age comparisons are descriptive. A frozen gate can react to its own reports. This experiment does not give it a running estimate of how often the world changes.
