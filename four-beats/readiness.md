# When does responsiveness become a liability?

Suppose one surprise in four lasts. Does it pay to act straight away?

**It matters when those surprises come.** With the same 25% chance each time, a listener that remembered only its last 48 bills did slightly worse than one that remembered every bill. With a quiet spell, a changeable spell and another quiet spell, the average chance was still 25%. Now the shorter memory beat both fixed choices and the longer memory.

![Readiness rose and fell with the chance of a lasting change when the listener used the last 48 bills. Keeping all bills made it slow to reverse course.](readiness.svg)

## What was the choice?

The [Four Beats listener](../four-beats.md#was-that-a-false-alarm) practises two familiar orders of the same cues. After 96 batches of A and 96 of B, the partner unexpectedly plays A once. Should we let the learned rule choose the next leader, or make the current leader stay for one more batch? After that one selection the usual rule takes over either way. Holding can change which teams breed, so its consequences can outlast the extra batch.

We gave both choices **exactly the same surprise**. Only then did the histories diverge. Either A lasted for the next 24 batches, or B resumed immediately. We scored each leader on unseen phrases before the next batch of feedback. We repeated the experiment after 72 batches of A and 120 of B. Each schedule used 384 fresh histories and the same four [frozen retention rules](retention.md).

## Was one in four right?

The [earlier results](false-alarm.md#did-it-pay-to-act-straight-away) suggested 24.3% and 26.2%. On fresh histories the answer was **22.2% and 24.7%**. One quarter was a useful approximation. It was above the entire 95% interval in the main run and inside the interval in the repeat.

| Letting the learned rule act, compared with holding once | 96 A, 96 B | 72 A, 120 B |
|---|---:|---:|
| Errors saved per 100 beats if A lasts | 8.53 | 8.21 |
| Extra errors per 100 beats if B resumes | 2.44 | 2.69 |
| Break-even over 24 tests | **22.2%** (20.8–23.7) | **24.7%** (23.2–26.2) |
| Break-even on the first test alone | 47.2% (46.5–47.9) | 49.3% (48.6–50.0) |

On the first test, backing the wrong rhythm costs about the same either way. Over 24 tests, waiting when A lasts costs about three times as much as reacting when B resumes. **How far ahead we count changes the answer.** Even at a fixed horizon the individual rules differed. Their 24-test crossings ranged from 18.6% to 31.2% in the main run and 22.0% to 32.3% in the repeat.

If a fraction $p$ of surprises last, the main run saves $8.53p - 2.44(1-p)$ errors per 100 beats on average. We can evaluate that comparison exactly for each mixture of the two recorded futures. Positive numbers favour acting straight away.

| Chance A lasts | Main saving (95% interval) | Repeat saving (95% interval) |
|---|---:|---:|
| 10% | −1.34 (−1.50 to −1.19) | −1.60 (−1.76 to −1.45) |
| 20% | −0.25 (−0.40 to −0.09) | −0.51 (−0.67 to −0.35) |
| 25% | +0.30 (+0.14 to +0.46) | +0.03 (−0.13 to +0.20) |
| 30% | +0.85 (+0.68 to +1.02) | +0.58 (+0.41 to +0.75) |
| 50% | +3.04 (+2.83 to +3.27) | +2.76 (+2.54 to +2.98) |

## Can the listener find out for itself?

The original rules have no memory across separate histories. We added a learner that makes just the choice above. Its **readiness** is how often it lets the learned rule act. That rule may itself keep the same leader.

Each surprise brings a fresh population. Only the new learner remembers previous choices and their costs. After it chooses, we give it one bill for the 24 batches actually played. A balanced batch has 64 opportunities to enter. Subtracting the leader’s net payoff in points from 64 counts missed entries plus interruptions. These bills come from practice. The unseen phrases remain strictly for evaluation.

The learner tries both actions and then chooses the one with the lower mean bill nine times out of ten, breaking ties fairly. One version remembers every bill. The other uses only the last 48 surprises, trying an action again if it has slipped out of memory. Neither sees the unused bill, the future, the odds, a change announcement or the calculated crossing.

For each steady chance of a lasting change we drew one future per history. Here is how often the listener let the learned rule act over the last 128 of 384 surprises.

| Chance A lasts | Main, all bills | Main, last 48 | Repeat, all bills | Repeat, last 48 |
|---|---:|---:|---:|---:|
| 5% | 13% | 23% | 11% | 19% |
| 10% | 17% | 29% | 14% | 25% |
| 20% | 44% | 47% | 36% | 41% |
| 25% | 61% | 56% | 53% | 51% |
| 30% | 73% | 65% | 68% | 60% |
| 40% | 86% | 77% | 84% | 75% |
| 50% | 89% | 84% | 89% | 83% |
| 65% | 90% | 89% | 90% | 88% |

When only one surprise in ten lasted, the listener with all bills in memory held the leader more than four times out of five. The choices changed gradually near break-even. Each fit was learning from its own experience of the costs. With steady odds, keeping all the bills gave lower mean test cost than keeping 48 at every equal-price rate tested in both samples.

## What if the mistakes have different prices?

We priced each error on a brief return at $f$ and each error on a lasting return at $d$. If acting saves $G$ on lasting returns and costs $L$ on brief ones, the crossing moves to $fL/(dG+fL)$. This weights all errors in each continuation. We did not try to identify individual mistakes caused by delay.

We also held the actual sequence of futures fixed at the 25% setting and changed the bills. The learner received the resulting total, which can indirectly reveal something about the outcome. The last two columns show readiness with all bills in memory over the last 128 surprises.

| Error prices | Main crossing | Repeat crossing | Main readiness | Repeat readiness |
|---|---:|---:|---:|---:|
| Double on false alarms | 36.4% | 39.6% | 26% | 20% |
| Equal | 22.2% | 24.7% | 61% | 53% |
| Double on lasting changes | 12.5% | 14.1% | 86% | 85% |

With the same sequence of surprises, a higher cost for false alarms made the learner more cautious. A higher cost for delay made it more willing to act.

## Can it change its mind twice?

We changed the chance of a lasting return every 128 surprises without telling the learner. The table gives readiness in the first and last 32 surprises of each new spell for the learner using the last 48 bills.

| Hidden sequence | Main, second spell | Main, third spell | Repeat, second spell | Repeat, third spell |
|---|---:|---:|---:|---:|
| 5% → 65% → 5% | 49% → 88% | 79% → 25% | 46% → 88% | 77% → 21% |
| 65% → 5% → 65% | 80% → 25% | 50% → 88% | 76% → 21% | 46% → 88% |

**It reversed in both directions.** Remembering everything could leave it stuck. After a 65% opening spell, that learner was still allowing the rule to act 85% of the time at the end of the quiet spell in the main run and 82% in the repeat.

Did those reversals pay? Here are errors per 100 unseen beats across the full 384 surprises, including exploration and the time taken to adjust. Lower is better.

| Schedule and chance A lasts | Always hold once | Always allow | All bills | Last 48 |
|---|---:|---:|---:|---:|
| Main, steady 25% | 8.50 | **8.19** | 8.26 | 8.28 |
| Main, 5% → 65% → 5% | 8.50 | 8.19 | 8.28 | **7.74** |
| Main, 65% → 5% → 65% | 9.42 | **6.94** | 7.25 | 7.15 |
| Repeat, steady 25% | 7.19 | 7.17 | **7.14** | 7.15 |
| Repeat, 5% → 65% → 5% | 7.20 | 7.15 | 7.12 | **6.54** |
| Repeat, 65% → 5% → 65% | 8.44 | **6.24** | 6.52 | 6.36 |

The first two rows have the same expected proportion of lasting changes. Only in the second does the recent past tell us much about the next surprise. Against always allowing the rule to act, recent memory saved **0.45 errors per 100 beats** in that sequence and **0.61** in the repeat.

The reverse sequence averaged 45% lasting changes. A breakdown of the main run shows why following the shifts still lost to always allowing. Recent memory cost 0.66 errors per 100 beats in the first spell, saved 1.05 in the quiet spell and cost 1.02 in the last. The saving in the middle could not cover both costs. The net penalty was **0.21** per 100 beats, **0.12** in the repeat.

## What did we supply?

We supplied the moment to reconsider, the two possible actions, the billing period, the rate of exploration and the length of memory. The learner discovered which action had been cheaper from its own feedback. It never had to estimate a probability or recognise which kind of environment it was in. The contrast between steady and changing odds leaves a further question. **Can it learn when to shorten its own memory?**

In the [follow-up on memory](memory-span.md), we let several histories predict the cost of the same choice. The listener learned to consult a shorter history after a change and to look further back again when conditions settled.

## Check the work

We fixed the [protocol](readiness-protocol.md) before the fresh histories. The [archive](readiness.csv) has 12,288 records covering 768 histories, four fits, two choices and two futures. Each records practice errors out of 3,072 beats, first-test errors out of 8,192 and total test errors out of 196,608. The same unseen panel is used throughout a history. The intervals resample paired histories 20,000 times after averaging the four fits within each history. They describe these fitted rules.

The [audit](audit_readiness.py) also runs 512 random orderings per schedule. Each history appears once per ordering. Fits share the order and the realised future while keeping separate memories. The same random draws pair the comparisons. These averages describe replays of the two samples. The replays add no independent histories. The breakdown by spell is descriptive.

From the repository root with Python and NumPy (tested with 3.12.3 and 2.5.5), run

~~~sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_readiness.py
python3 -B four-beats/plot_readiness.py
~~~

To [regenerate the histories](readiness.py) and compare with the archive, use a fresh path.

~~~sh
out=$(mktemp -d)
python3 -B four-beats/readiness.py --output "$out/readiness.csv"
cmp "$out/readiness.csv" four-beats/readiness.csv
~~~

[Back to Four Beats](../four-beats.md#was-that-a-false-alarm)
