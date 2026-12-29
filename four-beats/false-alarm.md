# Was that a false alarm?

**One more batch of 32 phrases usually settled it.** We gave the listener one surprise and made two identical copies. In one duet the old rhythm had come back to stay. In the other it lasted just that one batch. After the first feedback that differed, both copies favoured the right rhythm in **255 of 256 pairs**. With a different practice schedule and fresh seeds, the figure was **253 of 256**.

![The learned rule does well immediately if A lasts. If B resumes, accuracy rises from 49% to 91% after one batch. Holding the previous leader reverses that trade-off.](false-alarm.svg)

## What did the listener know?

A nod invites an entry and a wink asks the listener to wait. The partner uses the four cues in order **A** (1 2 3 4) or **B** (3 4 1 2). Each active team gets one total payoff per batch. We kept the four [learned retention rules](retention.md) fixed. Each ran on the same 64 fresh seeds, giving 256 pairs per schedule.

~~~text
                                   ┌─ A for 24 batches   lasting return
96 batches A → 96 B → one A → copy ┤
                                   └─ B for 24 batches   false alarm
~~~

At **0** both copies have heard the surprise. They must make the same choices. On each held-out phrase the orders agree on two beats and disagree on two. With equally likely futures, even a perfect listener can get at most two plus half of the other two right, or **75%** on average. The learned rule got 70.95%.

At **1** each copy has heard one more batch. We tested both on the same 2,048 unseen phrases before giving any more feedback. We counted a success only if one copy matched A more often than B and the other matched B more often than A, each in the right duet. Ties failed. This measures what they played. We never asked either listener to name the rhythm.

| How often did both copies favour the right order? | Main | Repeat |
|---|---:|---:|
| Before the first differing feedback | 0/256 | 0/256 |
| After one batch | 255/256 | 253/256 |
| After one, two **and** three batches | 253/256 | 249/256 |
| After one batch if we held the old leader once | 238/256 | 241/256 |

## How well did they play?

The surprise brought an inactive team straight back to lead in 238 of 256 main runs. What if we had kept the B leader for just one more batch? We forced that choice once, still recording its payoff, and let the usual rule take over again. The intervention also changes who can breed and who gets retained. We supplied its timing.

| Main run, correct choices | At 0 | At 1 | Mean over 24 tests | No 90% streak |
|---|---:|---:|---:|---:|
| A lasts, learned | 92.76% | 94.69% | 96.36% | 1/256 |
| A lasts, hold once | 46.94% | 73.31% | 88.10% | 20/256 |
| B resumes, learned | 49.15% | 90.57% | 90.66% | 71/256 |
| B resumes, hold once | 92.79% | 92.74% | 93.31% | 68/256 |
| B throughout, no surprise | 92.60% | 92.78% | 93.34% | 71/256 |

**Recognising the rhythm was easier than playing it well.** We looked for three consecutive tests at 90% or better. With learned selection, at least half started such a streak at 0 when A lasted and by 1 when B resumed. Holding the leader changed those times to 8 and 0. In the repeat the corresponding times were 0 and 1 versus 7 and 0.

A follow-up check found that 65 of the 71 listeners missing the streak after a false alarm also missed it with uninterrupted B. The overlap was 59 of 62 in the repeat. Some teams already struggled with B. Without any interruption, inactive teams took over only 3 times in 6,144 selections in the main run and never in the repeat.

## Did it pay to act straight away?

With both futures weighted equally, the learned rule avoided **5,515 errors per 196,608 test choices** on average over 24 tests (paired 95% interval 4,532 to 6,452). The [protocol](false-alarm-protocol.md) called for a repeat if this interval excluded zero. We changed practice to 72 batches of A and 120 of B. The saving was **4,852 errors** (3,859 to 5,827).

| Learned minus hold, percentage points | Main | Repeat |
|---|---:|---:|
| A lasts, all 24 tests | +8.27 | +7.64 |
| B resumes, all 24 tests | −2.66 | −2.71 |
| Equal mixture, all 24 tests | **+2.81** (2.31 to 3.28) | **+2.47** (1.96 to 2.96) |
| Equal mixture, first test alone | +1.09 | +2.02 |
| Equal mixture, remaining 23 tests | +2.88 | +2.49 |

The cost of a false alarm persisted after the first correction. Over the remaining 23 tests the learned rule still trailed holding by 0.87 points on B (repeat 0.93), while it led by 6.63 on A (repeat 5.90). How often the old rhythm really returns matters. We tested two familiar orders, with no way to tell the futures apart before the first new feedback.

Both methods had 24 places. An inactive team cost an opportunity to try a new one. In the main run, learned and hold evaluated 18.06 and 21.89 active teams per batch when A lasted, and 22.57 and 19.07 when B resumed. There was no extra archive. The intervals resample 64 paired seeds after averaging the four fits within each seed. They describe uncertainty for these fixed rules.

## How often must the change last?

We [tested the break-even prediction](readiness.md) on fresh histories, changed the relative prices of the two mistakes and let a listener revise its readiness from the costs of its own choices.

## Reproduce the comparison

The [main](false-alarm.csv) and [repeat](false-alarm-repeat.csv) files record the seed, fit, method, future and number of continuation batches already heard. Each row gives the leader's correct choices under both orders out of 8,192, whether it was just promoted from inactivity, and the idle places going into the next batch. The same held-out panel is reused within a seed. The [audit](audit_false_alarm.py) prints per-fit contrasts, paired intervals, streaks, promotions and all 24 scores.

From the repository root, with Python and NumPy (tested on 3.12.3 and 2.5.5), run

~~~sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_false_alarm.py
python3 -B four-beats/audit_false_alarm.py --schedule repeat
python3 -B four-beats/plot_false_alarm.py
~~~

To [rerun the trials](false_alarm.py) without overwriting the archive, use fresh output paths. Both comparisons reproduced exactly on the original numerical stack.

~~~sh
out=$(mktemp -d)
python3 -B four-beats/false_alarm.py --output "$out/main.csv"
python3 -B four-beats/false_alarm.py --schedule repeat --output "$out/repeat.csv"
cmp "$out/main.csv" four-beats/false-alarm.csv
cmp "$out/repeat.csv" four-beats/false-alarm-repeat.csv
~~~

[Back to Four Beats](../four-beats.md#was-that-a-false-alarm)
