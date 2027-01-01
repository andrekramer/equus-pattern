# Which door deserves a hand? · Protocol

Fixed before generating the study runs. This is the bounded test of the [Monty Hall proposal](../markov-matrices-mc/what-deserves-a-hand.md#the-proposed-monty-hall-experiment). Two host rules, one selection exercise, no change of rules within a run. Stop after the comparisons and the exact memory calculation, including if they fail.

## Same view, two host rules

Draw the car and the first touch independently and uniformly among three doors. The learner can point to a position. Give the doors distinct marks unique to the round. Record the first touch and the opening, each as a mark and a position in the original layout. Neither event stays highlighted. Shuffle all three doors uniformly after the opening and present the two closed doors in display order. Their marks travel with them.

* **Informed.** Open an unchosen goat door. Break ties uniformly.
* **Random.** Open a uniformly random unchosen door without consulting the prize. Discard car reveals before showing the round to the learner. Count them separately. Give the learner no rejection counter, time signal or persistent mark.

Train separate copies from scratch. Neither sees the host rule, the prize location, any label for sticking or switching, or the score of an untried door. On a retained round the only feedback is whether the final choice won. Discard the events afterwards.

## What can earn a hand?

Start with one pooled forecast. Compare a candidate door with each earlier event on each field. In order these are first mark, first position, opening mark and opening position. For each comparison keep a forecast each for match and mismatch. The opening mark can never match a closed door. It is a check on the procedure. Positions can match after the shuffle.

Use the same random plays for all comparisons. For each tried door update the pooled forecast and one group per comparison. Keep the observed frequency (half before any trials) and the original [angular R-rule](one_hand.py) in parallel. Start at $\theta=\pi/4$, turn towards $0$ on a win and $\pi/2$ on a loss with rate $0.05$. Read the same angle as either $p=\cos^2\theta$ or $\sqrt p/(\sqrt p+\sqrt{1-p})$. The last readout undoes the squaring of odds at the interior zero of the expected turn. Both readouts rank candidates identically.

For each host and each of 64 seeds 910000 through 910063, use independent Python random streams for each phase and for layout/prize/host, first touch and second choice or tie. Stream names include the seed, host, phase and role. Count **retained** rounds.

1. **Practice, 2,048.** Choose both times uniformly. Freeze the forecasts afterwards.
2. **Selection, 4,096.** Again choose uniformly. For each readout compare mean squared forecast error with its own pooled error. Keep the split with the largest reduction if it exceeds **0.02**, otherwise pool. Break exact ties in the listed order. The [proposal](../markov-matrices-mc/what-deserves-a-hand.md#the-right-decision-for-the-wrong-odds) places this margin between the ideal frequency gain $1/36$ and the raw angular balance gain $1/100$. It is a supplied hurdle, chosen with those benchmarks in view.
3. **Forecast test, 4,096.** Score all frozen forecasts on new independent random plays, including rejected splits.
4. **Decision test, 4,096.** On new rounds with a uniform first touch, point to the closed door with the higher forecast, breaking ties with a shared independent fair draw. Score all fixed splits, pooling and each selected rule on the same layouts. Remove both first-touch fields on the same rounds and replay the frozen choice. With the event missing, neither door can match it. No position, earlier choice or random state reaches the decision except through the displayed record.

The primary selector uses frequencies. The raw and transformed angular selectors are diagnostics. Also evaluate the angular hands on the frequency-selected question and on the first-mark split whether selected or rejected. One played answer suffices for practice. Testing alternative policies on the same hidden prizes is the scorer’s work. No test scores reach Norm.

## What would count?

* **Discovery and restraint.** On at least 60 of 64 seeds per host the frequency selector should keep the first mark with the informed host and pool with the random host. Report the other choices too.
* **Decision value.** Compare selected wins with first-touch erasure, paired within seed. Require a mean gain within 0.02 of $1/6$ for informed and within 0.02 of zero for random. Report seed means and approximate 95% intervals using two standard errors over the 64 replicates. Report selection as counts. These are checks against fixed tolerances, not significance tests.
* **Controls.** Exhaust the two possible first touches for a fixed final view, all relabellings and display permutations. A preference for the unmatched mark must follow the door and reverse when only the touched mark changes. Erasure must make these histories identical. Enumerate the car, first touch, opening and shuffle independently of simulation. Verify the cost of erasure from the two host rules using [nested records](nested-records.md) in Lean 4.

Keep the two hosts separate throughout. Count event fields, forecasts, comparisons, practice and selection rounds separately from wins. We supply the four candidate comparisons, memory capacity, scoring rule and margin. A successful test would show selection among them. It cannot establish that the learner understands a host’s intentions or invents the comparison. Authorship, additional host strategies and further tuning are outside this test.
