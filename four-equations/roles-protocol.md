# Can both hands learn their roles? · protocol

The [previous search](discovery.md) kept a red hand fixed and routed confirmed blue readings to the other slot. Remove both advantages. Fix the following tests before computing the results. No rates are fitted.

## What is supplied?

Two interchangeable hands begin at even odds. Toss a fair coin for the first active slot. Each hand occupies one of the same nine angles $j\pi/16$ for $0\leq j\leq8$, predicting red with probability $\cos^2(j\pi/16)$. Neither hand begins with a colour preference. For a direct comparison with the earlier task, also start both at certain red on this same grid.

Use the [two-state sensor and cost](escape-protocol.md). Each reading independently reports the favoured colour with probability 0.90. The optimum red probability $q$ is 0.99 in red, 0.01 in blue. The learner receives the reading alone. The scorer knows the regime and adds $D_{\rm KL}(k\Vert q)$ in nats for the realised policy $k$ at each decision. Actions have no effect on future cues.

## One tick

1. Compare the hands **before** mutation. The other hand wins a vote if it gives higher probability to the observed colour. Two consecutive votes for the challenger switch the active index. A tie or a win for the incumbent clears the pending vote. Neither comparison refers to a slot's name or a block boundary.
2. Give the active hand both local trials. Each proposes one step up or down with equal probability, clipping at the endpoints. Keep a proposal only if it improves the probability assigned to this cue. The second trial starts from the survivor. The idle hand keeps its value. The active hand can change even on the first contrary reading.
3. Use the updated active hand for this decision. No regime label, cost, draw or change signal goes back to either hand.

The budget is one cue and two proposal opportunities per tick, two stored angle indices, an active index and a pending bit. Allow one direction sign per hand in the motion comparison. The observer's history flags never enter the policy.

## Comparisons

* **Compete** uses the rule above. **Share** keeps the selector but gives each hand one trial on the same cue. This removes exclusive training at the same total budget.
* **Assigned** lets both hands change but uses the old mapping of red to slot 0 and blue to slot 1 with two-cue confirmation. This measures what the labels buy.
* **Immediate** transfers control on one strictly better reading. **Pause** uses two votes and blocks both trials while a vote is pending. Blocked opportunities cannot be saved for later. These are tests of the selector and of protection while it decides.
* Repeat compete and pause with [inherited motion](discovery.md#does-the-search-rule-matter). After an accepted step, that hand's next proposal repeats the direction with probability 0.75. Otherwise reuse the existing local proposal and acceptance rules. No fresh jumps in any run.

## Tests

Run 12 ticks each of blue, red, blue, red. Carry both hands and the selector across all reversals. Also run 24 ticks of steady blue from scratch. With neutral starts check the reflected colour order and exchange of slot names. At neutral starts repeat compete, share and pause at sensor accuracies 0.75 and 0.95. Extend the main neutral compete and pause runs through ten full blue–red cycles (240 ticks) to check persistence.

* **Acquisition.** At tick 24 count a split only if one hand strictly favours blue and the other strictly favours red. A tied hand fails. Report both assignments, the probability that each specialist gives its colour at least 90%, and the probability of opposite certainties. Compare with steady blue. The neutral start requires both hands to change to pass.
* **Retention.** Of the pairs split at tick 24, how many preserve the same two strict preferences after every tick through tick 48? Losing a preference even briefly counts as loss. Compare with simply finding a split at the end. Extend this check to tick 240.
* **Use without relearning.** Fork the full tick-24 population twice. Freeze both hand values, leave selection running and give one copy 12 new blue-regime cues and the other 12 new red-regime cues. For each starting state multiply the two conditional probabilities of finishing with the correct strict majority, then average. The two future streams are independent given that shared state. Also report each branch's expected cost and their equally weighted mean. Erase the idle hand by copying the active value over it and repeat the frozen comparison with the selector bits intact.
* **Cost of learning.** Sum costs over the four live blocks separately from the probes. Check both the first discovery and the cost of the reversals when varying inherited motion.

Propagate probability mass over all readings, proposals and initial choices, merging identical states. Verify against full short histories, colour and slot symmetries, the earlier selector on a fixed opposing pair and conservation of probability. Conditional survival uses the tick-24 split probability as denominator. The experiment supplies the comparison rule, ordering of angles and interpretation of cues. It asks which responses and assignments emerge within those constraints.
