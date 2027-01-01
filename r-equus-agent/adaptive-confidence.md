# Can Norm learn when to doubt its own judgement?

**Yes, in the test with long spells of steady or frequent change.** Norm saved 0.0352 nats per job against the best fixed discount for each hand, even when we let the scorer pick that discount in hindsight. It also beat the separately trained fixed gate.

Most of the saving came from learning which discount suited a recent run of successes or failures. Learning **when to trust a shorter memory** added a smaller saving of 0.0016 nats per job over always using the last twelve jobs. The idea of exploring more whenever the two memories disagreed did slightly worse than keeping exploration low throughout.

## Two memories, one hand

The [previous Norm](lifetime-credit.md) estimated how much each discount had cost over the last 48 jobs. This time we gave the same hands extra practice with a different question. **When my recent bills look like this, which discount usually serves me best?**

Each job lasts twelve decisions. Before starting it, Norm chooses a cap of 0, 1 or 2 on how much earlier success the hand can carry forward after a hold. A lower cap means a stronger discount. The hand still gets its latest pass or miss.

During practice Norm tried all three caps at random. It used [shared credit](lifetime-credit.md#what-lean-proves) to score them from the one path it saw. We supplied three ways to describe its past bills. Norm learnt the entries in the table. Each cap column counts how many of the 64 hands recommended that cap.

| Mean misses per previous job | Cap 0 | Cap 1 | Cap 2 |
|---|---:|---:|---:|
| At most 1 | 11 | 29 | 24 |
| Between 1 and 1.5 | 29 | 31 | 4 |
| At least 1.5 | 58 | 3 | 3 |

In 52 of 64 hands, a high miss rate called for a stronger discount than a low one. Nine recommended the same cap at both extremes and three went the other way.

Each new life starts with that hand’s table. Norm looks up the last **48 jobs** and the last **12 jobs** in the same table. It uses as much history as it has. On the very first job it consults the pooled practice result.

When the recommendations disagree, Norm initially trusts the longer record. For each ordered pair of different readings it keeps a running difference

$$
D \leftarrow D + S_{\rm short} - S_{\rm long}.
$$

The scores refer to the two recommended caps on the job just completed. They use the actual probabilities of trying the caps. A negative total means the estimated cost favours the short recommendation on this kind of dispute. Next time the same dispute arises, Norm backs the short record if $D<0$. These six comparisons start at zero in each life. The replay treats differences within $10^{-9}$ of zero as ties. They survive a change of spell, even when Norm chooses to use only twelve jobs for its current judgement.

### The first change of mind

In the first quiet-first life of hand 840000, the long record recommended cap 0 and the short one cap 1 on two successive jobs.

| Before job | Longer record | Last 12 jobs | Difference so far | Norm preferred |
|---|---|---|---:|---|
| 25 | 30 misses in 24 jobs | 11 misses | +0.094 | Cap 0 |
| 26 | 31 misses in 25 jobs | 8 misses | −0.375 | Cap 1 |

The two recommendations stayed the same. What changed was **which advice Norm trusted**. On job 25, cap 0 went its own way for the last seven decisions and earned one miss. Its charge was $(1-7/12)/0.89$, about 0.468. That tipped the comparison in favour of cap 1. The world was still quiet. One change of mind alone tells us little about whether it helped. The [test](test_confidence.py) replays this example.

## Did it pay over a life?

We used 8,192 fresh lives. Each had three spells of 128 jobs. In quiet spells a job kept the same target for all twelve decisions. In changeable spells there was a 75% chance of one hidden swap per job. Norm knew when a new job started. It received no signal at either change of spell.

![The mean cap falls when changes become frequent and rises when they subside. Disputes and preferences for shorter memory peak soon after each transition.](adaptive-confidence.svg)

The primary test used consecutive cue runs. We counted the sum of KL costs over every job, including the first choices, exploration and delays. The scorer compared each method on the same job tapes. Each learner lived with the reports from its own decisions.

| How Norm chose | Nats per job | Saving by the live rule, approximate 95% interval |
|---|---:|---:|
| Learn when to back the shorter memory | **3.57946** | — |
| Always back 48 jobs | 3.58354 | 0.00408 [0.00326, 0.00490] |
| Always back 12 jobs | 3.58109 | 0.00162 [0.00079, 0.00246] |
| Keep one comparison across all disputes | 3.58092 | 0.00146 [0.00083, 0.00209] |
| Fix the pooled practice choice for life | 3.61697 | 0.03750 [0.02831, 0.04670] |
| Best fixed cap per hand in hindsight | 3.61464 | **0.03518 [0.02655, 0.04381]** |
| Separately trained fixed gate | 3.61493 | **0.03547 [0.00645, 0.06449]** |
| Earlier six-bit miss history | 3.61116 | 0.03170 [0.02188, 0.04152] |
| Previous 48-job shared credit | 3.68740 | 0.10793 [0.09126, 0.12461] |

The live rule cleared both [planned fixed benchmarks](adaptive-confidence-protocol.md#what-counts-as-success) and beat the best fixed cap on 51 of 64 hands. Even choosing the cheaper memory length separately for each hand in hindsight left a saving of 0.00106 (0.00039 to 0.00173) for the live rule.

The comparisons with always backing 12 or 48 jobs are the cleanest tests of doubt. They use the same practice table, compute both recommendations and try alternatives at the same rates. Both beat the fixed cap on their own. Comparing with the previous learner also changes practice, the use of miss history and exploration.

## Was the timing useful?

The recommendations differed on **23.11% of jobs**. Before exploration, Norm backed the shorter memory in 37.95% of disputes, or 8.77% of all jobs. It did so in 37.15% of disputes when recent performance looked worse, and 38.60% when it looked better.

For each life keep the number of times Norm overruled the long record. Place those overrides randomly among the same disputed jobs. Choosing when to override saved **0.00248 nats per job** (0.00177 to 0.00319) against this random placement. This comparison keeps the actual histories intact. The separate online tests above allow later histories to change.

| Order | Mean cap at end of first spell | Second | Third | Both adjustments |
|---|---:|---:|---:|---:|
| Quiet → changeable → quiet | 0.96 | 0.30 | 0.95 | 79.00% |
| Changeable → quiet → changeable | 0.30 | 0.97 | 0.30 | 80.49% |

Comparing the last 32 jobs of each spell, the mean cap fell by 0.665 when changes became frequent and rose by 0.664 when they subsided. Both happened in 6,533 of 8,192 lives (79.75%), against 28.71% after shuffling. Always backing twelve jobs actually produced both movements a little more often (80.83%). We judged the winner on cost.

### Where did the saving come from?

The scorer kept the same winning fixed cap for each hand across both orders and every period below. Positive numbers favour the live rule.

| Period | First 48 jobs after the boundary | Last 80 jobs | All jobs of this kind, including the first spell |
|---|---:|---:|---:|
| Changeable | −0.07908 | −0.00233 | −0.02372 |
| Quiet | +0.05399 | +0.10804 | +0.09408 |

Norm paid for the delay when frequent changes began. By the last 80 jobs of those spells its cost was close to the fixed benchmark. When the world settled, it could afford to give earlier successes more weight. **The saving in quiet spells paid for the delay in changeable ones.**

### Did more exploration help?

We supplied the exploration rule. When the memories agreed, Norm tried an alternative on 2% of jobs. When they disagreed it tried the challenger on 10% and the third cap on 1%. This kept every path possible, as required for a general [unbiased comparison](lifetime-credit.md#what-lean-proves). In the replay Norm departed from its preference on 4.07% of jobs. Holding all later histories fixed, those draws cost 0.00838 nats per job.

Rerunning the learner with a constant 10% exploration rate cost 3.60919 nats per job. A **constant 2%** cost **3.57837**, saving 0.00109 (0.00062 to 0.00156) over the planned live rule. Both constant lotteries divided exploration equally between the other two caps. This changes both how often and where Norm experimented. The test supports learning which advice to trust. It offers no advantage for our way of increasing exploration during disputes.

## When did the result travel?

* **Shuffle the same whole jobs.** The live rule cost 0.02497 nats more than the best fixed cap (0.01828 to 0.03166). Its mean shifts were close to zero. Persistence mattered.
* **Keep the job proportions balanced.** With the [balanced 50% swap law](discount-protocol.md#a-hidden-change-during-practice) and the same practice table, the live rule still adjusted both ways in 69.74% of lives. It lost to the best fixed cap by 0.00828 (0.00168 to 0.01488). This law also changes how often each direction of swap occurs.
* **Use momentum for the cues.** In the ordered 75% world the saving was 0.02076 (0.01426 to 0.02725) against the best fixed cap. Against the separately trained gate the saving was uncertain at 0.01106 (−0.01232 to 0.03443).

That closes the one-hand question for this setting. Norm can learn how much confidence to keep and sometimes improve its judgement about which history to consult. We supplied the possible discounts, two memory lengths, three readings and the goal. In [Monty Hall](../markov-matrices-mc/what-deserves-a-hand.md#the-proposed-monty-hall-experiment) the next question is which distinction deserves a hand in the first place.

## Reproduce

The [protocol](adaptive-confidence-protocol.md) fixes the streams and comparisons. Each frozen hand received 24,576 additional practice jobs. Test costs include all 384 jobs of a life. Practice and memory are counted separately. We averaged the two orders equally within each of 64 paired training seeds, with 64 lives per order and seed. Intervals are the mean paired difference ± two standard errors across seeds. The two orders share fitted hands.

From the repository root with Python and NumPy available (recorded with 3.12.3 and 2.5.5), run

~~~sh
cd r-equus-agent
python3 -B -m unittest discover
out=$(mktemp -d)
python3 -B train_confidence.py > "$out/confidence-tables.csv"
python3 -B evaluate_confidence.py "$out" --tables "$out/confidence-tables.csv"
for table in tables scores doubts paths
do
    cmp "$out/confidence-$table.csv" "confidence-$table.csv"
done
python3 -B compare_confidence.py
python3 -B plot_confidence.py | diff - adaptive-confidence.svg
~~~

* [Practice](train_confidence.py) produces the [recommendations and accumulated scores](confidence-tables.csv). Each window contributes one vote after the first job. The pooled choice uses each job once.
* [Replay](evaluate_confidence.py) produces the [costs and shifts](confidence-scores.csv), [disputes and overrides](confidence-doubts.csv) and [eight-job means](confidence-paths.csv). The latter two files describe the live learner. The early and late cost columns refer to scheduled boundaries, which have no regime meaning after shuffling.
* [Comparisons](compare_confidence.py), [chart](plot_confidence.py) and [tests](test_confidence.py) include an independent replay with exact rational score differences and a check that unseen bills cannot change a decision.

[Back to R-Equus](README.md)
