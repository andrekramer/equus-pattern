# When does the first door deserve a hand?

The host opens C to reveal a goat. A and B are still closed. You touched A. Should that matter?

**It depends on what the host was allowed to do.** When the host had to find a goat, Norm kept the mark of the first door in 64 of 64 runs. When the host opened an unchosen door at random and happened to find a goat, Norm kept a single forecast in 64 of 64 runs.

We supplied four comparisons and let Norm choose among them using win frequencies. We never told it the host’s rule. A separate copy practised in each world. Always choosing the other door is optimal in both games. The evidence that Norm learnt something about the difference between the games is in **which comparison it kept**.

## One decision, two games

The first touch is uniform and independent of the prize. The informed host breaks ties fairly. For the random host we discard rounds in which the car is revealed. In both games we shuffle the doors before the final decision. Their temporary marks travel with them. The learner must point to a closed door.

Given a first touch on A, how often would we see the host open C and show a goat?

| Where the car is | Informed host | Random host |
|---|---:|---:|
| A | 1/2 | 1/2 |
| B | 1 | 1/2 |
| C | 0 | 0 |

The three locations started equally likely. With the informed host the observation gives B twice the weight of A. With the random host the weights are equal. Forget the first touch and the remaining closed doors are equally good in both games.

The [Lean proof](../lean/Equus/MontyHall.lean) starts with all nine pairs of first touch and car. It calculates the probability of the observed opening under each rule and conditions on seeing the goat. We name the doors by their roles in the final display. Renaming all three together preserves that calculation. The [nested records theorem](nested-records.md) lets us compare the best choice from this display with the best choice when the first mark is remembered.

| Exact chance of winning on a retained round | Display alone | With first mark | Value of memory |
|---|---:|---:|---:|
| Informed | 1/2 | 2/3 | **1/6** |
| Random | 1/2 | 1/2 | **0** |

Here a loss costs one and a win costs zero. `first_touch_price` gives the two savings. `other_optimal` shows that pointing to the other mark attains the optimum in both games. `saving_bound` covers randomised choices too.

## What Norm discovered

The [protocol](monty-hall-protocol.md) gives the learner two events, the first touch and the opening. For each it can compare the candidate’s mark or position with the one recorded before the shuffle. There is no *switch* button. During practice the learner points uniformly and sees the outcome of that choice alone.

For each proposed split Norm tries a separate forecast for matches and mismatches. It keeps the best split only if it lowers mean squared forecast error by more than 0.02 against one pooled forecast on fresh random plays. We then freeze the choice and test wins on new rounds, pointing to the higher forecast. As a control, we remove both first-touch fields and replay the same rounds with the same tie draws.

| Primary test using frequencies | Kept first mark | Kept one hand | Won | Won after erasure | Gain in percentage points |
|---|---:|---:|---:|---:|---:|
| Informed | 64/64 | 0/64 | 66.57% | 49.96% | **16.61** [16.34, 16.89] |
| Random | 0/64 | 64/64 | 50.01% | 50.01% | **0** |

Both passed the planned checks. With the random host the zero is exact because the selected rule already ignored the first touch. Forcing the rejected first-mark split instead gave a gain of 0.016 percentage points [−0.255, 0.288] over erasure.

Changing only the remembered first mark reverses the informed learner’s choice. Changing positions while keeping the marks leaves it pointing to the same door. The [tests](test_monty_hall.py) check every relabelling and shuffle. They also independently enumerate the full records, retaining the opening and its old position even when the first touch is erased.

## A good question can lose its hand

On the first run where the two angular readings disagreed about keeping the first mark (seed 910003), both gave the other door the higher forecast.

| Reading of the same two angles | First door | Other door | Reduction in squared error on selection plays | Wins after selection |
|---|---:|---:|---:|---:|
| Raw R-rule | 0.1484 | 0.8373 | −0.0004 | 2,100/4,096 |
| Rescaled R-rule | 0.2945 | 0.6940 | +0.0287 | 2,702/4,096 |

The raw forecasts failed the test and Norm went back to one hand. When we let it use the rejected comparison anyway, **it won the same 2,702 rounds**.

![Each column follows one run. With the informed host the raw reading kept 27 splits and rescaling kept 63. With the random host rescaling removed all five false positives.](monty-hall.svg)

In all 64 informed runs, all three methods preferred the other door when given the comparison. Here are the separate scores for forecasting, selecting and playing.

| Informed host | Mean forecasts for first / other | Test error with split | Kept split | Wins with split | Wins after selection |
|---|---:|---:|---:|---:|---:|
| Frequency | 0.335 / 0.666 | 0.22254 | 64/64 | 66.57% | 66.57% |
| Raw R-rule | 0.200 / 0.806 | 0.24465 | 27/64 | 66.57% | 56.91% |
| Rescaled R-rule | 0.330 / 0.675 | 0.22417 | 63/64 | 66.57% | 66.30% |

Rescaling preserved every ranking. It changed 36 decisions about keeping the question, gaining **9.39 percentage points** in wins [7.29, 11.49]. With the random host the raw reading kept two first marks and three position comparisons. Rescaling and frequencies kept none.

### How can the ranking stay the same?

The [original R-rule](../markov-matrices-mc/what-deserves-a-hand.md#the-right-decision-for-the-wrong-odds) turns an angle $\theta$ towards zero on a win and $\pi/2$ on a loss. With those targets the raw reading $p=\cos^2\theta$ squares the true odds at the interior point of zero expected turn. One third and two thirds become one fifth and four fifths. We also read the very same angles as

$$
\frac{\sqrt p}{\sqrt p+\sqrt{1-p}}.
$$

This increasing function undoes the squaring at that point. With a fixed step the hand keeps moving. The table reports empirical means of the frozen forecasts.

There is an exact connection to the price of forgetting. Let $V$ be the extra chance of winning from remembering the first mark. In these two games the first door wins with probability $q=1/2-V$. Give the doors fixed complementary forecasts $p$ and $1-p$. Under uniform play the [Lean calculation](../lean/CheckMontyHall.lean) gives the reduction in mean squared error over a fixed forecast of half,

$$
B(1/2)-B(p)=V^2-(p-q)^2.
$$

With the informed host, perfect forecasts give $1/36$ and the overconfident pair gives $1/100$. Both would win two thirds of the time. Any hurdle strictly between those gains separates the two pairs. With the random host $V=0$ and no fixed pair improves on half.

**We chose 0.02 in advance because it lies in that interval.** The experiment tests whether the effect survives sampling and learning. It gives no independent reason to use that threshold. The experiments learnt the two forecasts separately, so they need not sum to one. Their pooled baseline can also differ from half. The exact identity describes the benchmark.

## What this contributes

[Rosenthal](https://probability.ca/jeff/writing/montyfall.pdf#page=4) gives the two host calculations. [Herbranson and Schroeder](https://pubmed.ncbi.nlm.nih.gov/20175592/) studied learning to switch through repeated play. Here a policy of always switching would conceal whether the learner had any reason to keep a second forecast.

The forecast calculation is a small instance of [Murphy’s decomposition of the Brier score](https://journals.ametsoc.org/doi/abs/10.1175/1520-0450%281973%29012%3C0595%3AANVPOT%3E2.0.CO%3B2). The angle also has a familiar interpretation. Normalise the two probabilities from the rescaled reading to Euclidean length one and we recover $(\cos\theta,\sin\theta)$. The component for the observed outcome is the [spherical score](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf#page=5). The R-rule turn towards that outcome follows its angular gradient, scaled by the gain.

The useful comparison here is between two places where a forecast enters a decision. Once the learner has a question, ranking the answers can suffice. When forecast error decides **whether the learner gets to keep the question**, the scale of those same answers can change what it remembers and how often it wins.

That closes the two-host test. We supplied recognition, the comparisons and the threshold for keeping a split. One candidate, the opening mark, could never match. The learner selected among supplied comparisons from repeated experience with one host. It had no explicit model of the host, and we tested neither an unannounced change of host nor authorship of the first choice.

## Reproduce

Each of 64 seeds per host used 2,048 practice rounds, 4,096 for selection, 4,096 for forecasting and 4,096 for decisions. That is 917,504 retained rounds per host. The random host also exposed the car 460,524 times. The intervals are paired mean differences plus or minus two standard errors across seeds. The selection counts describe these runs.

The search stores four event fields, tries four equalities per candidate and maintains nine estimates per method, one pooled and two per split. The joint trial tracks nine win counts, nine totals and nine angles. One practice round updates five trial counts, their win totals and five angles. Selection scores five forecasts per reading on each random play. Rescaling requires no extra training. After selection, a split needs one remembered field and two forecasts. Pooling needs one forecast and no event. The scorer keeps rejected alternatives for comparison. These costs are reported separately from wins.

The [learner](monty_hall.py) uses the Python standard library. The [saved runs](monty-hall.csv) have one row per host, seed, reading and comparison. Rejection counts repeat within a host and seed. The [summary](compare_monty.py) counts them once. Run from the repository root with Python 3.12.3 and the [Lean setup](../lean/README.md#check-the-general-memory-theorem).

~~~sh
cd r-equus-agent
python3 -B -m unittest test_monty_hall
python3 -B monty_hall.py | diff - monty-hall.csv
python3 -B compare_monty.py
python3 -B plot_monty.py | diff - monty-hall.svg
cd ../lean
lake build Equus
lake env lean CheckMontyHall.lean
~~~

[Back to R-Equus](README.md)
