# Which history helps the listener choose?

The [memory experiment](memory-span.md) found that 144 choices predicted the adaptive listener’s bills best, while always using 48 produced the fewest mistakes. Those comparisons used different streams of actions. On the old archive we tried scoring advice from one observed bill and comparing the two rankings on a shared stream. The margin looked small. Fix the following comparisons before running the new training and transfer tests.

## How to give credit for choices

Use the [same four histories](memory-span-protocol.md) of all, 144, 48 and 16 previous surprises. Each gives its usual probability q of letting the learned rule act. The other action holds the incumbent once. Predict a practice bill for the chosen action from each history before seeing the result.

Let p be the probability the listener actually uses to allow the rule. Let b be the mean of the listener’s previous bills in this run, initially zero. After drawing the action and receiving the single practice bill Y, add this cost to each adviser’s score.

* If the listener allowed the rule, add $(q-p)(Y-b)/p$.
* If it held, add $-(q-p)(Y-b)/(1-p)$.

Lower cost is better. Agreement earns no relative credit. The listener can calculate this using only its own randomisation and bill. For comparison also add each history’s squared forecast error for that same bill. Update every history with the one observed action and bill. Break score ties in favour of the longer history.

## Can that judgement travel to fresh listeners?

Train on the [existing archive](memory-span.csv), separately for each practice schedule and fit. In practice use the mean of the four advice probabilities for p. A unanimous forced action gives zero relative cost. Track both scores on exactly the same stream. No hidden odds, timing, unchosen bills or test scores enter either score. Only the observer can check the estimated advantage against both recorded outcomes for a single decision on that stream.

Run 96 learners per fit. Each gets 16 rounds of six lives. Each life presents all 672 histories in a fresh random order, with fresh future coins, action coins and hidden dates. Use each of LLL, HHH, LHH, HLL, LHL and HLH once per round in random order, with 5% and 65% lasting respectively. Draw boundaries after 192–256 and 416–480 surprises as before. Start the four histories and bill baseline afresh for each life. Carry forward only the two sets of cumulative scores. Learners never see the sequence names. Compare the winning histories after 1, 6, 24 and 96 lives. Also check the ranking from just the steady lives as an observer’s control.

Freeze each winning length and test it as the sole controller from the beginning of a fresh life. Use 672 fresh histories per schedule, 650000–650671 for 96 A then 96 B and 660000–660671 for 72 A then 120 B. Run all four fixed lengths separately on their own bills. Pair the six conditions and use 384 random orders per condition and schedule. Evaluate each learned length against every test replay for the corresponding fit, giving each of the six conditions equal weight. Count all 672 choices including exploration. The primary contrast is test errors per 100 unseen beats saved by the decision score over the forecast score after 96 practice lives. Report both samples, all four lengths, the learning curve and how often the two scores favour different lengths. Check separately whether the forecast and decision rankings part company on the shared practice stream.

## Can it do this during a single life?

As a separate test on the same fresh histories, let each score control choices online. Each listener uses the best score from just the preceding 48 surprises, with no previous training. Use the selected adviser’s probability. If that probability would force an action while other advisers differ, give the alternative a 10% chance in **both** listeners so that each action can be sampled. Keep unanimous forced choices unchanged. Compare the full test costs against one another and the fixed lengths.

Report variation over paired practice learners and fresh randomisations, with fits kept together. Replaying the same population histories adds experience of new orders and futures, not independent population seeds. The old data served for design and practice. No tuning or stopping on the fresh test samples.
