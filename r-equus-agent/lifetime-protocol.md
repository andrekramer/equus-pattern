# Can one Norm revise its discount? · Protocol

In the [discount experiment](discount.md) a different population practised in each environment. Now let the frequency of change rise and fall **within one life**. Keep a single hand, a single set of thresholds and the same two balance gains. Only the limit on earlier positive credit may vary.

## The two timescales

One job is the [previous 12-decision run](discount-protocol.md#a-hidden-change-during-practice). A fresh hand starts at half, 99% red or certainty. The starting job suits that hand three quarters of the time. The job can swap once after 3 to 8 ticks. Keep all cue probabilities, noisy bills and the original R-rule. Quiet means no swap. Changeable means a 75% chance of a swap per job. No forced first cue.

A lifetime consists of many such jobs. The learner knows that a new job is starting. It chooses a cap **before** seeing the start, cues or bills. Each new job clears the hand's local records. After a hold the hand discounts the signed balance, limits earlier positive credit to 0, 1 or 2, then counts the current report. The cap stays fixed for the job. The only observation carried between jobs is derived from the number of actual misses in the 12 decisions. No regime, change flag, phase boundary, target, KL cost or bill for a choice passed up reaches the learner.

## Two ways to revise a cap

* **Miss history.** Start a six-bit score at zero. After each completed job subtract the nearest integer to one eighth of the score (half rounds up), add twice the number of misses, then clip to 0 through 63. Choose one cap below a learned threshold and one at or above it. Try thresholds 8 through 40 in steps of two. Both caps can take any value in either order, including equal. Selection learns this mapping and the six original gate settings. No memory reset at a regime change.
* **Try the alternatives.** Keep the same six settings as each miss-history winner. Start with no observations of any cap. Choose uniformly among untried caps, then try the one with the lowest mean bill 90% of the time and a uniformly chosen other cap 10% of the time. Break ties uniformly. Use the last 48 jobs, 144 jobs or all jobs, counting time across all caps. An absent cap becomes untried again. This version learns cap preferences from its own choices during play. The [Four Beats readiness test](../four-beats/readiness.md) motivates the comparison.

Count the extra memory. In addition to the original eight local bits and angle, the first method carries a six-bit score. A working cap and a current miss total fit in two and four bits. The recent learners can store each completed job as two bits for the cap and four for the bill, plus a buffer position and fill count. Cumulative means need only counts and sums. Compare costs without a memory penalty.

## Practice

Use 64 independent paired searches, seeds 840000–840063. Train the miss-history rule and a separate **fixed** gate with one learned cap, using identical jobs for both. Use consecutive cue runs as the primary case and momentum as a second test. Keep the [four-way search budget](four-way-protocol.md#practice-and-transfer). Each of 16 candidates plays four independent lives of 64 jobs per generation, for 12 generations. Retain four, mutate ten copies in one setting each and add two random rules. Give each finalist 32 more lives. Select on total realised misses, with random tie breaks. This is 57,344 candidate jobs per seed and family. Each practice life starts in either regime with equal probability, switches after an unannounced 16 through 48 jobs chosen uniformly and ends after job 64. Sample both orders. Settings then freeze.

## Test without a boundary signal

For each winner test **64 fresh lives in each order**, each with three spells of 128 jobs. Use quiet → changeable → quiet and the reverse. Share jobs, cue uniforms, bill uniforms and action lotteries across methods within each life. Simulate the three possible outcomes of each job for the scorer. Reveal only the chosen count of misses, after that choice. This replay works because the hand starts afresh each job and the learner's only influence on the next job is its own retained history.

* Score all 384 jobs including exploration and delay. Report mean cumulative KL per 12-decision job. Pair methods within seed. Average equally across the two orders before pooling the 64 seeds. Show each order too. Give approximate 95% intervals as the mean difference ± two standard errors across seeds.
* Compare mean cap over the final 32 jobs before and at the end of each new spell. Look for a fall after the environment becomes more changeable and a rise when it settles. Also count the fraction of individual lives that do both strictly. Report early and late responses. A cap change can be behaviourally irrelevant if a gate ignores its balance.
* For each trained miss-history hand replay each of the three caps fixed for life. A stringent benchmark picks the cheapest fixed cap per seed in hindsight on the pooled test. Also price the scope for adaptation by choosing a separate cap per hidden regime on those averages. Neither calculation supplies evidence to a learner. Include the separately trained fixed gate so that a poorly tuned hand cannot make adaptation look good.
* Primary test for the miss-history gate uses cue runs and both orders pooled. Look for both directional shifts and a saving with the interval above zero against the same hand's best fixed cap. Check whether this also beats the independently trained fixed gate. Judge the three trial-based methods separately. Report movements and savings separately if they disagree.
* Shuffle the **same whole jobs** independently within each life to remove persistence. Keep their cues and bill coins together. Repeat the ordered test on new tapes using the [balanced 50% law](discount-protocol.md#a-hidden-change-during-practice) for the changeable spells. This preserves the job mix at each tick in expectation and changes the direction frequencies too. These are diagnostic controls. The learner never gets the order or the test type.

Learning to vary a cap between jobs is a narrower claim than learning the cause of a change or inferring a probability of change. The score update, cap choices and start of each new job are supplied.
