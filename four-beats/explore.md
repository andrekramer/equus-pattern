# When should a listener experiment?

**Alice and Bob learned when to try a fresh reply, given a reason to care about all four notes.** In 14 of 16 independently trained pairs of rules, their timing produced broader agreement than shuffling exactly the same number of requests. The comparison with the old one-in-eight rule was closer. Rewarding only accuracy on the music they actually played led to almost no exploration.

## What does a listener get credit for?

Take the [duet without a conductor](reciprocal.md). Each listener still has its own population of 24 reply tables. Its leader predicts how the other player will reply to its last note. Normally that leader also answers the partner’s last note. Before committing, the listener can give the singing part to a fresh candidate instead. It must decide **before seeing the candidate’s note**. The leader still predicts.

Each player now has a second population of 24 rules for making that decision. Across many practice duets, inertial VSR selects the rules separately for Alice and Bob. A rule can use recent mistakes, which of its own notes have gone untried, the frequency of its proposed note, whether that would repeat its current note, and how often it has recently experimented. We give it no clock, exploration rate or quota. No player sees the other’s rule, decision or reward.

We trained the two players under two incentives.

* **Count every beat equally.** What fraction of the partner’s replies did I predict correctly?
* **Count every note equally.** When I sang 0, what fraction of your answers did I predict? Ask the same for 1, 2 and 3. Average the four answers. Give zero credit for a note I never tried.

Both scores use only replies the player actually heard. The second deliberately rewards breadth. The players learned the timing rule across practice duets. In a new duet its weights stayed fixed while its decision changed with local experience. The two inner populations kept learning for 192 beats.

Then we turned off learning and exploration. From each of the **16 possible pairs of previous notes**, would both forecasts be right? A pair must pass every case. With the reciprocal reply tables, that is equivalent to agreement on all four entries. The test is never used to choose a rule. It describes the final convention, including any notes already heard in practice.

## First comparison

We made four independent searches for each incentive. Each pair of rules faced the same 512 new starts. Percentages average over rule pairs. The first numeric column counts requests per player. The next two count beats and duets respectively.

| How a fresh reply is chosen | Requested | Both forecasts right in practice | Duets passing all 16 |
|---|---:|---:|---:|
| Never | 0% | 96.52% | 15.63% |
| Learned, every beat counts equally | 0.12% | 96.35% | 17.72% |
| One in sixteen at random | 6.24% | 84.05% | 74.22% |
| One in eight at random | 12.47% | 75.03% | 75.20% |
| One in four at random | 24.89% | 58.51% | 72.66% |
| Learned, every note counts equally | 17.96% | 68.99% | 73.34% |
| Same request counts, randomly timed | 17.96% | 67.42% | 70.61% |
| Both schedules borrowed from another duet | 17.96% | 67.69% | 53.86% |
| Initial unselected rules | 44.85% | 30.32% | 22.51% |

In two of the four searches scored by beats, neither player ever asked for a fresh reply on the test duets. Only 17.09% of the duets across all four searches included all four prompts from each player. The players could become very good at predicting the situations they kept producing.

With equal weight per note, both players tried all four notes in 99.61% of duets. Shuffling one player’s requests independently of the other’s within each duet gave a first estimate of **+2.73 percentage points** for learned timing (paired 95% bootstrap interval −0.15 to +5.66). Against the old one-in-eight rule the estimate was **−1.86 points** (−5.91 to +2.25). The first comparison by itself gave little reason to prefer the learned timing.

Borrowing both request schedules together from a different duet keeps their alignment with each other and their distribution over the 192 beats. The drop to 53.86% suggests that matching the schedule to the particular interaction mattered. This control also changes the number of requests in a particular duet.

## Does it repeat?

The four gains over shuffling ranged from −13.09 to +15.63 points. After seeing that spread we repeated the equal-note search twelve more times with unchanged settings and a fresh panel of 512 test starts. We kept every fit.

![Four original searches and twelve additional searches. In fourteen, both players predicted correctly from all sixteen starts more often with learned timing than when their requests were shuffled.](explore.svg)

| Duets passing all 16 | First four searches | Twelve further searches | All 16 searches |
|---|---:|---:|---:|
| Learned timing, equal weight per note | 73.34% | 81.56% | **79.50%** |
| Same request counts, randomly timed | 70.61% | 68.80% | 69.25% |
| One in eight at random | 75.20% | 74.80% | 74.90% |

Across all 16 searches, learned timing beat shuffling in **14** and the one-in-eight rule in **13**. The mean gains were +10.25 and +4.60 percentage points respectively. Resampling the 16 searches gives descriptive 95% intervals of +4.02 to +15.80 and −0.82 to +9.39 points. The latter includes zero. These intervals condition on the two panels of test duets. The same random baseline on a panel is reused across fits. The columns average searches with equal weight, including the two that lost to shuffling. The follow-up tested only the equal-note incentive.

There is a cost. Across the 16 searches the players asked for a fresh reply on **21.96%** of turns. Sometimes the candidate sang the same note as the leader. Actual changes occurred on 16.47% of turns both with learned timing and after shuffling. The old one-in-eight rule changed 9.38%. During practice both forecasts were right on 63.42% of beats with learned timing and 74.89% with the old rule. The clearest benefit was relative to spending the same number of requests at random.

## When did they take the risk?

Take the first equal-note search and its first test duet (fit 70000, seed 80000). On beat 35 Alice’s leader would sing 2. That note already accounted for 17 of her last 32 completed prompts. None of those prompts was 1. She let a fresh candidate sing 3. She tried again on beat 36. Her prediction of Bob’s reply on beat 36 was wrong. On beat 37 she went back to her leader.

One pattern across the searches surprised me. **30 of the 32 players gave a negative weight to having just made a mistake.** Holding the other inputs fixed, a miss made the rule less inclined to experiment or left its yes or no decision unchanged. A miss did not always mean a pause. Other inputs changed too. In the first four searches, players actually asked on 24.19% of turns after misses and 16.18% after correct forecasts. In the repeat those rates were 15.78% and 25.24%. The coefficient and the observed frequency answer different questions.

## What else survived?

A pair could in principle pass all 16 with identical constant tables. Requiring both tables to respond differently to at least two inputs left 79.28% of duets passing with learned timing, close to the original 79.50%. But only **12.37%** of duets both passed all 16 and sustained a cycle of at least three beats with both voices changing from their actual ending. The corresponding figure was 10.64% for the old rule. Knowing how to respond more broadly is different from sustaining a longer tune.

No prescribed exploration rate was necessary in this model. We supplied the reciprocal structure, a fresh candidate, local features and, crucially, an incentive to learn about the less familiar notes. Whether a listener could discover why that breadth matters remains open.

## Checks and reproduction

The [protocol](explore-protocol.md) specifies the first experiment. The [search](explore.py) uses 16 rounds of 12 practice duets per rule and 32 additional practice duets for selection. Players meet different opposing rules by random permutation. Weights carry across duets. Notes, tables and memories start afresh. The [held-out evaluation](evaluate_explore.py) uses seeds 80000–80511. The [repeat](repeat_explore.py) uses fit seeds 81000–92000 in steps of 1000 and test seeds 100000–100511. In total the original scalar listeners replayed 29,696 test duets.

The [first rules](explore-rules.json) and [repeat rules](explore-repeat.json) include the unselected controls and both sets of coefficients. The [first results](explore-runs.csv) and [repeat results](explore-repeat.csv) store four-entry final tables, the ending pair, numbers of jointly correct forecasts over all 192 and the last 32 exchanges, four-note coverage on both sides, changed notes per player, and two request schedules (hex, most significant bit first). Read the notes and masks as strings. A truncated SHA-256 digest checks every played note and advance forecast on replay.

From the repository root with Python and NumPy (here 3.12.3 and 2.5.5), run

```
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_explore.py --habits --workers 4
python3 -B four-beats/plot_explore.py
```

The [audit](audit_explore.py) checks the controls, enumerates all 16 cases, follows every frozen duet to repetition and resamples paired starts. The [figure](plot_explore.py) includes every equal-note fit. To check the searches and replay both sets of test duets with the [original listeners](verify_explore.py), run

```
python3 -B four-beats/explore.py --workers 4
python3 -B four-beats/repeat_explore.py --workers 4
python3 -B four-beats/verify_explore.py --workers 4
python3 -B four-beats/verify_explore.py --repeat --workers 4
```

[Back to Inertial Idealism](../four-beats.md#when-is-it-worth-trying-a-fresh-reply)
