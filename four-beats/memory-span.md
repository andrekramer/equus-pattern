# How far back should the listener look?

**The listener learned to shorten its view of the past and to lengthen it again.** Before the chance of a lasting change rose from 5% to 65%, it used a short history about 18% of the time. That rose to 71% and fell back to 18% as the new conditions persisted. In a fresh repeat the figures were 18%, 79% and 18%.

Something different happened when the listener had encountered the high rate before. **For a while it favoured the longest history of all.**

![On a first rise from 5% to 65%, the listener favours short histories and later the last 144 choices. On a return to 65% the entire history briefly becomes most popular.](memory-span.svg)

## How could it tell?

In the [readiness experiment](readiness.md) the partner unexpectedly plays a familiar rhythm. Should the listener let its learned rule choose the next leader or keep the incumbent for one more batch? It gets one bill for the choice it makes, the number of mistakes in the next 24 practice batches. Each surprise brings a fresh population. The listener carries its experience of those choices from one population to the next.

This time we let it consult the last **16, 48, 144 or all** of its previous choices. Each history keeps the mean bill for each action. Here is how one choice works.

1. Consult the history that predicted the last 48 bills most accurately, measured by squared error. Give ties to the longer history.
2. As before, try a missing action first. Otherwise favour the cheaper action nine times out of ten. Break ties fairly.
3. Before the result arrives, have all four histories predict the bill for the action chosen. If a history has never seen that action, use its overall mean, initially zero.
4. Receive one bill. Score all four forecasts against it and add the same observation to all four histories.

This lets the listener compare forecasts even though it never sees what the other action would have cost. It gets no warning of a change, no odds and no scores from the unseen test phrases.

We supplied the four lengths and the 48-bill period for judging forecasts. The listener learned **which history to consult**. It kept the longer summaries available even while using the shortest one. The experiment leaves open how to recover useful experience after actually discarding it.

## Did the same listener make both moves?

Each run had 672 surprises. At a hidden time between 192 and 256 surprises we changed the chance that the old rhythm would last, or left it alone. We matched the two versions exactly up to the first feedback that could differ. Later we either returned to the original chance or continued unchanged.

The table shows how often the listener used a short history (16 or 48 choices). We measured the last 32 choices before the first hidden boundary, choices 33–64 afterwards and the last 32 of the second spell. Even the shortest second spell lasted 160 choices.

| Chance of a lasting change | Main, before → after → late | Repeat, before → after → late |
|---|---:|---:|
| 5% → 65% | 18% → **71%** → 18% | 18% → **79%** → 18% |
| Steady 5% | 18% → 15% → 13% | 18% → 15% → 13% |
| 65% → 5% | 18% → **82%** → 18% | 17% → **72%** → 19% |
| Steady 65% | 18% → 15% → 14% | 17% → 15% → 13% |

We also required the same listener to choose long, then short, then long again on a strict majority of choices in each of the three periods. **53%** did so after a rise and **63%** after a fall (repeat 59% and 54%). With steady odds, only 8–10% did. By the end of the second spell, the most popular length was 144. The listener could look further back while drawing mainly on experience since the change.

## What happens when familiar odds return?

Suppose the chance of a lasting change rises from 5% to 65% for the first time. In choices 33–64 after the rise the listener consulted its entire history only 12% of the time (repeat 8%). Give it a previous spell at 65% and it consulted its entire history **65%** of the time (repeat 59%). The two rises also occurred at different ages. The comparison alone cannot establish that the listener recognised a return.

Here is a further check we devised **after seeing the results**. When the listener chose its entire history, we removed just the first spell from the two action means and asked what it would have done on that choice. We kept the chosen length, previous actions, bills and exploration draw unchanged. We never fed the alternative choice back.

| After the second possible change | Choices changed by omitting the first spell, main / repeat | Errors saved by keeping it per 100 unseen beats, main / repeat |
|---|---:|---:|
| 65% → 5% → 65% | 41.3% / 41.1% | +1.83 / +1.72 |
| 65% → 5% → 5% | 12.6% / 11.1% | −0.25 / −0.24 |
| 5% → 65% → 5% | 1.9% / 8.5% | +0.04 / +0.19 |
| 5% → 65% → 65% | 0.02% / 0.37% | approximately zero / −0.01 |

Both columns count **all** choices 33–64 after the second boundary, including those unaffected. Earlier experience of frequent lasting changes helped when those conditions came back. The same experience could hurt if the quiet spell continued. The effect was much smaller for a return to 5%.

## Did choosing the length pay?

We exchanged entire sequences of memory lengths between listeners. Each recipient still used its own bills and made its own choices. Across the experiment every length was used just as often at each step. This tests whether the timing suited the listener’s own experience.

We also ran each fixed length on its own feedback. Here are errors per 100 unseen beats over all 672 surprises, including exploration. We weighted the two steady environments, two single changes and two returns equally.

| History consulted | Main | Repeat |
|---|---:|---:|
| All | 7.4054 | 6.7606 |
| Last 144 | 7.1481 | 6.4932 |
| Last 48 | **7.0686** | **6.4116** |
| Last 16 | 7.2464 | 6.5990 |
| Another listener’s timing | 7.1795 | 6.5225 |
| Own timing | 7.0913 | 6.4337 |

**Timing mattered, and a simple fixed rule still won.** Choosing when to look back saved 0.088 and 0.089 errors per 100 beats against exchanged timing. It cost 0.023 and 0.022 compared with always using 48. Both comparisons went the same way for each of the four fitted rules in both samples. Individual replays varied. The middle 80% of paired savings against exchanged timing ran from −0.0015 to +0.1685 in the main run and +0.0110 to +0.1615 in the repeat.

With steady odds the full history did best. In all four environments with a change, 48 did best among the fixed lengths. Which environments we count, and how often, matters to that overall ranking.

There is another distinction here. On the adaptive listener’s actual choices, **144** predicted the bills best on average. Yet **48** made the fewest mistakes when each length controlled its own choices. A forecast can miss the size of a bill and still get the ordering of the two actions right. Could the listener learn which history helps it choose, even when it cannot see the bill for the action it passed up?

In the [follow-up on judging advice](decision-credit.md), all four histories saw the same choices and bills. With enough practice the listener learnt to favour the history that led to fewer mistakes on fresh listeners, even when another predicted the bills more accurately.

## Check the work

We tried the idea on the earlier readiness records and fixed the [protocol](memory-span-protocol.md) before generating [1,344 fresh histories](memory-span.csv). The main sample used 96 practice batches of A and 96 of B, the repeat 72 of A and 120 of B. Each sample has 672 histories, four frozen fits, two choices and two continuations. Every record includes the practice bill and held-out error counts.

The [audit](audit_memory_span.py) replays each sample in 384 random orders without replacement. It pairs futures, action draws and hidden change times across comparisons. Each fit has its own memory. The spread above describes these paired randomisations after averaging the six cases and four fits. Replaying a sample adds no independent histories. L and H in the output mean 5% and 65% respectively.

From the repository root with Python and NumPy (tested on 3.12.3 and 2.5.5), run

~~~sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_memory_span.py
python3 -B four-beats/plot_memory_span.py
~~~

To [regenerate the histories](memory_span.py) and compare them with the archive, use a fresh path.

~~~sh
out=$(mktemp -d)
python3 -B four-beats/memory_span.py --output "$out/memory-span.csv"
cmp "$out/memory-span.csv" four-beats/memory-span.csv
~~~

[Back to Four Beats](../four-beats.md#how-far-back-should-the-listener-look)
