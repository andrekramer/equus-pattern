# Can a certain hand recover?

A small control test for [Four Equations](README.md#work-in-progress). This protocol fixes the comparisons before running them. No rule is fitted.

## What the listener sees

Start with a red hand at $p_0=0.99$ or $1$. The hidden optimum for red is $q=0.99$ on a steady run. On a switch run it changes from $0.99$ to $0.01$ before the first cue. The listener sees just a sequence of colours. Independently at each tick a sensor names the favoured colour with probability $0.9$. The listener gets no change flag, target probabilities or cost feedback. Its choices do not affect later cues.

At each of 12 ticks, read one cue, update, then choose the red probability $k$ for a fresh draw **before the next cue**. Score the [one-step control cost above the optimum](forgetting-one-bit.md#one-decision), $D_{\rm KL}((k,1-k)\Vert(q,1-q))$ in nats. Sum these costs over the 12 decisions. This measures a sequence of one-step tasks with a common hidden regime. The controller has no access to the draw or its result.

Enumerate all 4,096 cue strings and weight them by their probabilities in each regime. Also compare the two regimes **conditional on the same first blue cue**. A blue reading can be a false alarm in the steady regime. Later noise is still possible. Inspect the isolated miss followed by 11 red readings and the uninterrupted blue run separately.

## What can change

* **Original and softened.** Use the [angle update](../lean/Equus/GeometricAllowance.lean) with $\eta=1$ and $\epsilon=0$ or $0.01$. A red cue points to angle zero, a blue cue to $\pi/2$. Use the current forecast as the action probability. Only the gain sees the softening.
* **Average.** Give the latest red indicator weight $1/4$ and the previous probability weight $3/4$. This is an untuned one-number comparison.
* **Bit and latch.** Both emit red for $p\geq1/2$ and blue otherwise, using the original hand. Bit keeps its angle for the next update. Latch replaces its angle with the emitted certainty.
* **Latest and confirm.** Keep the initial hand and a certain blue hand fixed. Start with the initial hand selected. Latest selects the hand indicated by the cue. Confirm switches after two consecutive cues against the selected hand. A supporting cue clears the pending objection. **Duplicate** runs the same confirmation rule with two copies of the initial hand.

The budget is at most two stored hand values and two selector bits, one cue and one action per tick. Single-hand rules use one real value. Selectors use one active index and at most one pending bit. There is no search or training. The blue alternative is supplied in advance. Only compare like-for-like changes to attribute an effect to selection or storage. We make no assumption of equal arithmetic cost.

## What to report

Compare confirmed recall with duplicate storage on total excess cost after the switch, separately for each start. Compare confirmation with immediate recall on both steady and switch costs. Report both conditional branches without assuming how frequent a real switch is. As a sensitivity check vary sensor accuracy to $0.75$ and $0.95$ with the rules fixed.

Count an alarm as **any** blue-majority action ($k<1/2$) on steady red. On a switch, count decisions before the first blue majority, capped at 12 when none occurs. Also record whether blue is favoured on the last decision, which hand acts, whether the stored value moves and whether selection changes. A first crossing need not last.
