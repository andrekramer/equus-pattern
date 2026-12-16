# Can the listener learn the turns?

**Yes, in the fixed four-beat duet.** With only the payoff for entering or waiting, 62 of 64 runs learned to play the right beats. The median pair of turns was **45.01° and 134.98°**. Every angle started independently at random over the full circle.

We supplied the [listener](../four-beats.md) with two rotating pairs, a shared input, an average readout, the bar boundaries and the rule for entering. It learned the turn and retention of each pair. The two slots had no assigned roles. The partner supplied a single score for each batch of duets.

## What one team learned

Give the first saved team (seed 1000, payoff only) a single nod of strength one. Each member adds a contribution to the reply. Here is what happens as the gesture gets older.

| Beats since the nod | First rotor | Second rotor | Mean |
|---:|---:|---:|---:|
| 1 | −0.424089 | +0.425716 | +0.000814 |
| 2 | −0.000359 | +0.001583 | +0.000612 |
| 3 | +0.153003 | −0.152286 | +0.000358 |
| 4 | −0.129644 | −0.130233 | −0.129938 |

At the first reply beat the last three gestures are one, two and three beats old. Their contributions almost cancel. The first gesture is four beats old and both rotors now point towards entry. This team chose correctly on **99.80%** of unseen beats, even though it returned only about 13% of the original strength.

## What did selection reward?

The [experiment](experiment.py) keeps a population of 24 teams. Six survive each generation. Offspring vary their parents’ angles and retention rates, carrying forward some of the previous direction of change. Two fresh teams join each round. We ran 96 generations with 32 shared phrases per generation. Selection sees only the score. No target turn appears in the search or the scoring rule.

We tried two kinds of feedback in separate runs.

* **Payoff** gives +1 for entering in a gap, −1 for interrupting and zero for waiting. A positive cue four beats earlier means a gap.
* **Echo** rewards reproducing the entire signed phrase with its signs reversed. This score also cares about how strongly the listener replies.

Each run faced 2,048 fresh phrases from eight sign patterns withheld throughout training. A **choice pass** required at least 99% correct on those beats and every decision correct on all 16 unit-strength patterns. An **echo pass** required worst absolute error at most 0.01 for every beat of every phrase with strengths up to one. Linearity lets us compute this maximum from the corners of the input box. The numerical checks use floating point.

| Team and selection | Mean accuracy after payoff training | Choice passes after payoff training | Echo passes after payoff training | Echo passes after echo training |
|---|---:|---:|---:|---:|
| Two rotors, inertial VSR | 99.50% | 62/64 | 15/64 | 55/64 |
| Two rotors, VSR without search momentum | 99.41% | 62/64 | 4/64 | 55/64 |
| Two rotors, random challengers | 93.58% | 0/64 | 0/64 | 0/64 |
| Two rotors selected separately | 86.43% | 1/64 | 0/64 | 0/64 |
| Eight rotors, inertial VSR | 98.50% | 22/64 | 0/64 | 0/64 |
| One rotor, inertial VSR | 76.47% | 0/64 | 0/64 | 0/64 |
| Four-tap delay line, inertial VSR | 99.85% | 64/64 | 10/64 | 64/64 |
| Four-state linear recurrence, inertial VSR | 96.25% | 6/64 | 0/64 | 8/64 |

**Joint selection mattered.** Selecting the two rotors separately and averaging the winners lost over 13 percentage points. Adding more rotors did not improve the result under the same number of candidate evaluations. The simple delay line was the most reliable learner. It has a shift operation built in and learns its four taps. The two-rotor listener has the same four real state values and four learned parameters.

**Search momentum had no clear advantage for choosing the right beat.** The paired difference in mean accuracy was +0.09 percentage points, with a descriptive 95% bootstrap interval of −0.75 to +1.04 points across seeds. Both variants retained successful teams and carried motion between beats. The extra momentum across generations was the only change in this comparison. The difference in incidental echo passes under payoff training merits a separate test. With explicit echo feedback both variants passed 55 times.

## What persisted through the silence?

Mean accuracy of the two-rotor payoff leaders rose from 76.57% after the first selection to 85.30%, 96.30%, 98.57% and 99.50% at generations 8, 24, 48 and 96. We evaluated the saved leaders after training. Across all 64 final teams, 98.20% of held-out phrases were entirely correct. The two runs missing the choice criterion scored 92.38% and 83.91% (seeds 1001 and 1022).

We then changed the frozen teams at the bar line, leaving their current positions alone. **Exchanging the two tendencies** dropped mean accuracy to 74.81%. Erasing the tendencies gave 74.22%. Holding the whole state still during the reply gave 37.51%. The exchange acts on the signed coordinates that actually evolved. Reversing a rotor’s convention for positive phase can change the effect of the exchange, even though it leaves the ordinary output unchanged.

## Why those angles?

After the numerical run we proved a necessary condition for this particular two-rotor architecture. Assume exact play on unrestricted real cues. Write the two complex multipliers as $z,w$ and the mean response at lag $k$ as

$$
h_k=\frac{\operatorname{Re}(z^k)+\operatorname{Re}(w^k)}{2}.
$$

Fix the first cue at one. The first reply is $h_4+b h_3+c h_2+d h_1$. To enter for **every** real continuation $b,c,d$, that reply must always be negative. Any nonzero coefficient of a later cue could overturn it. Hence $h_1=h_2=h_3=0$ and $h_4<0$.

The first cancellation gives $z=u+iv$ and $w=-u+it$. The next two give

$$
v^2+t^2=2u^2,\qquad u(t^2-v^2)=0.
$$

If $u=0$ both multipliers vanish, so the listener cannot enter. Therefore $v^2=t^2=u^2$. Both turns lie on diagonals, with opposite real parts and equal length. Ignoring handedness and order gives precisely **45° and 135°**. The [Lean proof](../lean/Equus/TurnIdentification.lean) checks the expansion and this necessary condition in `first_taps` and `forced_turns`.

The [four-beat echo](../lean/Equus/FourBeats.lean) explains the remaining freedom. A common positive retention $\rho$ gives a reply $-\rho^4 x$ for each cue $x$. Every such retention makes the same choices. Preserving strength requires $\rho=1$.

This explains the numerical result without turning a finite test into a theorem about learning. Across the 62 successful payoff teams, both turns were within 0.39° of the predicted directions and the two retentions differed by at most 0.0062. Across the 55 successful echo teams trained for strength, each retention was at least 0.99986. The theorem assumes arbitrary continuations. The learner saw only bounded phrases.

## Scope and reproduction

This is the fixed-order task with resets. Rotors share the final score and do not steer each other during a phrase. The [next experiment](switch.md) changes the order without warning and then restores it. A [third experiment](retention.md) lets the population learn who stays and when to return. Learning the number of pairs and testing direct coupling remain open. The [protocol](protocol.md) records the pilot, split, controls and criteria. In particular the comparison matches evaluation counts, and the architectures differ in computation.

From the repository root, use Python with NumPy (tested with Python 3.12.3 and NumPy 2.5.5). The [audit](audit.py) replays all 1,280 saved leaders beat by beat using real coordinates and prints the comparisons, including every control. The experiment writes only when given a new output path.

```sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit.py
python3 -B four-beats/experiment.py --output four-beats/replay.jsonl
cmp four-beats/runs.jsonl four-beats/replay.jsonl
```

The [archive](runs.jsonl) holds one row per feedback condition, architecture, selection method and seed. Rotor parameters are signed radians followed by retentions in the original order. The angle summaries fold handedness and sort by angle. Exact reproduction was checked on this machine. Other numerical libraries may resolve near ties differently. For the proofs, follow the [Lean setup](../lean/README.md#check-the-general-memory-theorem) and run `lake build Equus` in `lean`.
