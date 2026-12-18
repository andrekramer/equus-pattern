# Can Alice and Bob follow a hidden rotation?

**Yes, and in the main comparison inherited momentum more than halved the tracking error.** At one degree per generation, with 4,096 games per team score and a variation scale of 1.09°, the mean expected win rate was **84.963%** for inertial VSR and **84.038%** for plain VSR. Inertial VSR scored higher on all 256 paired seeds. Larger variations let plain VSR overtake it.

## A moving source

Start with the [fixed Bell pair experiment](bell-pair.md). For 96 generations the source stays still. Then rotate Bob’s half of each fresh pair by one more degree per generation for 90 generations. Without warning, reverse course for another 90. Half the runs turn clockwise first and half turn anticlockwise. There is no message between players. The source supplies the correlations. A joint search adapts their four measurement angles using only team scores.

For each new turn, **score the previous generation’s leader before anyone receives the new feedback**. Use its exact probability of winning on the new source. During training the referee draws fresh question counts and win counts. The learner gets only the total wins, except in the separate exact-feedback control.

![The fitted directions follow the source out and back. With the middle variation scale inertia reduces lag. A table shows how the score advantage changes sign at other speeds and variation scales.](turn.svg)

The graph shows the mean source angle that the incumbent settings would suit best. We reflect the runs that started in the opposite direction for display. On that scale the source was at 90° at the turnaround. The settings then tracked 83.45° on average with inertia and 72.53° without. When the source got back to zero the corresponding figures were 6.27° and 17.63°.

## Does the inherited direction matter?

Either player can compensate for the rotation. They can even split the work. There is no unique set of four angles to track. For each team we therefore ask which source rotation would give those four settings their highest expected score. Tracking error is the absolute angular distance from that rotation to the actual one, measured round the shorter arc. Lag counts falling behind as positive and running ahead as negative.

| Search at 1° per generation | Mean tracking error | Mean lag | Win rate on moving source | Win rate at best fitting angle |
|---|---:|---:|---:|---:|
| Inertial VSR | **6.06°** | 5.75° | **84.963%** | 85.223% |
| Plain VSR | 13.52° | 12.32° | 84.038% | 85.217% |
| Random sign on each parent’s velocity | 12.87° | 11.88° | 84.089% | 85.172% |

The two main searches found settings with almost the same potential score. Most of the difference came from keeping those settings aligned with the moving source. Freezing the inertial teams’ last stationary settings for the entire journey gave only 72.274%.

The [protocol](turn-protocol.md) fixed the primary comparison before the main runs. The paired gain was **0.925 percentage points** (95% bootstrap interval 0.893 to 0.957). Mean tracking error fell by 7.46° (7.26° to 7.66°). Giving each parent’s inherited velocity a fresh random sign preserved its length and the size of the noise term. Inertia beat this control by 0.874 percentage points (0.838 to 0.912). Each interval resamples whole paired runs.

## Same measurements, different next moves

After seeing the main results we ran a [follow-up](fork_turn.py) on **256 fresh seeds**. At the end of the outward leg reproduce the very same population in four branches. Check every angle and velocity for equality before intervening.

* Let the source continue in its old direction, or let it reverse.
* In each case leave the population alone, or reverse the six parents’ velocities once, before making the next proposals. Keep all four measurement settings and the variation rule unchanged at the instant of intervention.

In each pair of branches the incumbent has exactly the same win probability on step 91. The first possible effect on the incumbent comes on step 92. Here are the expected scores over steps 92–101 with 4,096 shots, the middle variation scale and a 1° turn.

| Source after step 90 | Keep velocities | Flip velocities | Keep minus flip, percentage points (95% interval) |
|---|---:|---:|---:|
| Carries on | **84.952%** | 84.761% | +0.191 (+0.162 to +0.221) |
| Turns back | 85.129% | **85.163%** | −0.034 (−0.048 to −0.020) |

The sign changed under exact feedback too, with smaller differences of +0.0062 and −0.0042 percentage points. The same direction of change can help in one environment and hurt in another. The experimenter made the flip. The population had no reversal detector.

This also explains why two questions about the turnaround can have different answers. In the original comparison the inertial teams arrived much closer to the source. They still beat plain VSR over the first ten return steps, 85.128% to 84.465%. The follow-up holds that starting position fixed and asks whether keeping the old velocity helps from there.

## When does it help?

The continuing variation scale matters. The [original search](experiment.py) reduces its angular step from 0.6 to 0.0006 radians. To keep searching, both methods stopped that reduction at the same floor well before movement started. We tried three floors. The middle one is the geometric midpoint of the original range. It gives a scale of about 1.09° per coordinate, multiplied by the proposed velocity.

| Source turn per generation | Inertial win rate | Plain win rate | Inertial minus plain, percentage points |
|---|---:|---:|---:|
| Stationary | 85.197% | 85.267% | −0.070 |
| 0.25° | 85.186% | 85.229% | −0.042 |
| 1° | 84.963% | 84.038% | +0.925 |
| 2° | 83.735% | 81.295% | +2.441 |

These rows use 4,096 shots and the middle scale. Relative to the stationary comparison, the change in advantage at 1° was +0.994 percentage points (0.962 to 1.027). At that speed, increasing the variation scale to **3.44°** gave 85.085% with inertia and **85.125% without**. Both beat the middle-scale inertial run. The evidence supports a benefit at particular combinations of speed, step size and feedback precision. It gives no general ranking of optimally tuned searches.

| Feedback at 1°, middle scale | Inertial win rate | Plain win rate | Difference in percentage points |
|---|---:|---:|---:|
| 32 shots | 81.578% | 80.302% | +1.276 |
| 4,096 shots | 84.963% | 84.038% | +0.925 |
| 262,144 shots | 85.295% | 85.229% | +0.066 |
| Exact expectation | 85.3463% | 85.3406% | +0.0057 |

With precise feedback both searches can do well here. The mechanism under study is the inheritance of a direction of variation across generations. This simulation makes no claim about physical inertia or quantum hardware.

## Checking the calculation

The source uses $(I\otimes R_y(\phi))|\Phi^+\rangle$. A measurement at angle $b$ on Bob’s rotated qubit has the same probabilities as a measurement at $b-\phi$ on the original qubit. The [simulator](turn.py) uses that identity. A [test](test_turn.py) directly rotates the state vector and compares the resulting probabilities. The local marginals remain fair.

The correlator at questions $x,y$ is $\cos(b_y-a_x-\phi)$. The [protocol](turn-protocol.md) groups the four signed terms into a single complex number $z$. This gives the score as a function of the hidden rotation.

$$
P(\mathrm{win}\mid\phi)=\frac12+\frac{|z|}{8}\cos(\arg z-\phi).
$$

So $\arg z$ gives the best fitting source angle, and $1/2+|z|/8$ gives the best score those settings can reach as the source turns. The learner sees neither. The [audit](audit_turn.py) checks the saved measures by replaying the settings, summing the four real correlations and comparing with direct Born probabilities at each step.

## Reproducing the runs

The [main data](turn-runs.csv) give one row per seed and condition. There are 25,600 rows for seeds 50000–50255. Each search begins with 24 teams. Six survive, 16 offspring vary and two teams are fresh. The velocity weight is 0.7 or zero throughout the run, including warm-up. Paired methods share the initial draws and question batches. Their populations can already differ by the time the source first moves.

The columns `win`, `fit` and `frozen` give the three mean expected probabilities across 180 steps. `error` and `lag` are in degrees. Lag is set to zero on a stationary source. `first` is the first test step, `outward` and `back` average each leg, and `after_turn` averages steps 91–100. The [follow-up data](turn-fork.csv) give the four branch means for seeds 51000–51255. Zero shots means exact expectation throughout.

Run from the repository root with Python and NumPy. The saved results used Python 3.12.3 and NumPy 2.5.5.

```
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_turn.py --retrain --workers 4
python3 -B four-beats/fork_turn.py --retrain
python3 -B four-beats/plot_turn.py
```

Omit `--retrain` to summarise the saved rows only. Use `python3 -B four-beats/turn.py --output four-beats/turn-replay.csv --workers 4` to write a new copy of the main runs. The [plot script](plot_turn.py) replays the primary comparison and checks its means against the saved data.

[Back to the four beats](../four-beats.md#can-they-follow-a-turn-they-cannot-see)
