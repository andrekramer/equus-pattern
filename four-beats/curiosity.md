# Can a missing note come to matter?

**The listeners learned to experiment more when mistakes could cost them later. They sometimes used the answers to improve their predictions. We found no consistent preference for the missing note itself.**

In the [earlier duet](explore.md) we rewarded accuracy separately on each of four notes. This time **every correct prediction earned one point**. No bonus for a new note, no penalty for leaving one out, no test of all four notes in the reward. Both players could spend practice predicting the same exchange over and over.

## A question Bob had reason to ask

At practice beat 72 of one duet Bob had just predicted Alice correctly. His last 32 completed prompts included fifteen 2s, sixteen 3s, one 1 and no 0. His leader suggested 2. A fresh candidate offered 0. He took the 0. Alice answered 3 on beat 73.

After practice Bob’s rule for predicting Alice’s answers to 0, 1, 2 and 3 was **3 3 3 2**. Now hide only Alice’s answer on beat 73 and rerun his learning with the same played notes, starting population and variations. His rule becomes **0 3 3 2**.

In the recorded performance Bob meant to sing 3 on beat 22. The key slipped onto 0. Alice sang 3 on beat 23. The reply he heard in practice now made a difference. With that reply available he predicted **348 of 384** notes correctly. The reconstructed rule got **334** right on the very same performance.

![The example on the left shows the cost of hiding Alice’s answer. The eight searches on the right vary widely in how often the learners chose the missing note.](curiosity.svg)

This example was selected after the runs to illustrate the effect (fit 113000, start 130001). Bob had sung 0 earlier in the duet. It had dropped out of his recent experience. Hiding an answer is a test of what his forecast used. If we had actually let the changed rule play, the subsequent music could have changed too.

## What did we supply?

Alice and Bob keep the [two private Equus loops](reciprocal.md). On each practice beat they predict the other’s reply and choose their own note before either hears the result. Each uses inertial variation, selection and retention to update 24 candidate reply tables from the last 32 completed exchanges.

A second population on each side learns a rule for deciding whether to change a proposed reply. This time the player can compare the leader’s note with one fresh alternative before choosing. It can use how often each has featured in its recent prompts, whether it just made a mistake, whether the leader would repeat the current note, and its recent number of changes. We supply the comparison and access to familiarity. We leave the sign and strength of each influence to selection. The other player’s response is hidden until both commit.

Practice lasts 96 beats. We then freeze both leading tables and turn off exploration. The performers continue listening and responding from wherever they got to. In one training environment the instruments are reliable. In the other, each note independently has a 10% chance of sounding one step higher, with 3 wrapping to 0. That can make an unexpected note the prompt for the next exchange. The disturbance never consults the players’ histories. It supplies a possible consequence of a narrow repertoire.

We fit eight pairs of decision rules in each environment. Each player is selected on its own correct predictions across practice and performance together. The outer rules are learned across duets and fixed for new starts. Each inner population learns anew. The [protocol](curiosity-protocol.md) records the design, followed by the change of performance length we made after seeing the first results.

## Did the later gain pay for practice?

Each row gives mean **individual** prediction accuracy, averaged across the two players and 512 new starts. The performance in these tables always has slips, including when testing rules trained on reliable instruments. The combined score counts each beat once. The final column is a separate check after practice with no slips. Would both players correctly predict the next replies from **all 16** possible starting pairs? Neither search sees that check.

### First experiment with 96 performance beats

| Practice decisions | Practice | Performance | Combined | All 16 |
|---|---:|---:|---:|---:|
| Never experiment | 95.33% | 81.84% | 88.59% | 19.14% |
| Learned for reliable instruments | 95.22% | 81.89% | 88.55% | 18.90% |
| Learned with slips | 91.94% | 84.91% | 88.42% | 35.47% |
| Same number of changes at random | 92.04% | 85.00% | 88.52% | 38.04% |
| Old one-in-eight requests | 82.15% | 86.79% | 84.47% | 65.04% |

Training with slips raised the average number of changes per player from 0.13 to 2.15 during practice. Against never experimenting the gain in performance was 3.07 percentage points. Across the whole duet it was −0.16 points (descriptive paired 95% interval −1.14 to +0.67).

### Follow-up with 384 performance beats

We asked whether the result would change if the players had longer to live with their representation. We kept 96 practice beats, the same fit seeds, one point per correct prediction and the same 10% chance of a slip on each performance note. We retrained and tested on a fresh 512 starts.

| Practice decisions | Practice | Performance | Combined | All 16 |
|---|---:|---:|---:|---:|
| Never experiment | 95.46% | 81.78% | 84.52% | 16.60% |
| Learned for reliable instruments | 93.51% | 81.41% | 83.83% | 17.90% |
| Learned with slips | 84.02% | 86.84% | **86.28%** | **62.28%** |
| Same number of changes at random | 84.29% | 86.47% | 86.03% | 56.96% |
| Old one-in-eight requests | 82.77% | 87.85% | 86.83% | 68.16% |

Players trained with slips made **7.97 changes per player** during practice, against 1.26 with reliable training. The gain over never experimenting was **+1.76 points** overall (+0.92 to +2.63). All eight fits gained. If the instrument was actually reliable at test, the learned exploration cost points. The combined scores were 95.98% with the slip-trained rules and 98.78% without changes.

The same-count control keeps each player’s actual number of changed notes in that duet and redistributes them randomly. It has retrospective knowledge of that number. The learned advantage was +0.25 points overall (−0.46 to +0.86) and +5.32 points on the all-16 test (+0.19 to +10.50). The old one-in-eight rule made 9.16 changes per player and scored slightly better overall. Requiring the two players to respond differently to at least two inputs still left 61.30% passing all 16 with the slip-trained rules.

On the longer follow-up’s test starts we also compared both generations of slip-trained rules under the same test conditions. With 96 performance beats the longer-trained rules lost 2.56 points against the original rules. With 384 they gained 0.43 points (−0.67 to +1.91). The longer-trained players explored more. The evidence that retraining itself improved their total score over the original learned rules is weak.

## Did the listeners seek out a gap?

A note is locally untried if none of the last 32 completed prompts used it. We distinguish accepting an unfamiliar alternative, choosing that note over other possible changes, and using the reply.

1. **When offered a locally untried alternative to a familiar note**, the short slip-trained players took it 2,812 times in 275,159 opportunities (1.02%). In the long follow-up they took it 8,524 times in 157,150 opportunities (5.42%), against 0.46% with reliable training. Of the 8,524 choices, 4,712 concerned a note with no completed observation anywhere in that practice duet. In 7,907 cases the previous prediction was correct.
2. **Exchange the two familiarity readings**, holding the rest of each decision fixed. Acceptance fell from 5.42% to 2.13% in the long experiment. In the short one it rose from 1.02% to 13.19%. This comparison can put a rule in a situation rarely seen during training. Rerunning the entire long duet with these inputs exchanged reduced agreement on all 16 from 62.28% to 31.88% and roughly halved the number of changes.
3. **With just one note missing, which alternative did they choose?** In a follow-up check, take all actual departures from a familiar note when exactly three different notes had been used as recent prompts. A uniformly random change reaches the missing one a third of the time. The learners reached it on 1,380 of 3,882 changes (35.55%) in the short experiment and 5,564 of 17,735 (31.37%) in the long one. The long fits ranged from 15.69% to 69.39%. The pooled difference from one third was −1.96 points (−12.93 to +20.66). Frequent changers contribute more to that pooled fraction.
4. **Keep every change at the same beat** but draw a different note uniformly from the three alternatives to the current leader. In this further control, the long experiment gave 85.57% combined accuracy and 54.59% agreement on all 16. Using the learned choices gained 0.71 points overall (+0.03 to +1.39). Particular choices can help without a general preference for the least familiar note.

## Were those answers useful?

For each departure from a familiar note to a locally untried one, hide the partner’s answer on the following beat when replaying the listener’s practice. The final practice note has no answer until performance, so there were 8,468 answers to hide in the long experiment. Compare hiding the same number of answers at random in each 16-beat block, separately for each player. The replies stay in their original time slots. We score reconstructed forecasts on the actual performance. Neither changes the transcript.

| Information available during replay | 96 performance beats | 384 performance beats |
|---|---:|---:|
| Every answer | 84.91% | 86.84% |
| Equal number of random answers hidden | 84.83% | 86.73% |
| Answers to the gap questions hidden | 84.53% | 86.43% |

Removing those particular answers cost about **0.30 percentage points more** than removing random answers in both experiments. The paired intervals were +0.15 to +0.45 and +0.10 to +0.48 points. This is a small average effect across all duets, including those with no such question.

**A listener can benefit from the answer to a question without having a general preference for asking that kind of question.** These experiments give some evidence for useful information seeking under future risk. We provided a limited memory, a choice of replies and a period during which gaps could no longer be repaired. We have yet to establish a dependable preference for missing information, let alone intrinsic curiosity.

## Reproduction

The [training code](curiosity.py) uses 16 rounds of 12 duets per decision rule and 32 further duets for selection. The [evaluation](evaluate_curiosity.py) uses matched starts and slips across policies. All estimates pair the same test starts and the same eight fit seeds across training conditions within a given horizon. The [audit](audit_curiosity.py) resamples the fit pairs and the common starts independently 10,000 times, preserving comparisons within each sample. Intervals are descriptive. With eight fits, variation across searches matters.

The [first rules](curiosity-rules.json) and [long rules](curiosity-long-rules.json) include every fit. The [first data](curiosity-runs.csv) and [long data](curiosity-long-runs.csv) each contain 25,600 test duets including controls. Each row preserves both four-digit tables as strings, private counts, and a digest of notes, forecasts scored as right or wrong, decisions and scenarios. The columns for removed answers apply to the trained rules. The [additional analysis](target_curiosity.py) checks note choice at a fixed schedule. The [illustration](plot_curiosity.py) verifies Bob’s example.

From the repository root with Python and NumPy (here 3.12.3 and 2.5.5), run

```
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_curiosity.py --cross --workers 4
python3 -B four-beats/target_curiosity.py --workers 4
python3 -B four-beats/plot_curiosity.py --workers 4
```

To refit every rule and regenerate each test trajectory for comparison with the saved files, run

```
python3 -B four-beats/curiosity.py --workers 4
python3 -B four-beats/curiosity.py --long --workers 4
python3 -B four-beats/evaluate_curiosity.py --workers 4
python3 -B four-beats/evaluate_curiosity.py --long --workers 4
```

[Back to Inertial Idealism](../four-beats.md#can-a-missing-note-come-to-matter)
