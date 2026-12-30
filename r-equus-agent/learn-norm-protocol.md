# Can Norm learn when to reopen? · Protocol

The [three-cue gate](one-hand.md) gave up a correct half on 88.62% of fair runs. Fix the following comparisons before running the selection experiment. We supply the goal, the hand and the possible questions. The review rule has to be learned.

## One new observation after acting

Keep the [one-hand task](one-hand-protocol.md) and its 12 decisions. In half the practice runs the hand starts at half. Split the rest equally between 99% and 100% red. On **three quarters** of runs the original job continues. Its best red probability $q$ is 0.5 for half and 0.99 for either red start. On the other quarter, half needs to favour a randomly chosen colour and red needs to favour blue. The coloured jobs have $q=0.99$ or $0.01$. The hidden job stays fixed during a run. Cues are independent fair colours for half and 90% reliable for a colour. Let the first cue vary normally.

After the learner issues $k$, give it one noisy bit. With $D=D_{\rm KL}(k\Vert q)$, the chance of a miss is

$$
0.05+0.90\,D/\log 100.
$$

This lies between 0.05 and 0.95 for the allowed targets. One can draw a uniform tolerance between zero and $\log 100$, report a miss if the cost exceeds it and flip the report 5% of the time. Thus expected total misses and expected total excess cost rank policies in the same order. A miss gives no direction. Both answers remain possible at every cost. We deliberately add a noisy assessment of the action, including when the hand stays still. There are no rewards for hypothetical actions.

## What may vary

* Action is unchanged. Use the original R-rule at rate one. Protect exact half and any hand at least 95% sure of a colour. On release restart at half and take a single ordinary turn on the present cue.
* Keep the signed length of the current run of objections, capped at seven between ticks. A settled colour counts only contrary readings. At half either colour can build a run. On release and during ordinary learning clear the count.
* Test the run including **today's** cue against the threshold selected by the **previous** bill. Start with the pass setting, with no free report about the initial hand. The previous bill is replaced after every decision. Both settings may take any value from 1 through 8 or never. Select a separate pair for half and a settled colour. No ordering is imposed on the four settings.
* A **cue-only** population has the same practice, feedback for selection and storage allowance. Tie the two settings at each position, so a bill cannot affect the next decision. Give both populations one angle, up to five bits of changing memory (15 signed counts and a bit), one cue, one decision and at most one turn per tick. Count four fixed settings separately from working memory. There is no clock or report of the target.

## Variation, selection and retention

Use 64 independent paired populations, seeds 710000–710063. Start 16 rules uniformly at random. For each of 12 generations, play all 16 on 256 fresh runs. Draw the jobs independently with the probabilities above. Share jobs, cues and uniform bill coins across candidates and the two populations for the same seed. A candidate only sees its own realised bills. Clear hand and history between runs.

Keep the four rules with fewest misses, make ten copies of uniformly chosen survivors with one randomly chosen setting changed to a different value and introduce two random rules. Sample one setting per tied pair in the cue-only population. Break score ties at random. After the 12th selection play just the four survivors on 2,048 fresh runs and retain the winner. Keep the first unselected rule, the leader of generation one and the final winner. No test scores enter selection. Report the actual search budget separately from the cost of running one retained rule.

## Frozen test

Use the full probability law of new cues and bill coins. Propagate probability mass over equivalent states. Reuse no practice scores. By colour symmetry use blue for the changed half. Report mean costs separately on each job and combine them in the practice proportions. **Primary test** — paired saving in 12-decision cost of the feedback winners over the cue-only winners. Show variation between independent seeds, paired wins and the mean at each learning checkpoint.

* Measure the probability of keeping half for all 12 fair decisions. Also measure sustained recovery under blue as in the [first experiment](one-hand.md#what-counts-as-recovering), including failures in the wait. Check false alarms and resets on steady red, recovery from both red starts, and add the previous illustrative charge of 0.01 nat per hold or release separately.
* Compare the old three-cue and six-cue gates, always holding, and the best fixed cue-only pair for this mixture chosen by the experimenter. For this stronger comparison allow each threshold 1 through 12 or never. The cue-only gate can use the spare feedback bit for a longer count.
* Replay the winners with the previous bill always reporting a pass. Separately condition both half jobs on **BBB**. Check the probability of leaving half by tick three. Only earlier feedback can distinguish those identical readings.
* Test a change later than any practised. Give half six ordinary fair ticks. Among histories still at half throughout, carry the entire state into 12 more ticks of fair or blue. Weight survivors by their probability across the cohort. Report the survival denominator, continued protection and recovery without a boundary signal.

Check the old rule against the original enumeration, the new weights against complete short histories, training against scalar traces, the timing of feedback, colour reflection, normalisation, meter bounds and the absence of a cue-only difference on the identical prefix. No claim of optimality outside the specified family.
