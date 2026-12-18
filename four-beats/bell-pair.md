# Can Alice and Bob find the measurement angles?

**They can get very close to [Tsirelson’s bound](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/entanglement-in-action/chsh-game) from random settings.** With 262,144 simulated games per team score, 120 of 256 inertial VSR runs finished within 0.01 percentage points of the bound. With exact expected feedback from the simulator, all 256 did. Even the furthest of those teams finished less than 0.00000145 percentage points below the bound.

We supplied a fresh simulated Bell pair for each game and let the players measure in the X–Z plane. Four angles were free. During play Alice knew only her question and Bob knew only his. The [live bit from the previous experiment](chsh.md) was gone. Between batches a **single population selected the two players together**, using just their team score.

## What did they discover?

Take the first seed, 40000. Here are the settings in Bloch degrees, in the order Alice’s two questions followed by Bob’s two.

| Settings | A0 | A1 | B0 | B1 |
|---|---:|---:|---:|---:|
| Exact feedback, as learned | −103.134° | 166.867° | −148.123° | −58.138° |
| Same team, aligned for display | 0° | 89.998° | 44.988° | −44.996° |
| 262,144 shots, aligned for display | 0° | 91.116° | 44.147° | −42.647° |
| One optimum, for comparison | 0° | 90° | 45° | −45° |

A common turn or reflection leaves this Bell pair’s correlations in this plane unchanged. **After training** we subtract A0, wrap to a single turn and reflect all four settings if needed to put A1 on the positive side. No angle was pinned during the search. Alice’s two directions end up nearly perpendicular. Bob’s directions nearly bisect the right angles they form.

![Four angle diagrams showing the spread of the learned directions narrowing with more precise feedback. The median largest error falls from 18.180 degrees to 0.010 degrees.](bell-pair.svg)

## How close is close?

Each shot is one CHSH game. Alice and Bob receive independent fair bits $x,y$ and win if their answers agree, except when $x=y=1$, when they must differ. In the sampled runs the referee reports the fraction won. In the exact control the referee reports the expected win probability directly.

We froze the leader chosen in generation 96 of every run. The following are **expected win rates** calculated from the frozen settings over all four question pairs. No extra selection takes place. A near hit means a win probability within $10^{-4}$ of the optimum, or 0.01 percentage points. The angle error is the median over runs of the largest absolute deviation of the four aligned angles from the reference above.

| Feedback per team per generation | Mean win rate | Mean CHSH $S$ | Near hits | Angle error |
|---|---:|---:|---:|---:|
| 32 shots | 84.25316% | 2.740253 | 0/256 | 18.180° |
| 4,096 shots | 85.26039% | 2.820831 | 7/256 | 5.162° |
| 262,144 shots | 85.34271% | 2.827417 | 120/256 | 1.917° |
| Exact expectation | 85.35533871% | 2.828427097 | 256/256 | 0.010° |
| Theoretical limit | 85.35533906% | 2.828427125 | — | 0° |

A good score can hide quite loose angles. With only 32 shots, every final inertial leader scored **above** the quantum limit on its last batch. None was within 0.01 percentage points of it on exact evaluation. Selecting the highest noisy score among 24 teams favours lucky batches. The bound applies to the expectation.

## What made the difference?

**Change the source.** Freeze the exact-feedback leaders and replace the Bell pair by an equal mixture of $|00\rangle$ and $|11\rangle$. Keep their original angles in the source’s frame. The mean falls from **85.35534% to 67.67766%**. Train fresh inertial populations on the mixture with exact feedback and all 256 recover the classical ceiling of 75% within the same tolerance. In both simulations each player on their own sees a fair bit at every setting.

**Change the search.** Here are the mean expected win rates at the same evaluation budget. Parentheses count near hits out of 256.

| Feedback | Inertial VSR | VSR without momentum | Retain six, draw 18 fresh |
|---|---:|---:|---:|
| 32 shots | 84.25316% (0) | 84.59096% (0) | 80.81875% (0) |
| 4,096 shots | 85.26039% (7) | 85.29426% (27) | 84.72262% (0) |
| 262,144 shots | 85.34271% (120) | 85.34671% (175) | 84.91523% (0) |
| Exact expectation | 85.35533871% (256) | 85.35533853% (256) | 84.92523648% (0) |

Varying retained teams helped refine the settings. **Inherited momentum gave no practical advantage here.** With sampled scores, removing it improved the mean at each budget. At 262,144 shots the gain was 0.0040 percentage points, with a paired 95% bootstrap interval of 0.0025 to 0.0056 across seeds. With exact feedback the two searches finished within 0.0000002 percentage points of one another.

The experiment tests whether a population can tune four local measurements given a particular source and measurement family. The simulator supplies the quantum correlations. This is a numerical search result, with no physical Bell test or guarantee of convergence.

## Why those angles?

The [referee](bell_pair.py) starts with $|\Phi^+\rangle=(|00\rangle+|11\rangle)/\sqrt{2}$. At Bloch angle $\theta$ the observable is $\cos\theta\,Z+\sin\theta\,X$. The two measurement rows are $(c,s)$ and $(-s,c)$ with $c=\cos(\theta/2)$ and $s=\sin(\theta/2)$. For each answer pair let $u,v$ be the overlaps of the two local rows together with $|00\rangle$ and $|11\rangle$ respectively. The Bell probability is $(u+v)^2/2$. The mixture gives $(u^2+v^2)/2$.

The [independent audit](audit_bell_pair.py) uses the correlators $E_{xy}=\cos(a_x-b_y)$ for the Bell pair and $E_{xy}=\cos a_x\cos b_y$ for the mixture. Writing $\mathbf a_x,\mathbf b_y$ for the unit directions in the plane gives the following check for the Bell pair.

$$
\begin{aligned}
S &= E_{00}+E_{01}+E_{10}-E_{11} \\
  &= \mathbf a_0\cdot(\mathbf b_0+\mathbf b_1)
    +\mathbf a_1\cdot(\mathbf b_0-\mathbf b_1)\\
  &\leq \|\mathbf b_0+\mathbf b_1\|+\|\mathbf b_0-\mathbf b_1\|
  \leq 2\sqrt{2}.
\end{aligned}
$$

The two squared lengths in the last line add to four. The sum of the lengths is largest when they are equal, so Bob’s two directions are perpendicular. Alice can then align with their sum and difference. This gives $P(\mathrm{win})=1/2+S/8=(2+\sqrt{2})/4$. For these ideal settings, dephasing keeps just the Z contribution, giving $S=\sqrt{2}$ and $P(\mathrm{win})\approx 67.67767\%$. That explains the drop when we froze the settings.

## Reproduction

* The [search](bell_pair.py) draws all four angles independently and uniformly from $[-\pi,\pi)$. It reuses [the duet’s variation rule](experiment.py) with 24 teams, six retained, 16 varied and two fresh. The velocity weight is 0.7 for inertial VSR and zero for plain VSR. The step scale shrinks geometrically from 0.6 to 0.0006 radians over 95 updates. The random control replaces all 18 proposals with fresh teams. Earlier slots win ties.
* Each generation re-scores everyone. In sampled runs each team faces the same fresh counts of the four question pairs. Independent binomial win counts per team and question pair simulate the total wins without storing individual shots. At the largest budget a run costs $24\times96\times262144=603{,}979{,}776$ simulated games. Exact feedback is an idealised simulator benchmark.
* We used seeds 0 and 1 for development and 40000–40255 for the comparison. Within a budget the searches share starting teams and questions. Search, questions and measurement draws use separate random streams. The paired bootstrap resamples seeds 10,000 times.
* The [3,328 runs](bell-runs.csv) include the final four angles in radians, final training feedback and expected win probabilities for the leaders at generations 1, 8, 24, 48 and 96. Zero shots denotes exact feedback. The [tests](test_bell_pair.py) include an independent two-qubit density matrix calculation, local marginals, symmetry and frozen settings under dephasing.

From the repository root with Python and NumPy (run here with 3.12.3 and 2.5.5), the following commands check the tests, repeat all searches against the saved rows and verify the [angle chart](plot_bell_pair.py).

```
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_bell_pair.py --retrain
python3 -B four-beats/plot_bell_pair.py
```

To generate a separate results file, run `python3 -B four-beats/bell_pair.py --output four-beats/bell-replay.csv`. Add `--seed 40000` for just the first seed.

[Back to the four beats](../four-beats.md#can-they-find-the-measurement-angles)
