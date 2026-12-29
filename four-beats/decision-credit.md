# Which history helps the listener choose?

**The listener could learn to trust the better advice even when the other history gave a better forecast.** It took practice. After 96 practice lives, scoring decisions picked the last 48 choices in 97.4% of cases and 99.0% on a repeat. Scoring forecasts picked 144 every time. On fresh listeners the first method saved about **0.8 mistakes per 1,000 unseen beats**.

There was a limit. When the listener had to judge its advisers afresh from just the last 48 bills during play, the forecast score did better.

![After repeated practice the decision score increasingly picks 48 and the forecast score picks 144. The decision score saves 0.79 mistakes per thousand beats after practice and costs 0.33 when updated during play.](decision-credit.svg)

## How can I judge a choice I passed up?

The partner suddenly plays an old rhythm. Do I let the [learned rule](false-alarm.md) choose the next leader, or hold the incumbent for one more batch? Afterwards I get one bill for the mistakes made over the next 24 practice batches.

Suppose two advisers both favour holding. One thinks it will cost me 60 mistakes. The other expects 100. If I hold and pay 65, I have learnt something about their forecasts. If they gave the same advice with the same confidence, I have learnt nothing about **which one to follow**.

In the [previous experiment](memory-span.md), the best forecaster saw one listener’s choices while each fixed history made choices of its own. This time we gave all four histories the same actions and bills. Each could look back 16, 48, 144 or all previous choices. Each gave a probability of letting the rule act, usually 90% or 10% depending on which action had been cheaper. During practice we averaged those probabilities and drew one action.

* The **forecast score** asks how close each history came to predicting the bill for that action. It adds the squared error.
* The **decision score** asks how each history’s advice would change the expected bill. A bill below the previous average favours advisers who gave the chosen action more weight. One above the average counts against them. Rarely tried actions get extra weight because we see their consequences less often.

Both scores use the same single bill. Lower is better. Neither sees a change announcement, the odds of the rhythm lasting, the other action’s bill or the test results.

### Why the decision score works

Let $q$ be an adviser’s probability of allowing the rule to act and $p$ the probability the listener uses. Let $Y$ be the bill and $b$ the mean of earlier bills in this life, initially zero. Add

$$
\begin{cases}
(q-p)(Y-b)/p & \text{if the listener allowed the rule},\\
-(q-p)(Y-b)/(1-p) & \text{if it held}.
\end{cases}
$$

For the calculation alone, call the two possible bills $A$ and $H$. Averaging over the listener’s draw gives

$$
p\frac{(q-p)(A-b)}{p} - (1-p)\frac{(q-p)(H-b)}{1-p}
= (q-p)(A-H).
$$

That is exactly the difference in expected cost between following the adviser and following the listener for **this choice**. The baseline cancels. A unanimous forced choice scores zero for everyone. The calculation requires that both actions can be tried whenever advisers disagree.

This does not tell us what would have happened if one adviser had been in charge all along. Earlier choices would have changed the evidence it received. That requires a separate test.

## Did the two scores see different merits in the same experience?

Yes. During practice the 48- and 144-choice histories gave different probabilities only **11.1%** of the time in the main sample and **10.3%** in the repeat. Those differences were enough to matter.

| On the same practice choices | Main | Repeat |
|---|---:|---:|
| Forecast error with 144 | **6.156** | **5.746** |
| Forecast error with 48 | 6.195 | 5.784 |
| Saving from 48 over 144, estimated from one bill | +0.0395 | +0.0502 |
| Same saving checked afterwards with both practice bills | +0.0387 | +0.0493 |

Forecast error is the root mean squared error in mistakes per 100 practice beats. Savings are expected mistakes avoided per 100 practice beats, changing only the current recommendation on the recorded past. The check with both bills belongs to the observer alone.

## What carried over to fresh listeners?

A life contains 672 surprises. Each one brings a fresh population. Across lives we cleared all four histories and kept only the scores. One round of six lives included two steady environments, two with a single change and two with a return. The chance that the surprise lasted was either 5% or 65%. The order of lives, the dates of possible changes and the outcomes varied. The listener knew none of them in advance.

At each checkpoint we took the winning length under each score. We then let **that length alone** control a new listener from the start, learning from its own bills. Here is how often the decision score picked 48 and how many errors each method made per 100 unseen beats on the fresh histories.

| Practice lives | Picked 48, main / repeat | Decision score, main / repeat | Forecast score, main / repeat |
|---:|---:|---:|---:|
| 1 | 46.4% / 51.8% | 7.027 / 6.442 | 7.043 / 6.474 |
| 6 | 74.5% / 84.9% | 6.920 / 6.323 | 6.981 / 6.395 |
| 24 | 88.5% / 94.0% | 6.908 / 6.316 | 6.980 / 6.392 |
| 96 | 97.4% / 99.0% | **6.902 / 6.313** | 6.980 / 6.392 |

By 96 lives each learner had seen 64,512 bills. The saving was positive for each of the four fitted rules in both samples. Across paired test replays the middle 80% of savings ran from 0.016 to 0.137 mistakes per 100 beats in the main sample and 0.017 to 0.134 in the repeat.

**The listener came close to the best fixed length for this mixture.** Always using 48 gave 6.900 and 6.312 errors per 100 beats. Always using 144 gave 6.980 and 6.392. With steady odds the full history did best. When we counted just the steady practice lives afterwards, the decision score favoured the full history in 99.7% and 97.4% of cases. We supplied the four possible lengths and weighted the six environments equally.

## Could it decide during play?

We also started with no accumulated scores and let each listener reconsider which history to use at every surprise. Both judges counted only the previous 48 bills. Each followed the advice it selected and learnt from the resulting bill. If an adviser would force an action while another disagreed, we gave the alternative a 10% chance for both judges.

| Errors per 100 unseen beats | Main | Repeat |
|---|---:|---:|
| Score decisions during play | 6.958 | 6.367 |
| Score forecasts during play | **6.922** | **6.338** |

The decision score now cost an extra 0.036 and 0.029 mistakes per 100 beats. A follow-up count offers a clue. Even after the first 96 choices, in **56% of the decision listener’s scoring periods** the 48- and 144-choice histories agreed on every action probability. The listener could distinguish their forecasts throughout those periods. It had no fresh decision evidence to separate them.

That suggests a different question about memory. **Should the learner remember the last 48 occasions on which its advisers disagreed?** An uneventful spell could otherwise erase the evidence it needs to decide whom to trust.

## Check the work

We tried the idea on the earlier records and fixed the [protocol](decision-credit-protocol.md) before running the comparison. Practice reuses the [memory archive](memory-span.csv) with new orderings, futures and action draws. Transfer uses [1,344 new population histories](decision-credit.csv), 672 per schedule. The main schedule gives each population 96 batches of A then 96 of B before the surprise. The repeat uses 72 A then 120 B.

There are 96 simulated learners per fit, four fixed fits per schedule and 384 test replays per environment. Each winning length is evaluated on every test replay for the same fit. Reported spreads average over learners, fits and environments before comparing paired replays. They describe randomisations on these samples. Reuse supplies experience of new sequences without increasing the number of independent population seeds.

From the repository root, with Python and NumPy (tested on 3.12.3 and 2.5.5), run the [audit](audit_decision_credit.py) and checks with

~~~sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_decision_credit.py
python3 -B four-beats/plot_decision_credit.py
~~~

To [regenerate the fresh histories](decision_credit.py) for comparison, use a new path.

~~~sh
out=$(mktemp -d)
python3 -B four-beats/decision_credit.py --output "$out/decision-credit.csv"
cmp "$out/decision-credit.csv" four-beats/decision-credit.csv
~~~

[Back to Four Beats](../four-beats.md#which-history-helps-the-listener-choose)
