# Can a population recover when both hands are stuck?

**Yes, if it has kept a different response.** Start certain of red. Give a selector two fixed hands and ask it to wait for two contrary cues before switching. With two red hands it pays 55.26 extra nats over 12 decisions after a lasting change. Replace the second red hand with a certain blue one. The same selector now pays 7.07. Neither hand ever moves.

## The test

On a steady run the optimal red probability stays at 0.99. On a switch it drops to 0.01. A sensor independently reports the favoured colour correctly 90% of the time. At each tick the learner sees one cue and chooses a red probability $k$. Only the scorer sees the optimum $q$.

Each decision costs $D_{\rm KL}(k\Vert q)$ nats above the optimum in the [one-step problem](forgetting-one-bit.md#one-decision). We add these costs over 12 decisions. The [protocol](escape-protocol.md) fixes the rules. We weighted all 4,096 cue strings by their probabilities. The figures are expectations up to rounding.

| Starting red probability | Rule | Steady cost | Switch cost | False alarm | Wait | Blue at end of switch |
|---:|:---|---:|---:|---:|---:|---:|
| 0.99 | Original hand | 0.10 | 13.64 | 0.25% | 3.59 | 99.67% |
| 0.99 | Softened gain | 0.17 | 12.05 | 0.58% | 2.59 | 99.69% |
| 0.99 | Running average | 2.05 | 11.49 | 2.56% | 2.45 | 99.25% |
| 0.99 | Emit one bit | 0.14 | 17.35 | 0.25% | 3.59 | 99.67% |
| 0.99 | Latch the bit | 0.12 | 55.26 | 0% | 12 | 0% |
| 0.99 | Duplicate red | 0.00 | 54.04 | 0% | 12 | 0% |
| 0.99 | Latest cue | 5.53 | 5.51 | 71.76% | 0.11 | 90.00% |
| 0.99 | Confirm | 0.99 | 6.92 | 9.70% | 1.35 | 97.91% |
| 1 | Original hand, either bit rule or duplicate red | 0.12 | 55.26 | 0% | 12 | 0% |
| 1 | Softened gain | 0.13 | 17.10 | 0.17% | 3.79 | 99.53% |
| 1 | Running average | 2.06 | 11.63 | 2.56% | 2.45 | 99.25% |
| 1 | Latest cue | 5.63 | 5.63 | 71.76% | 0.11 | 90.00% |
| 1 | Confirm | 1.11 | 7.07 | 9.70% | 1.35 | 97.91% |

A **false alarm** means favouring blue at least once on steady red. **Wait** counts decisions before the first blue majority after a switch, capped at 12. Acting on blue straight away gives zero wait. An early response can be reversed, so the last column checks the final decision separately.

## What changed?

**The detector.** From 0.99, four consecutive blue cues take the original hand through red probabilities 0.961, 0.856, 0.571 and 0.215. Passing a single bit to the next layer gives red, red, red, blue. Replacing the detector's own state with its first red answer freezes it forever. From 1 the [original gain is already zero](../lean/Equus/GeometricAllowance.lean). Softening the gain lets that hand favour blue on the fourth consecutive blue cue.

**The selection.** On two blue cues the confirmation rule uses hand 0 and then hand 1. It does this even if both hands say red. Across switch runs it uses hand 1 an average of 10.488 times. Let $N_1$ count those uses. Changing just the second hand from $p_0$ to zero saves exactly

$$
N_1\big[D_{\rm KL}(p_0\Vert q)-D_{\rm KL}(0\Vert q)\big]
$$

on that cue string, since selection depends only on the cues. From certainty on a switch, each use saves $\log 99$ nats. This accounts for the entire 48.19-nat saving. The experiment supplies the alternative in advance. In the [follow-up](discovery.md), both hands start red and the population has to find and keep the alternative.

## Should we wait for confirmation?

On steady red the latest-cue rule raises an alarm with probability $1-0.9^{12}$. Confirmation needs a consecutive blue pair. The probability $s_n$ of avoiding that pair satisfies $s_0=s_1=1$ and $s_n=0.9s_{n-1}+0.09s_{n-2}$, by ending in red or red then blue. This gives $1-s_{12}=9.70\%$.

Now start certain of red and condition both regimes on **the same first blue cue**. The other 11 readings are still noisy.

| Expected total cost given blue first | Steady red | Lasting switch |
|---|---:|---:|
| Follow the latest cue | 9.770 | 5.175 |
| Wait for confirmation | 1.975 | 6.570 |

If the first blue is isolated and all 11 later cues are red, only the latest-cue rule ever favours blue. With 12 blue cues it favours blue immediately and confirmation follows one tick later.

Let $r$ be the chance of a lasting switch **given that first blue**. Waiting saves $7.795(1-r)-1.395r$ nats on average. Between these two rules, waiting costs less when $r$ is below **84.8%**. This crossover depends on the sensor. It is 99.3% at 75% accuracy and 70.0% at 95% accuracy. The test supplies no base rate of switches.

The two comparisons isolate the effect of keeping a different hand and the effect of asking for a second cue. The single hand and running average use less storage and have untuned rates. Ranking those algorithms at matched steady error remains open. These are repeated control decisions with new observations. The [bound for splitting one observation](bayesian-evidence.md#how-fast-do-smaller-turns-approach-bayes) assumes a matching target at every turn. A single Bayesian move from 0.99 to 0.01 would require $\ell=-2\log 99$, outside even the unrestricted sine range. Here each cue supplies a fresh direction, with no claim of Bayesian agreement.

## Reproduce

From the repository root with Python 3.9 or later, run

~~~sh
python3 -B -m unittest discover -s four-equations
python3 -B four-equations/escape.py | diff - four-equations/escape.csv
python3 -B four-equations/escape.py --trace BBRR
~~~

The [program](escape.py) sums over prefixes shared by complete cue strings. In the [results](escape.csv), `first=any` uses the ordinary sensor distribution and `first=B` conditions on blue first. `any_blue` and `last_blue` are probabilities. `moves` counts changes to the stored hand or average, `switches` counts changes of index and `other_uses` counts decisions by hand 1. The trace shows those events tick by tick. The [tests](test_escape.py) check the weights against complete short strings, the cost identity and the full-horizon alarm probabilities.
