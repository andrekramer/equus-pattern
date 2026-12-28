# Can both hands learn their roles?

**Yes, in this two-colour task.** Start both hands at even odds, with neither assigned a colour. After 12 ticks of blue and 12 of red, the hands favoured opposite colours with probability **98.81%**. Freeze both angles there. Given two independent futures, one blue and one red, the same pair finished with the right preference in **both** with probability **94.72%**.

![Joint distributions of hand angles at tick 24. Training the selected hand produces two clusters in opposite corners. Giving each hand one trial concentrates both near red.](roles.svg)

The green corners show the two possible assignments. A hand on the grey centre line has no preference. Each dot represents a pair of stored angles, weighted by the probability of reaching it.

## Who gets to learn?

In the [earlier experiment](discovery.md), one hand was permanently red and the selector knew which slot meant blue. Now both hands start at $p=1/2$ and a fair coin picks the first to act. Each has nine possible angles from red to blue. The sensor reports the favoured colour correctly 90% of the time.

* **Choose.** Compare the probabilities the two hands assigned to the cue before moving. Switch when the other hand wins twice in succession. A tie clears the pending vote.
* **Learn.** Give the selected hand two trials. Each proposes a single step in a random direction and keeps the change if it increases the probability of the colour just seen. The idle hand keeps its angle.
* **Act.** Use the selected hand's updated probability for this decision. Only the scorer sees the optimal red probability, 0.01 in blue and 0.99 in red.

The selection rule, cue meanings and angle grid are supplied. The hands acquire their preferences through variation and selection. We weighted all possible histories by their probabilities, merging identical states. The [protocol](roles-protocol.md) gives the comparisons fixed before the calculation.

## Did the history determine the assignment?

A split means one hand gives red **strictly more** than half and the other **strictly less**. Both had to change to pass. With the neutral start, each assignment occurred with probability 49.40%. In 65.89% of all pairs each hand assigned its own colour at least 90%. Only 19.39% reached opposite certainties.

Two additional checks followed the main comparison.

1. **Hold the first slot fixed.** Start with A acting. After blue then red, A favoured blue and B favoured red with probability 91.36%. After red then blue, the reverse assignment had the same probability. The starting hand tended to specialise in the first block’s colour.
2. **Hold the active budget fixed.** Give the active hand one trial. Blocking the idle hand's trial gave a 96.27% split rate. Letting it learn from the same cue cut that to 19.03%. Giving the active hand the spare trial raised 96.27% to 98.81%. Most of the difference came from preserving the idle response.

## Can the pair answer either way?

At tick 24 copy each trained state, including the selector bits. Freeze the angles and let selection continue for 12 fresh ticks in each future. Count a success only when the selected hand favours the correct colour at the last tick in **both** copies. Compute that joint probability for each shared starting state before averaging. Also average the two branches' 12-decision [excess costs](escape.md#the-test) with equal weights.

| Rule | Split at tick 24 | Both futures correct | Frozen cost in nats | Live cost over 48 ticks |
|---|---:|---:|---:|---:|
| Two votes, train the selected hand | 98.81% | 94.72% | 4.52 | 23.48 |
| One trial for each hand | 19.03% | 18.25% | 16.52 | 59.92 |
| Assign red and blue slots in advance | 98.06% | 94.01% | 4.64 | 25.41 |
| Switch on one vote | >99.99% | 81.00% | 5.63 | 22.87 |
| Pause learning on a pending vote | 99.99% | 95.86% | 3.89 | 24.02 |

For the main rule the frozen cost was 7.62 nats on blue's return and 1.42 if red continued. Copying the active hand over the idle hand before the probes raised the mean from **4.52 to 27.23** nats. The live test continues learning through blue, red, blue and red, 12 ticks each. Its cost includes learning the roles in the first place.

**A split alone can mislead.** Even on 24 ticks of steady blue, the one-vote rule produced opposite preferences 84.60% of the time. The main rule did so 13.06% of the time. Acting on one vote lets an occasional noisy cue train a separate hand. Pausing on a pending vote also makes the roles rigid. Once the hands disagree, each can then move only towards its own endpoint.

## How long do the jobs last?

Keep learning and reverse the regime every 12 ticks. Of the main pairs split at tick 24, **97.14%** kept the same assignments at every tick through tick 48. After ten blue–red cycles, **79.76%** of the original split pairs had kept their jobs without interruption. At that point 99.25% of all pairs were split. A snapshot includes pairs that lost a preference and recovered it.

* **Starting certain of red.** Both hands could move. At tick 24, 92.20% were split. The first 36 decisions cost 30.99 nats against 37.02 in the earlier anchored search. This comparison changes both the anchor and how the selector chooses a slot.
* **Inherited motion.** With neutral starts, biasing each hand's next step towards its last successful direction raised opposite certainties from 19.39% to 44.31%. Uninterrupted survival through tick 48 fell from 97.14% to 89.26%. Total live cost barely changed, from 23.48 to 23.46 nats.
* **Noisier cues.** At 75% sensor accuracy, 91.28% of pairs split and 68.36% passed both frozen probes. At 95% accuracy those figures rose to 99.65% and 98.63%.

These two jobs fit the two available slots. In the [three-response follow-up](competition.md), even odds became useful too. When that job came last, the active hand usually gave up its colour.

## Reproduce

From the repository root, with Python 3.9 or later, run

~~~sh
python3 -B -m unittest discover -s four-equations
python3 -B four-equations/roles.py | diff - four-equations/roles.csv
python3 -B four-equations/plot_roles.py | diff - four-equations/roles.svg
~~~

The [experiment](roles.py) and [chart](plot_roles.py) use the earlier proposal and cost functions. The [tests](test_roles.py) include enumeration of short histories, swapping slots and colours, and paired futures.

In the [results](roles.csv), each row closes one 12-tick block. Use `start_red=0.5`, `policy=compete`, `motion=0`, `accuracy=0.9` and `schedule=alternating` for the main run. `blue0` and `blue1` count the two assignments. For conditional survival at tick $t$, divide `continuous` at $t$ by `split` at tick 24. Probe columns are populated at tick 24 only. `one`, `slot0_BR` and `slot0_RB` are the additional checks.

[Back to Four Equations](README.md#work-in-progress)
