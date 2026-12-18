# Two listeners and no conductor

**Alice and Bob sometimes learned a changing duet they could both predict.** In 56 of 512 runs with separate inertial VSR populations they sustained a cycle of at least three beats and forecast every reply correctly after learning stopped. Two pairs already managed that with their initial rules. Most learners found an easier way to be right. They settled on one pair of notes or a simple alternation.

[Listen to the first longer success](reciprocal.wav). In run 60002 Alice sings **3 3 0 0 1 1** while Bob sings **0 1 1 3 3 0**. The recording plays the cycle three times. I assigned pitches C, D, E and G and two different voices after the experiment. Alice is on the left and Bob on the right. The learners dealt only in four symbols.

![A six-beat example and the number of pairs passing each test with and without occasional exploratory replies.](reciprocal.svg)

## What each listener knows

The [turning pair](turn.md) used a moving source and one search for two players. Here we supply a common beat and four notes. Each player starts with a random note and 24 random reply tables. They have separate random streams, memories and selection decisions. All that passes between them is the note each actually plays. No conductor supplies a sequence, a preferred interval or a reward for keeping the music going.

We gave each listener an assumption of **reciprocity**. Alice uses the rule she currently favours to answer Bob and to anticipate how he would answer her. Bob makes the same assumption with his own rule. If the last notes were $a,b$, the next choices are

| Listener | Plays | Forecasts for the other |
|---|---|---|
| Alice | $A(b)$ | $A(a)$ |
| Bob | $B(a)$ | $B(b)$ |

Both commit before they hear the new notes. Alice can now check each of her 24 candidate forecasts against Bob’s actual reply. She ranks the candidates by correct predictions on her last 32 completed exchanges. Bob independently does the same. Each keeps six, varies 16 offspring and admits two fresh candidates. Inertial offspring inherit some of their parent’s direction of variation. Only each population’s leader sings in the main comparison. The [protocol](reciprocal-protocol.md) gives the search parameters, controls and tests.

This is a small version of Sense, Lift, Retain, Squeeze. Each listener hears one reply, considers many possible rules, retains the better predictors and makes one choice. Each has its own answer to the question *What happens when I sing this note?* The shared use of a rule for prediction and action is a design choice. We tested relaxing it below.

## What counts as knowing the duet?

During practice both forecasts were correct on the same beat **82.57%** of the time over the first 32 beats and **99.82%** over the last 32. These predictions were recorded before the replies arrived.

After 192 beats freeze the two leaders. Each still hears the other and answers. There are only 16 possible ordered pairs of notes. Once a pair repeats, the whole future repeats. We can therefore check every forecast, including any steps before the cycle begins.

| Eventual cycle | Pairs | Both predict every step from the freeze |
|---|---:|---:|
| One repeated pair | 346 | 342 |
| Two alternating pairs | 110 | 110 |
| Three beats | 3 | 3 |
| Four beats | 6 | 6 |
| Six beats | 47 | 47 |
| **Total** | **512** | **508** |

We chose the longer-cycle test before these runs. Both players must change notes, the cycle must last at least three beats, and both must predict every step. **56 pairs passed.** In 53 the two parts differed on at least one beat. In 43 both players had changed how they answered at least one note that occurs in the final cycle.

A six-beat cycle is possible even with four notes. In run 60002 both players settled on the table $0\mapsto3$, $1\mapsto0$, $2\mapsto0$, $3\mapsto1$. The notes 0, 3 and 1 form a three-step loop in this table. The two players also exchange roles as inputs on each beat. Applying the rule twice brings each voice back to following its own earlier note, advanced two places around the loop. Their ordered pair first returns after six beats. The six beats follow from the learned table and the starting pair.

## Can they agree on the music and disagree about the next note?

In run 60020 Alice’s table was **1 3 1 2** and Bob’s was **2 3 1 2**, in order of input 0 through 3. From the last pair $(2,1)$ they both predict this cycle perfectly.

| Beat | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Alice | 3 | 3 | 1 | 1 | 2 | 2 |
| Bob | 1 | 2 | 2 | 3 | 3 | 1 |

Neither player sang 0 during practice. Change just Alice’s last note from 2 to 0. She expects Bob to sing 1. He sings 2. Their views agree on every exchange they settled into, and their disagreement is visible as soon as we try the missing note.

Starting each pair of frozen rules from all 16 possible note pairs tests the entire table. For these reciprocal rules, both forecasts are correct from every starting pair exactly when $A=B$. For separate playing and prediction rules, each prediction table has to equal the other player’s playing table. A constant answer could also pass, so we check responsiveness separately.

| Frozen test across 512 runs | Leaders only in practice | Occasional exploratory replies in practice |
|---|---:|---:|
| Both correct after changing one last note, mean over six alternatives | 57.68% | 89.45% |
| Both correct, mean over all 16 starting pairs | 50.98% | 87.48% |
| Same test after swapping partners across runs | 10.96% | 10.93% |
| Both correct on all 16 | 95 | 382 |
| All 16 and both change their answer for some input | 94 | 374 |
| All 16 and a longer cycle from the actual ending | 28 | 44 |

For the swap we tried every Alice with every Bob from a different seed in the same condition. They got no time to relearn. The large drop suggests that the particular partner matters.

In the exploratory condition each player independently lets a fresh candidate sing on one beat in eight on average. The leader still forecasts. We supplied this extra variation during practice only. In 511 runs both players had sung all four notes, compared with 84 runs when only leaders sang. Forecasts during the last 32 beats were less reliable with exploration, at 79.90% jointly correct. Once the exploratory notes stopped, many more pairs could deal with a changed note. **Broader agreement and sustained motion are different outcomes.** Only 50 exploratory pairs passed the longer-cycle test.

## What did learning and inertia contribute?

All rows below use the same 512 openings without exploratory replies. The first test allows even a constant duet. The last column tests all starting pairs regardless of cycle length.

| Method | Perfect continuation | Perfect longer cycle | All 16 |
|---|---:|---:|---:|
| Inertial VSR | 508 | 56 | 95 |
| VSR without momentum | 504 | 55 | 100 |
| Retain six and draw 18 fresh challengers | 488 | 69 | 92 |
| Keep both initial rules | 86 | 2 | 1 |
| Most frequent reply in the last 32 exchanges | 494 | 78 | 188 |
| Inertial VSR with separate prediction and play tables | 468 | 40 | 3 |

Untrained pairs actually produced **more** longer cycles, 173 against 56. Only two predicted them perfectly. The effect of learning here is clearest in the combination of motion and successful prediction. On this measure inertial VSR gained 10.55 percentage points over fixed initial rules (paired 95% bootstrap interval 8.01 to 13.28). The difference from plain VSR was only +0.20 points (−2.15 to +2.54). Direct counting did better. There is no clear advantage for inherited momentum here.

As a follow-up, we repeated each opening with one player’s table fixed. Alice learning alone produced 47 longer successes, Bob learning alone 51. **39 of the 56** successes when both learned failed with either learner alone and with neither learning. Which starts worked depended on who could adapt. The aggregate pass counts give little reason to say that two learners are generally necessary.

With separate prediction and playing tables each candidate can change either table, but survives on forecast accuracy alone. That gives the playing table no separate objective. The drop from 95 to three on the all-16 test shows how much the reciprocity assumption can matter in this design.

## What can we take from this?

The two populations could acquire mutually reliable expectations about an activity they helped produce. They could also settle into a routine that never exposed their remaining disagreements. The test concerns predictions of replies in this small, deterministic family. It leaves open whether either learner could discover the reciprocal structure, decide when to experiment, or form an account of itself as a participant.

## Reproduction

The [search](reciprocal.py) used Python 3.12.3 and NumPy 2.5.5. The [6,144 records](reciprocal-runs.csv) hold the opening and all 192 played pairs, all 192 forecasts and the four final tables. Each hexadecimal digit in `played` and `predicted` codes $4a+b$ in Alice, Bob order. In `predicted` the first note is Bob’s forecast of Alice. Read the four-entry tables as strings to preserve leading zeros.

From the repository root run

```
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_reciprocal.py --retrain --one-sided --workers 4
python3 -B four-beats/plot_reciprocal.py
```

The [audit](audit_reciprocal.py) follows each frozen duet until repetition, checks changed notes, swaps partners, runs the one-learner follow-up and verifies each saved trajectory. Omit `--retrain` and `--one-sided` for the saved results alone. The [figure and sound script](plot_reciprocal.py) verifies the two files against the first longer success. To generate a fresh CSV use `python3 -B four-beats/reciprocal.py --output four-beats/reciprocal-replay.csv --workers 4`.

[Back to Inertial Idealism](../four-beats.md#can-two-listeners-learn-the-same-duet)
