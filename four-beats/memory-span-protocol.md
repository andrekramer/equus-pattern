# When should the listener look further back?

This follows [the readiness experiment](readiness.md). We tried the selection rule below on the old histories. It often favoured a short history after the first change, with a less clear response on returning to familiar odds. Fix the following test before generating new histories.

## One choice and one bill

Reuse the [same paired fork](readiness-protocol.md) with equal prices. At each surprise allow the learned rule to act or hold the incumbent once. Observe only the chosen leaders’ total practice errors over the following 24 batches. The four fits run separately. Only the outer learner carries information from one surprise to the next.

Offer histories of the last **16, 48, 144 or all** previous surprises. Each keeps a count and sum for each action from the same stream of chosen actions and bills. Before the next bill each predicts its cost for each action with the mean for that action. If missing, use the mean over both actions in that history, or zero at the very start.

1. Use the history with least total squared prediction error over the last 48 bills. Give ties to the longer history. Each score uses the forecast made before each bill arrived.
2. Use that history’s [original decision rule](audit_readiness.py). Try a missing action first. Otherwise choose the cheaper mean with probability 0.9. Break action ties fairly.
3. Show every predictor just the bill for the action taken. Score all forecasts for that action, then update all four histories. No estimate of changing odds, counterfactual cost, test panel or change signal enters this decision.

This learns which history to **consult**. The summaries for longer histories survive a short choice. We supply the menu, the 48-bill scoring period and the exploration rule.

## Fresh comparisons

Use 672 fresh histories per schedule, seeds 630000–630671 for 96 A then 96 B and 640000–640671 for 72 A then 120 B. Use both regardless of outcome. On each of 384 replays permute the histories without replacement. Pair order, future coins, action coins and hidden boundaries across conditions and policies. The first boundary comes after a uniformly drawn 192–256 surprises, the second after 416–480 from the start, drawn independently. The learner never sees them.

L means a 5% chance that a surprise lasts and H means 65%. Use all six sequences LLL, HHH, LHH, HLL, LHL and HLH. The first two have no changes, the next two change once and the last two return. Within a replay the three sequences starting alike encounter the same history up to the first boundary. The one-change and return cases also share the entire second spell.

Compare the adaptive choice with each of the four fixed lengths, each acting on its own bills. Also **exchange the chosen lengths** between listeners. For condition index c and replay r, take the lengths from condition (c + r modulo 6) modulo 6 in replay (r + 1) modulo 384, keeping the fit. This permutes the adaptive length traces exactly at every step, with all six donor conditions equally represented for each recipient. Recipients still act and learn on their own stream. Only this offline control gets a donor trace.

## Separate behaviour from benefit

* Count 16 and 48 as short. Measure short use in the 32 choices before a hidden boundary, choices 33–64 after it and the last 32 of the following spell. All windows are available by the first measurement. For each direction of first change, look for more short use than in the identical steady prefix continued without a change, then a fall in short use as the new odds persist. Check individual moves from long to short and back within the same listener. At the second boundary compare a return with continuing at the new odds.
* Count errors per 100 unseen beats over all 672 surprises including exploration. Compare each sequence and the equally weighted mean of the six. Does choosing the timing beat exchanging the timings? Does it beat each fixed length, including the best one in hindsight? Report separately for both samples. Examine prediction loss on the learner’s actual choices as a separate measure.
* Average across fits and replays. Report paired variation across randomisations conditional on each archive, keeping all fits and paired conditions together. The replays supply no extra independent population histories. No further tuning on these two samples.
