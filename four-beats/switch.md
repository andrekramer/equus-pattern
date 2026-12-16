# The partner changes the order

**The population adapted. Carrying a direction of change across generations gave little evidence of faster recovery. Keeping six old winners made the original order much easier to recover.**

The partner gives four cues, then leaves a gap for each nod and plays through each wink. In **A**, the gaps follow beats **1 2 3 4**. Without warning the partner changes to **B**, following **3 4 1 2**. After another 96 generations the partner returns to A. For example, a nod only on beat one calls for an entry on beat one, then on beat three, then on beat one again.

We continued the [original search](README.md) across both changes. The learner heard the same kinds of phrases throughout. Only the payoff changed. Teams started with random turns. Every generation, 24 teams each played 32 phrases and received a single total payoff apiece. A team made all four choices before any feedback. There was no signal to restart, swap turns or retrieve an old team.

![On both changes the two momentum settings recover at similar rates. Saved winners speed up the return to the original order.](switch.svg)

The chart shows the larger repeat. Zero is the incumbent **before** any new feedback. At one we have scored one batch and tested the selected team on separate unseen phrases. Every point is a mean over the same 256 seeds. The [replay](plot_switch.py) rebuilds all the intervening populations.

## Did inertia help adaptation?

There are two kinds of motion here. A rotor carries position and tendency from beat to beat. Inertial variation, selection and retention (VSR) also lets an offspring inherit part of its parent's last direction of change. We switched off only this second kind in the comparison. Both searches kept trying small and large mutations throughout.

In the [first 64 runs](switch-scores.csv), momentum improved accuracy over the first 24 selections in B by **1.46 percentage points** (paired 95% interval +0.30 to +2.68). We repeated the four-rotor comparison on [256 unused seeds](switch-repeat.csv). The early advantage disappeared.

| Four rotors, 256 paired seeds | Inertial VSR | VSR without search momentum | Paired difference in points (95% interval) |
|---|---:|---:|---:|
| New order, first 24 selections | 79.37% | 79.60% | −0.24 (−0.89 to +0.40) |
| New order, selection 96 | 92.85% | 91.96% | +0.90 (−0.12 to +1.89) |
| Original order again, first 24 selections | 88.93% | 88.83% | +0.10 (−0.57 to +0.75) |
| Original order again, selection 96 | 97.50% | 97.18% | +0.32 (+0.07 to +0.58) |

A small late difference on A remains. The main question concerned speed after a change. On that measure there was no reliable benefit from momentum. Differences use unrounded paired scores. All intervals are descriptive and resample seeds.

## Did it remember?

Imagine a team that plays B perfectly. On every held-out phrase exactly one of the two pairs of opposite beats has different signs. Switching back to A changes two of its four answers. Its accuracy will be exactly 50% until it changes what it does.

The inertial leader actually scored **46.76%** on A before feedback. One selection brought it to **67.73%**, eight to **88.49%** and 96 to **97.50%**. A high final score alone tells us little about what survived B.

We therefore gave another population the same amount of practice, all of it on B before its first encounter with A. The two populations faced the same final training batches. In the table, each score averages the first 24 selections on A after the switch.

| Population | Returning to A after A → B | First A after B → B | Benefit of previous A practice in points (95% interval) |
|---|---:|---:|---:|
| Inertial VSR | 88.93% | 89.11% | −0.18 (−0.85 to +0.49) |
| VSR without search momentum | 88.83% | 89.28% | −0.44 (−1.00 to +0.11) |
| Inertial VSR with six saved winners | 96.59% | 88.16% | **+8.43** (+7.84 to +9.02) |
| VSR without search momentum, six saved winners | 96.32% | 88.28% | **+8.05** (+7.44 to +8.67) |

The comparison population had twice as much practice at B. In the initial 64 runs we also tried a fresh population on the final A batches. Returning inertial teams scored 1.00 point below a fresh start without the archive and 6.07 points above it with the archive. The extra benefit of previous A practice attributable to momentum in the repeat was +0.27 points without an archive (−0.59 to +1.12) and +0.38 with one (−0.29 to +1.05).

### What survived in the population?

The archive saved a random sample of six earlier winners with their velocities. Every generation two saved teams competed for the current payoff, taking the places of two offspring. The number of evaluations stayed fixed. Storage increased. No entry recorded which order it had played or what score it had earned.

* In the first 64 runs, at the end of B the best of the six active survivors in the archived inertial search could still play A at just **48.42%** on average. The best of the six saved teams scored **96.12%**. Only the observer got to make this comparison.
* In the 256-run repeat, the archived inertial leader scored **47.04% before feedback**, **88.46% after one selection** and **96.95% after eight**. The corresponding scores without storage were 46.76%, 67.73% and 88.49%.
* In a follow-up check, the first winner on returning to A matched all eight parameters of an earlier A winner **exactly in 187 of 256 runs** with the archive, under each momentum setting. Every match was in the archive at the end of B and absent from the six active survivors. We found zero exact matches without an archive.

This is a form of recall through competition. An old answer can survive while it is losing. One round of consequences can put it back in use.

Could the population itself decide which losing teams to keep and when to give them another try? The [next experiment](retention.md) takes away the separate archive and lets those decisions evolve.

## Why change the number of turns?

The [original pair](../four-beats.md) faces a mathematical obstruction. Write $h_k$ for the mean response to a unit cue $k$ beats ago. The first reply in B must follow cue three, so $h_2<0$ and $h_1=h_3=h_4=0$ for exact decisions on arbitrary real cues. The third reply must follow cue one, requiring $h_6<0$ as well.

For two equal-weight rotors the first and third cancellations force opposite real parts and equal squared imaginary parts, unless both real parts vanish. In that exceptional case $h_4=0$ forces both multipliers to vanish. Otherwise the two multipliers have equal length $\rho$, and $h_4=0$ gives $h_6=-\rho^4 h_2$. The two required responses have opposite signs. The [Lean theorem](../lean/Equus/TurnIdentification.lean) `no_half_swap` checks the contradiction. It gives no numerical ceiling on accuracy for a finite set of phrases.

Four rotors can do both jobs. To check capacity, duplicate the original 45° and 135° pair for A. For B, take one original pair and two 90° turns, all at unit retention. Their contributions cancel at lag four and give $-1/2$ at lags two and six. The [tests](test_switch.py) check these examples. No angles are supplied to the learner.

## What else affected recovery?

These controls use the initial 64 seeds and inertial VSR. Each entry is the mean held-out accuracy of the last selected team in the block.

| Search | First A | B | Return to A |
|---|---:|---:|---:|
| Two rotors, original cooling schedule | 99.49% | 76.63% | 87.80% |
| Two rotors, mixed mutation sizes | 99.37% | 81.09% | 99.60% |
| Four rotors, original cooling schedule | 98.92% | 80.90% | 89.14% |
| Four rotors, mixed mutation sizes | 97.59% | 94.05% | 97.74% |
| Four rotors, mixed sizes and archive | 97.44% | 94.13% | 97.85% |
| Six-tap delay line, mixed sizes | 98.94% | 99.08% | 98.91% |

The original search had nearly stopped varying its survivors when the order changed. Continuing to explore at several scales helped considerably. The delay line readily learned both orders. It uses six registers and can reach lag six directly. The four rotors use eight real state values.

With four rotors and mixed scales, 48 of 64 inertial runs and 40 of 64 plain runs reached 90% for three consecutive selections in B. All 64 of each did so on returning to A. The median first generation of that streak on return was nine for inertial VSR and one with the archive. Only eight inertial runs without storage passed the [original stricter test](protocol.md#evaluation) at the end of B. Adaptation was often partial.

## Reproduce the experiment

See the [protocol](switch-protocol.md) for schedules, pairing and costs. From the repository root with Python and NumPy, these commands run the tests, replay the first study's block leaders, summarise the repeat and regenerate its ABA trajectories in memory. The last command also verifies the figure.

```sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_switch.py
python3 -B four-beats/repeat_switch.py
python3 -B four-beats/plot_switch.py
```

To refit all populations and compare the archives on the same numerical stack, use new output paths. The [search](switch.py) and [repeat](repeat_switch.py) refuse to overwrite existing files.

```sh
python3 -B four-beats/switch.py --output four-beats/replay-switch.csv
python3 -B four-beats/repeat_switch.py --output four-beats/replay-repeat.csv
cmp four-beats/replay-switch.csv four-beats/switch-scores.csv
cmp four-beats/replay-repeat.csv four-beats/switch-repeat.csv
```

For the proof, follow the [Lean setup](../lean/README.md#check-the-general-memory-theorem) and run `lake build Equus` in `lean`.
