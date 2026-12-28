# What happens when three useful responses compete for two places?

**When even odds arrive last, the active hand usually gives up its old job.** After 12 ticks of blue and 12 of red, take the pairs that stored both colours. Give them another 12 ticks of red and **93.26%** still hold both. Give the same pairs 12 ticks of even odds and only **0.21%** still hold both. Most now hold blue and even odds. The most recent colour was usually the one lost.

The [two-hand learner](roles.md) still has two possible actions. The third job is to give each action an even chance. The optimal red probabilities are 0.01 in blue (B), 0.50 in even (E) and 0.99 in red (R). In the main test we let the sensor report all three. It names the right regime 90% of the time, with each error at 5%. We also tested the original colour-only sensor.

## Which hand changes?

Both hands start at even odds. Each reading points to a red probability of 0, 1/2 or 1. The closest hand wins a vote. Two successive votes for the challenger switch control. On **every** tick, including the first contrary vote, the active hand gets two chances to move one angle step towards the reading. The idle hand stays put. This gives the active hand a chance to become the better match before a second vote arrives.

Count a response if a hand is at most one grid step from its ideal angle. On the scale from 0 (certain red) to 8 (certain blue), red covers 0–1, even 3–5 and blue 7–8. This is stricter than the [previous majority test](roles.md#did-the-history-determine-the-assignment). A slight lean towards blue can now count as even.

After blue then red, **66.79%** held both colours by this test. Among those pairs, red was active in **99.33%**. We checked whether that explained why the more recent colour was usually lost.

![Two replays of the same stored pairs. With red active at the start, 79.56% end with blue and even. With blue active, 94.72% end with red and even.](competition.svg)

In this extra check after the main run, we copied the angles, cleared any pending vote in both copies and set the active hand once. We then resumed normal learning. Changing that one choice reversed which colour usually survived. The two panels need not mirror each other because the hands started with different histories and strengths.

## Does the order matter?

Each block lasts 12 ticks. The first percentage gives the chance of holding the first two responses at tick 24. The remaining columns describe where **that group** finished at tick 36. A response can disappear and return between checkpoints. Exchanging blue and red gives the other three orders with the same probabilities after relabelling.

| Training order | Both at tick 24 | Blue + red | Blue + even | Red + even | Fewer than two |
|---|---:|---:|---:|---:|---:|
| Blue, red, even | 66.79% | 0.21% | 77.94% | 17.56% | 4.29% |
| Blue, even, red | 68.26% | 93.47% | 0.92% | 0.46% | 5.14% |
| Even, blue, red | 88.47% | 69.77% | 0.81% | 2.16% | 27.26% |

When red arrived last, the even hand was closer to red than the blue hand. Even was usually lost whether it came first or second. A third slot helped. After blue then red, **63.90%** of three-hand populations holding both colours finished the even block with all three responses. Every hand starts at even odds, so a third hand can also preserve that initial response.

## What can the same memory do next?

At tick 36 make three copies of each learner, including its selector. Give each copy 12 new readings from a different regime. A success requires the selected probability to finish in the right band. We average over **all** training histories and all six orders. Mean cost is the sum of the 12 [one-step excess costs](escape.md#the-test) in a branch, averaged over the three regimes. The last column asks whether all three copies succeed, using independent future cues and trials from the same starting state.

| How the learner responds | Mean cost over 12 decisions, nats | Correct at the end of one branch | Correct in all three |
|---|---:|---:|---:|
| Choose one of two frozen hands | 5.57 | 57.86% | 0.00% |
| Also allow their mean | 4.53 | 79.04% | 43.05% |
| Choose one of three frozen hands | 2.98 | 82.73% | 54.99% |
| Keep learning with two hands | 2.22 | 95.06% | 85.89% |
| Keep learning with three hands | 2.05 | 95.19% | 86.25% |

**Recall and recovery differ.** After blue, red and even, a return to red cost 13.83 nats with two frozen hands. Allowing the same pair to learn cut that to 2.72 nats. The chance of finishing in the red band rose from 32.29% to 94.35%. The three live copies can end with different stored responses.

**A third response can sometimes be computed.** Two fixed outputs cannot cover three disjoint bands. Let the selector also choose the mean of the two red probabilities, with the same voting rule. This needs a third selector option but no third stored angle. After blue, even and red, all three branches passed in 64.37% of cases. After blue, red and even, only 0.18% did. Averaging opposite colours can supply even odds. Averaging blue and even cannot supply red.

**The sensor matters.** With the original colour readings and a fair stream of colours during even, only 6.29% of live two-hand learners finished the even branch in range. Replacing every E reading of the three-way sensor with a fair random colour gave 6.16%. Keeping E gave 96.00%. The rule compares hands on individual cues. A learner that estimates colour frequencies over time could behave differently. At three-way sensor accuracies of 75% and 95%, the chance of passing all three live branches was 53.51% and 93.94% respectively.

## What does the missing place cost?

Give an oracle the true regime at once. Using the two frozen hands actually learned, it pays **3.93 nats** on average. The noisy selector pays 5.57, so 1.64 nats come from choosing between the available hands. Even the best pair on the grid costs **2.21 nats** with perfect selection. Enumerating all 45 pairs gives indices 0 and 6, or their reflection 2 and 8. One hand compromises between a colour and even odds.

There is a simple lower bound even off the grid. With three equally likely targets and two fixed outputs, assign each target to its cheaper output. Some two targets $u,v$ must share a probability $k$. Write $D$ for [Bernoulli control KL](forgetting-one-bit.md#one-decision). Set

$$
A=\sqrt{uv}+\sqrt{(1-u)(1-v)}, \qquad m=\frac{\sqrt{uv}}{A}.
$$

Expanding the logs gives

$$
D(k\Vert u)+D(k\Vert v)=2D(k\Vert m)-2\log A.
$$

The best shared hand is $m$. Write $p=0.01$ and use the [R-rule gain](forgetting-one-bit.md) $g(p)=\sqrt{p(1-p)}$. Pairing the two colours gives $A=2g(p)$, about 0.199. Pairing either colour with even odds gives the larger $A=\sqrt{(1+2g(p))/2}$, about 0.774. Choose that pair, and give the remaining colour its own optimum. This attains the least mean cost over 12 decisions

$$
\frac{12}{3}(-2\log A)
= -4\log\left(\frac{1+2g(p)}{2}\right)
\approx 2.04665\ \text{nats}.
$$

This price applies when each decision must use one of two fixed probabilities. Learning and computing a third output both change that constraint.

## Reproduce

The [protocol](competition-protocol.md) fixes the primary comparisons. The [calculation](competition.py) propagates probability mass over all possible readings, moves and tied votes, merging equivalent states. The [chart](plot_competition.py) replays the extra active-hand check. The [tests](test_competition.py) include full short histories and agreement with the previous colour rule.

From the repository root with Python 3.9 or later, run

~~~sh
python3 -B -m unittest discover -s four-equations
python3 -B four-equations/competition.py | diff - four-equations/competition.csv
python3 -B four-equations/plot_competition.py | diff - four-equations/competition.svg
(cd four-equations && python3 -B -c 'import competition as c; print(c.floor(2))')
~~~

In the [results](competition.csv), select `sensor=three`, `accuracy=0.9` and `hands=2` for the main run. Exclude `BRR` from order averages. Each order has one row per future target. `prior_both` is the tick-24 denominator. The next five columns are conditional and repeated for all three targets. `first_new` and `second_new` count exactly those two responses. In the BRR control, “new” still means E. `stored` and all probe scores are unconditional. Each `joint` value applies to the three branches together.

[Back to Four Equations](README.md#work-in-progress)
