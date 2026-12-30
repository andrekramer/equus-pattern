# Can Norm learn when to leave a good answer alone?

**Yes, when it gets some indication of how well the answer is working.** Give Norm one noisy report about its last decision. Across 64 independent searches, every winning rule required fewer objections after a miss than after a pass. We allowed either ordering.

When even odds were right, these rules kept the hand at half for all 12 decisions **70.32%** of the time. Rules trained to use the colours alone managed **43.15%**. When the same hand needed to favour blue, the rules with feedback also recovered sooner.

## Three blues in both worlds

The hand starts at half. The sensor says blue, blue, blue. In one world we're doing exactly the right thing by giving red and blue equal chances. In the other, we should give blue a 99% chance. The sequence is more likely in the second world, but once we give both learners those same three readings, the colours alone cannot tell them apart.

![With three identical cues the learned gate leaves half in 9.68% of fair cases and 59.38% of blue cases. Random reports erase the difference.](learn-norm.svg)

The [earlier gate](one-hand.md) would leave half on the third blue every time. The new one can ask **how did we do while we were waiting?**

After each action the scorer reports a pass or a miss. It gives no advice about which way to turn. A correct half gets a miss 5% of the time. A half that should favour either colour gets one 36.55% of the time. We chose a noisy measure of performance so that fewer expected misses means lower [control cost](../four-equations/forgetting-one-bit.md#one-decision). For a chosen red probability $k$ and hidden optimum $q$,

$$
P(\text{miss}\mid k,q)=0.05+0.90\,D_{\rm KL}(k\Vert q)/\log 100.
$$

This is extra information about the goal. No learner sees $q$, the cost in nats or what would have happened had it chosen differently.

## What did Norm learn?

Action still turns one hand by the [R-rule](../four-equations/README.md#the-geometry-of-the-r-rule). Norm protects a hand at half or at least 95% sure of a colour. It counts like cues at half and contrary cues at a settled colour. When the count reaches the chosen threshold, it reopens the hand at half and uses the current cue once. In between protected positions Action learns normally.

We supplied four empty places for thresholds. Variation tried different settings. Selection favoured rules that received fewer misses. Retention carried the best four rules into the next generation. A second population had exactly the same practice. Its reports counted for selection, but its threshold at each position had to be the same after a pass and a miss.

| Where the hand is | After a pass | After a miss |
|---|---|---|
| At half | All 64 waited for at least five like cues or held indefinitely while passes continued | 60 chose two like cues, three chose one and one chose three |
| Settled on a colour | All 64 required at least three objections or held while passes continued | 40 chose two objections and 24 chose one |

For example, one winner chose seven after a pass and two after a miss at half. On the first blue it waits. If that decision gets a miss, the second blue is enough. If the first decision passes, a miss on the second still lets the third blue move the hand. With two passes the hand stays put. Only the most recent report has to survive.

### How much could two reports tell us?

After seeing the results we checked the limit on the three-blue comparison. Up to the first departure, every decision is at half. Imagine drawing the two reports for staying at half in advance, ignoring any that arrive too late to affect the first departure. The third report comes after the decision we are scoring.

Let $m$ be the miss probability at half. Two passes have probability $(1-m)^2$. Each of the other three pairs is more likely when blue is needed. So the largest possible difference between the two departure rates comes from leaving on **any miss**. Including two passes would reduce the difference. Randomising cannot improve on the best subset of the four pairs.

$$
P(\text{leave}\mid\text{blue needed},BBB)
-P(\text{leave}\mid\text{half right},BBB)
\leq 0.95^2-(1-0.36551858\ldots)^2
\approx 0.49993.
$$

**63 of the 64 winners attained this bound.** The mean gap was 49.71 percentage points. This limit applies to the first departure by the third cue with the same start and these two reports. Selection used total misses over 12 decisions. We never rewarded this gap directly.

## Does the answer last?

Now let the first cue vary normally. It is a fair coin when half is right and names the right colour 90% of the time otherwise. Count the decisions before a final uninterrupted blue majority lasting at least three ticks. Charge 12 if recovery fails. All rows start at half.

| Rule | Kept a good half throughout | Wait when blue needed | Sustained recovery |
|---|---:|---:|---:|
| Original three-cue gate | 11.38% | **2.86** | **98.90%** |
| Original six-cue gate | 87.55% | 7.40 | 73.69% |
| Learned from cues alone | 43.15% | 4.52 | 92.80% |
| Learned with the last report | **70.32%** | **3.51** | **95.66%** |
| Same winners told every decision passed | 92.94% | 8.67 | 58.39% |

Compared with their paired cue-only winners, 60 of 64 feedback winners both protected half more often and recovered sooner. A fixed three-cue gate was still faster. The learned gate disturbed a correct half in **29.68%** of runs.

**Change the job after a spell of success.** During practice the job was fixed for each run. In a new test we let the hand work for six fair ticks. Of the feedback learners, 86.76% stayed at half throughout. Copy those survivors with their pending objections and last report intact. Another 12 fair ticks left **65.99%** of them at half throughout. When blue took over instead, **96.01%** reached sustained recovery with a mean wait of **3.28** decisions. The first decision after the change still used a report from the old job.

**Start near certainty or at certainty.** From 99% red, feedback cut the chance of ever favouring blue on steady red from 9.70% to 2.39%. Unnecessary resets fell from 0.099 to 0.024 per run. The mean wait on a real change fell from 1.98 to 1.61 decisions. From exact certainty it fell from 1.98 to 1.58. Reopening still lets a hand escape zero gain.

## What did practice buy?

Half the runs started at half, a quarter at 99% red and a quarter at certainty. On one run in four the starting job had changed. We froze each selected rule and calculated its expected cost on fresh runs by summing over the possible readings and reports. Lower is better.

| When we took the rule | Cues alone, nats | With feedback, nats |
|---|---:|---:|
| Random starting rule | 5.014 | 5.052 |
| First generation winner | 2.915 | 2.354 |
| Final winner | 2.531 | **1.981** |

All 64 feedback winners spent less than their paired controls. Mean saving was **0.5505 nats per 12 decisions** (21.7%), with standard deviation 0.0365 across pairs and a range of 0.3851 to 0.6433. Charging another 0.01 nat per hold or release gave 2.635 and 2.090 nats respectively. The best of all 169 fixed cue-only threshold pairs for this mixture required four cues at half and two at a colour. It cost 2.526 nats.

In an extra check we replaced the real reports by independent coins with the same overall miss rate of 8.23%. We kept the winning settings fixed. Cost rose to 5.525 nats. On the same three blues both worlds now gave the same 15.66% departure rate.

**What we supplied matters.** We built the performance measure, the counter, the distinction between half and a settled colour, and the ability to reopen. Across generations Norm learned how much evidence to require in each circumstance. During a single run the settings were fixed. A fresh half and a successful half with the same recent history still look alike. What would happen if the learner had to discover which consequences were worth remembering?

## Reproduce

The [protocol](learn-norm-protocol.md) fixes the original comparisons. The [training program](train_norm.py) uses 16 candidates for 12 generations of 256 runs and four finalists for 2,048 more runs each. That is 57,344 candidate runs per population and seed. One deployed rule needs a single angle, at most five bits of changing memory and four fixed settings. We count the signed run and previous report, including across the delayed change.

From the repository root use Python 3.9 or later with NumPy for training and tests. The recorded run used Python 3.12.3 and NumPy 2.5.5. The [frozen evaluation](evaluate_norm.py) and [chart](plot_learn_norm.py) use the standard library.

~~~sh
python3 -B -m unittest discover -s r-equus-agent
python3 -B r-equus-agent/train_norm.py | diff - r-equus-agent/learn-norm-rules.csv
python3 -B r-equus-agent/evaluate_norm.py | diff - r-equus-agent/learn-norm.csv
python3 -B r-equus-agent/evaluate_norm.py --pairs | diff - r-equus-agent/learn-norm-pairs.csv
python3 -B r-equus-agent/evaluate_norm.py --describe
python3 -B r-equus-agent/plot_learn_norm.py | diff - r-equus-agent/learn-norm.svg
~~~

The [rules](learn-norm-rules.csv) use 13 for never, written N in the [paired scores](learn-norm-pairs.csv). In the [full scores](learn-norm.csv), `mix` uses the practice proportions. `fair` and `leave` start at half, `steady` and `switch` at 99% red, `certain` and `escape` at certainty. `kept` means held throughout. `reach` is the fraction reaching the delayed test. The `BBB` rows condition on the three readings and stop at tick three. The [tests](test_learn_norm.py) check [the state calculation](learn_norm.py) against complete short histories, training replays, the old results and all 16 ways to act on two reports.

[Back to R-Equus](README.md)
