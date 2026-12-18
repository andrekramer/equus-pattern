# Can disagreement tell Alice and Bob what to ask?

**It gave them a clue to where they might be wrong. We found no reliable gain from using it to choose their questions.** The two results come from different tests. A surprising answer can have little bearing on the rest of the duet.

## Four equally familiar notes

Before beat 52 of one practice duet Alice had received eight replies to each of the four notes in her last 32 exchanges. She had just predicted Bob correctly. Her usual reply was 2. A fresh table suggested 0.

What would Bob sing if she tried 0? Ten of Alice’s tables predicted 2 and twelve predicted 3. On another question, what would Bob sing in reply to 3, all 22 agreed. Alice had no access to the four familiarity counts.

She tried 0. Exchanging only the two disagreement readings in her decision would have kept her at 2. Bob answered 2 on beat 53. Alice’s leader was among the ten who got it right.

![Alice’s equally familiar notes led to different predictions. Across the replays, the leader made more mistakes on the most disputed questions.](disagreement.svg)

Replay that one decision four ways. Alice got 426 of 480 forecasts right by trying 0, 427 by trying 1, 427 by staying with 2 and 426 by trying 3. Hiding just Bob’s answer while replaying her learning left her performance score unchanged. This [verified example](plot_disagreement.py) was selected after the runs (fit 154000, start 170035).

## What did we let them see?

In the [previous experiment](curiosity.md) the decision to try a different note could use the recent frequency of two notes. Here we removed both readings. In their place we supplied one comparison derived from the predictions already in each private population.

For a possible note, take two different tables from the listener’s own population. How often do they predict different answers to that note? We count the disagreeing pairs among the 231 possible pairs of 22 tables. We leave out the two random newcomers, including the one proposing the alternative. After the opening, the voters are six retained tables and sixteen descendants. They are related and can inherit the same mistakes.

The player sees this fraction for the usual note and for the fresh proposal. It can also use whether it just made a mistake, whether the usual note would repeat the current note and how often it has recently changed its mind. It gets no count of how often any note has occurred. As before, the inner population learns by scoring its forecasts on the last 32 completed exchanges. This memory can influence the votes indirectly. We supplied the measure of disagreement. The players learned whether to act on it and in which direction.

Alice and Bob each have their own outer population of decision rules, learned by inertial variation, selection and retention across duets. Both forecast and sing before hearing the other’s choice. Each earns **one point per correct advance forecast**. There is no bonus for disagreement, exploration or covering the four notes.

We kept the longer task. After 96 beats of practice we fix the two leading tables and stop exploration. In the next 384 beats each instrument independently has a 10% chance of sounding one note higher around the circle. The sounded notes become the next prompts. We also train and test with reliable instruments to check the effect of that risk.

## What did they learn?

The [protocol](disagreement-protocol.md) specifies 16 paired searches per condition. We kept every fit and tested on 512 new starts with paired draws. In the scrambled condition the four real disagreement readings are randomly reassigned to pitches each beat, separately for each player, during training and testing. In the blind condition both readings are zero. Each condition learns its own rules from scratch.

| Practice rule | Changes per player | Practice | Performance with slips | Combined | All 16 |
|---|---:|---:|---:|---:|---:|
| Own disagreement | 7.04 | 85.19% | 86.17% | 85.97% | 51.49% |
| Scrambled disagreement | 7.32 | 84.86% | 86.60% | 86.25% | 56.69% |
| Blind | 5.31 | 86.97% | 85.96% | 86.16% | 50.11% |
| Own disagreement, trained without slips | 0.21 | 94.50% | 81.47% | 84.08% | 20.59% |
| Never change | 0 | 94.73% | 81.04% | 83.78% | 19.53% |
| Previous one-in-eight requests | 9.04 | 82.94% | 87.71% | 86.75% | 66.99% |

Combined accuracy counts all 480 forecasts once per player. The last column asks whether both leaders predict each other correctly from **every one of the 16 possible starting pairs** without slips. This diagnostic never enters selection. Excluding constant tables gives 50.84% for own disagreement.

Training with the risk of future errors again encouraged experimentation. With true disagreement they gained 2.19 percentage points over never changing (descriptive 95% interval +1.30 to +3.09). With reliable instruments at test the same players scored 96.33% against 98.36% for never changing. The advantage with slips over scrambled readings was −0.28 points (−1.13 to +0.55) and over blind training −0.19 (−0.64 to +0.26).

### Did the votes affect the choice?

Exchanging the readings on the very same offers changed 73,306 of 1,180,514 decisions where the two pitches differed. Rerunning whole duets with the readings exchanged gave 85.98% combined accuracy. Some searches favoured disagreement, others avoided it, and one pair never departed from the usual note.

Across 115,341 departures, the disagreement on the chosen note averaged **0.02 percentage points below** the mean of the three possible departures (−3.46 to +3.58). For the 5,968 decisions where the three alternatives had equal recent exposure, the difference was +0.50 points (−0.55 to +1.28). Only the auditor counted prior exposures.

Keeping each player’s entire schedule of changes and randomising which alternative they sang gave 85.02% combined accuracy, a loss of 0.96 points (+0.57 to +1.36). Randomising both times and notes while preserving the number of changes gave 85.61%, a loss of 0.36 points (−0.04 to +0.78). A schedule recorded in one duet can fit poorly once the tune changes. To test individual questions we need to let the next decision change too.

## Was that particular question worth asking?

We [replayed every departure](fork_disagreement.py) for which an answer could still arrive during practice. We omitted 932 departures on the last beat. In each of the remaining **114,409 decisions**, keep the entire past and the partner’s simultaneous action fixed. Substitute each of the two other departures and the usual reply in turn. From the next beat both players can respond and learn freely with the same external random draws.

| Question about the player who changed notes | Mean difference in correct forecasts | Descriptive 95% interval |
|---|---:|---:|
| Chosen note compared with the two other departures, over 480 beats | +0.017 | −1.192 to +1.135 |
| Chosen note compared with staying, over 480 beats | −0.158 | −1.437 to +0.936 |
| Cost of hiding the chosen answer, over 384 performance beats | +0.937 | +0.646 to +1.382 |
| Extra cost compared with hiding the other answers on their own branches | −0.146 | −0.453 to +0.163 |

For the last two comparisons, replay learning with just the partner’s reply on the following beat hidden from the questioner. Score the reconstructed table on that branch’s **unchanged** performance transcript. A positive cost means that hearing the answer helped the listener predict later notes. These effects of removing individual answers cannot be added together.

The players used some of the information they brought about. Other questions would have supplied useful information too.

### Where might I be wrong?

After seeing the main results we [recovered each leader’s predictions](surprise_disagreement.py) just before the decision. For each possible departure, compare that prediction with the answer the partner actually gave on that branch. This tests the belief at the moment of asking. The player may update again before the answer arrives.

The leader was wrong **32.04%** of the time on the most disputed question and **27.14%** on the least disputed one (difference +4.90 points, +3.45 to +6.86). Choosing uniformly among the three gave 29.14% and the players’ own choices gave 28.83%. Ties share credit. These comparisons apply to moments when the players already chose to change.

Retrospectively picking the most disputed question instead of averaging the three gained only 0.11 correct forecasts over the duet (−0.15 to +0.39). Hiding its answer cost 0.07 more correct forecasts in performance (−0.08 to +0.24). **Disagreement helped locate potential mistakes. The evidence that these were the mistakes worth spending a question on was weak.**

## Follow-up with three choices

We added this test after the initial results. Freeze the learned blind rules for **when** to depart. Whenever one would change notes, let a second learned rule rank **all three** alternatives by disagreement. The rule can favour high, low or intermediate disagreement. It has no count input. We made 16 fresh searches, then tested on 512 further starts. The rule for when to change stays fixed. Its decisions can still change as the duet unfolds.

| Choice after deciding to change | Changes per player | Combined | All 16 |
|---|---:|---:|---:|
| Learned ranking | 5.57 | 85.95% | 46.18% |
| Same rules, three readings randomly permuted | 5.20 | 86.24% | 48.79% |
| Reverse the ranking | 5.60 | 85.72% | 43.40% |
| Original blind rule taking the fresh proposal | 5.21 | 86.31% | 49.24% |

Compared with permuting the readings, the learned ranking scored −0.29 points (−0.61 to +0.01) and passed the all-16 test 2.61 points less often (−5.18 to −0.23). The selected note’s disagreement exceeded the mean of the three alternatives by 2.00 points (−3.12 to +7.65), or 1.61 points (−0.37 to +3.61) when exposure was equal. There was no dependable advantage from this extra choice.

A possible next question for Equus is whether the listener can learn which disagreements are **likely to change a prediction it will need again**. A dispute among descendants of the same few tables can arise from variation alone. A partner can also change its reply. This experiment leaves open what a useful measure of curiosity would have to remember.

## Reproduction

The [decision rules](disagreement-rules.json), [matched duets](disagreement-runs.csv), [individual decisions](disagreement-forks.csv), [ranking rules](disagreement-ranking.json) and [ranking tests](disagreement-ranking.csv) are saved. The main file has 58,368 test duets including controls. The follow-up has 32,768. In the decisions file side 0 is Alice, side 1 Bob, and beats start at 1. Columns beginning with `d_` count disagreeing pairs out of 231. A score is the questioner’s own number correct. A loss is the original performance score less the score with the single reply hidden.

The [audit](audit_disagreement.py) reports every fit’s decision count. Fork estimates weight each decision equally. Whole-duet comparisons average the two players and give each fit equal weight. Descriptive intervals resample the 16 fit pairs and the 512 shared starts independently 10,000 times, keeping both players and all their decisions together. They do not account for choosing follow-up analyses after the initial results.

From the repository root with Python and NumPy (tested with 3.12.3 and 2.5.5), run

```
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_disagreement.py
python3 -B four-beats/plot_disagreement.py --workers 4
```

The chart check includes the comparison of pre-choice errors. To retrain the rules and verify every saved test and fork, run

```
python3 -B four-beats/disagreement.py --workers 4
python3 -B four-beats/evaluate_disagreement.py --workers 4
python3 -B four-beats/fork_disagreement.py --workers 4
python3 -B four-beats/rank_disagreement.py --workers 4
python3 -B four-beats/evaluate_ranking.py --workers 4
```

[Back to Inertial Idealism](../four-beats.md#can-i-hear-a-disagreement-in-my-own-population)
