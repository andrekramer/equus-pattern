# What will an answer be worth?

Alice and Bob learned a little about **which answers would help their later predictions**. A preference for seeking those answers did not reliably emerge from scoring the duet. This follows the [disagreement experiment](disagreement.md) and its distinction between where a listener might be wrong and which mistake is worth putting right.

## Hearing an answer twice

Let Alice sing a different note on beat 35. Bob answers on beat 36. When the duet is over, Alice replays her learning with just Bob’s reply on 36 hidden. That slot stays empty. Every other note and all the random variations stay the same. She uses the resulting table to predict the original recorded performance. Bob does the same with his own questions.

We measure three different effects for each question.

* **Benefit** counts the extra correct forecasts during the 384 performance beats when the listener had heard the answer. A negative number means the listener would have done better without it.
* **Movement** counts the performance forecasts that changed in either direction.
* **Relief** counts how many fewer pairs of tables disagree about this note immediately after learning from the reply, compared with skipping it. As before, 22 voters give 231 pairs. A negative value means greater disagreement.

This supplies a way of assigning credit to one answer after the event. A player making a choice has no access to these eventual outcomes. The replay measures the effect on a fixed recording. To see the effect of asking a different question we have to let the music change as well.

## What could they learn before asking?

We kept the [previously learned timing rules](disagreement-rules.json) from the blind condition of the first search. On a change each listener had three alternatives to the usual note. During collection each chose uniformly. The two private populations of 24 reply tables learned by inertial variation, selection and retention from the last 32 completed exchanges. After 96 practice beats we froze their leaders. Each performance note independently had a 10% chance of sounding one step higher around the circle.

On 1,024 training starts with 16 timing pairs, Alice collected 103,554 questions and Bob 67,135. They learned from answers to questions they had actually asked. Each fitted three small linear predictors with ridge regularisation, pooling its own experience across the timing pairs. Inputs included disagreement, dissent from the leader, the structure of the player’s own reply table, relationships between the candidate and current notes, the previous error and recent changes. No note frequencies, partner tables or future answers were supplied. We fixed those predictors before learning whether to act on them.

We provided the replay, the measures and the features. The [protocol](answer-value-protocol.md) gives the design and the subsequent repeat. The [predictor code](answer_value.py) lists the features. The timing rule decides **when** to depart. This experiment asks **which** alternative to choose.

## Could they identify a useful answer?

On 512 new starts we took every change during uniform practice that could still get an answer. We excluded 335 changes on beat 96. For each of the remaining **84,860 decisions**, try all three alternatives from the same history. Keep the partner’s simultaneous action fixed. Then let both players continue learning and responding with the same external draws. Measure each answer on its own resulting recording.

The table gives mean extra correct forecasts attributable to hearing the answer. Uniform is the mean of all three paths at that decision. The repeat used fresh training and test duets and the same timing rules.

| How the question was selected | First 84,860 decisions | Repeat 83,558 decisions |
|---|---:|---:|
| Uniform alternative | 0.851 | 0.963 |
| Highest estimated benefit | **1.118** | **1.231** |
| Most forecasts expected to change | 1.160 | 1.251 |
| Greatest expected reduction in disagreement | 1.018 | 1.150 |
| Most current disagreement | 0.999 | 1.107 |

Selecting the highest estimated benefit gained **0.266** correct forecasts per answer over uniform choice (descriptive 95% interval +0.073 to +0.496). In the repeat it gained **0.268** (+0.062 to +0.503). In the first panel Alice went from 0.751 to 0.972 and Bob from 1.013 to 1.353. These are effects of individual omissions. They cannot be added to estimate a whole duet.

Most answers made no net difference to the performance score. Even among the highest ranked questions in the first panel, the answer helped in 4.94% of cases, hurt in 2.36% and left the score unchanged in 92.71%. The benefit model reduced mean squared prediction error only 0.23% against each side’s constant training mean. Movement was easier to predict (1.18% reduction), and relief easier again (18.89%). The advantage of estimating helpful change over estimating any change was unclear in both panels.

### How much came from disagreement?

After the first results we [repeated the ranking test](repeat_value.py) with fresh data and removed groups of inputs. A model using only the three disagreement measures and their interactions gave 1.132 extra correct forecasts per answer. One without population disagreement gave 1.107. The full model gave 1.231. Its gain over removing disagreement was +0.124 (−0.070 to +0.350). The repeat supports a small ability to rank useful answers. It leaves the particular contribution of internal tension uncertain.

## Would they learn to seek those answers?

We ran a separate search for each listener, with 16 paired fits. Each player could favour or avoid high estimates, with a strength that could change with its circumstances. Zero strength gives uniform choice. Both players used inertial variation, selection and retention. Their sole reward was one point per correct forecast over practice and performance. No points were given for information, experimentation or resolving tension.

In these tests the players used each rule throughout. Earlier choices could change later opportunities. The same 512 new starts were used for each comparison. The last column checks whether both leaders predict one another from all 16 possible starting pairs without slips. It never enters selection.

| Choice rule | Changes per player | Practice | Performance | Combined | All 16 |
|---|---:|---:|---:|---:|---:|
| Learned preference | 5.27 | 87.14% | 85.98% | 86.21% | 48.72% |
| Same preference, shuffled estimates | 5.24 | 87.16% | 85.94% | 86.19% | 47.90% |
| Uniform alternative | 5.20 | 87.25% | 86.01% | 86.26% | 48.11% |
| Always highest estimated benefit | 5.77 | 86.11% | 85.80% | 85.86% | 50.59% |
| Always most predicted change | 5.78 | 86.15% | 85.67% | 85.77% | 48.38% |
| Always most predicted relief | 5.34 | 87.08% | 85.63% | 85.92% | 45.19% |
| Always most disputed | 5.61 | 86.82% | 85.65% | 85.88% | 45.11% |

The learned preference gained 0.027 percentage points over shuffling the estimates (−0.283 to +0.330). On the individual uniform histories it picked the estimated best 42.4% of the time (32.0% to 55.6%, with one third for uniform choice). Its answers gained 0.070 extra correct forecasts over the three-path mean (−0.119 to +0.295). There is no clear evidence here of a dependable learned preference for useful questions.

Always taking the highest estimate improved the all-16 check by 2.48 points over uniform choice, but cost 0.40 points overall (−0.79 to −0.05). Even at a single decision, its advantage on the whole 480-beat score was just 0.058 correct forecasts (−0.224 to +0.374). An answer can be valuable for predicting the music that follows it while another question leads to music that is easier to predict.

## Verification and scope

The [audit](audit_value.py) resamples fit pairs and common starts independently 10,000 times. It keeps both players and all decisions in a duet together. Decision comparisons weight each question equally. Live comparisons weight each timing pair and each start equally. One timing pair never changed notes. Intervals are descriptive and conditional on the fitted predictors. The repeat rechecks the ranking result only. This is evidence about a small duet with supplied replay and timing, leaving the emergence of curiosity open.

The saved files contain the [private predictors](answer-value-model.json), [learned preferences](answer-value-rules.json), [57,344 live duets](answer-value-runs.csv), [individual replays](answer-value-forks.csv) and [repeat by fit and start](answer-value-repeat.json). In the replay file, side 0 is Alice and side 1 Bob. Beats start at 1. Alternatives 1, 2 and 3 are offsets from the usual note modulo four. Predictions are stored to six decimals. The score for the actual uniform choice is checked against the live file.

From the repository root, use Python and NumPy to check the tests and summarise the saved results.

```
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_value.py
python3 -B four-beats/repeat_value.py --report
```

To retrain and verify the saved files, run

```
python3 -B four-beats/answer_value.py --workers 4
python3 -B four-beats/ask_value.py --workers 4
python3 -B four-beats/evaluate_value.py --workers 4
python3 -B four-beats/fork_value.py --workers 4
python3 -B four-beats/repeat_value.py --workers 4
```

[Back to Inertial Idealism](../four-beats.md#what-difference-will-your-answer-make)
