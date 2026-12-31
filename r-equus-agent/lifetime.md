# Can the same Norm change its mind twice?

**Yes, if we ask whether Norm changed how much credit it gave earlier successes. We found no clear saving over a good fixed discount.**

In the [previous experiment](discount.md), different populations practised at different rates of change. This time the same learner worked through 384 jobs. Each job lasted 12 decisions. The world became more changeable and then settled again, or did the reverse. Norm saw no announcement at either boundary.

Norm could keep 0, 1 or 2 units of earlier positive credit before counting a new pass or miss. Call that limit the **cap**. A lower cap means a stronger discount. Even at zero, the latest report still counts.

## One learner, two reversals

At the start of each job, Norm chose a cap before seeing the new hand. At the end it knew how many of its 12 decisions had earned a miss. Following [Four Beats readiness](../four-beats/readiness.md), we let it try all three caps and compare the bills for the choices it actually made. Most of the time it chose the cap with the lowest mean bill. It kept experimenting on one job in ten once it had tried all three.

![The learner using the last 48 jobs lowers the cap during frequent changes and raises it in quiet spells. With the full history the return is slower in both orders.](lifetime.svg)

In a quiet spell the job stayed fixed throughout its 12 decisions. In a changeable spell there was a 75% chance of one hidden swap. The table shows the average cap in the **last 32 jobs** of each 128-job spell for the learner remembering 48 jobs.

| Order | First spell | Second spell | Third spell |
|---|---:|---:|---:|
| Quiet → changeable → quiet | 1.04 | 0.78 | 1.05 |
| Changeable → quiet → changeable | 0.77 | 1.05 | 0.77 |

Across both orders, the mean cap fell by 0.265 when changes became frequent and rose by 0.277 when they subsided. The approximate 95% intervals were 0.211 to 0.318 for the fall and 0.228 to 0.326 for the rise.

**Did individual lives show both movements?** In 48.11% of lives the mean cap at the end of each spell moved strictly in the expected direction at both transitions. Some reversals happen by chance. Shuffle the same complete jobs within each life, rerun the learner and apply the same test at the old boundaries. Now 31.29% passed. The difference was 16.82 percentage points (13.32 to 20.33). The mean shifts after shuffling were close to zero.

These results use the gate that counts consecutive cues. We trained 64 hands on short practice lives and ran 64 fresh lives per hand in each order. We paired comparisons by training seed, giving the two orders equal weight. The intervals use the 64 independent seed differences. The 8,192 lives share those fitted hands.

## Did a moving cap pay?

The angle, fast cue record, balance and latest bill start afresh on each job. The same six threshold and gain settings stay with the learner all its life. Its choice of cap carries the effect of earlier jobs into the next one.

We also tried a smaller memory. A six-bit score accumulates misses and discounts its previous value after each job. During practice, selection learns a threshold and a cap to use on each side of it. The score keeps changing during play. The learner comparing the bills for three caps starts each life with no experience of which cap works best.

| Way to choose the cap | Both movements in one life | Mean cost per job, nats |
|---|---:|---:|
| Compare the last 48 jobs | 48.11% | 3.7343 |
| Compare the last 144 jobs | 39.45% | 3.7603 |
| Compare all past jobs | 30.22% | 3.7478 |
| Six-bit miss score | 21.73% | 3.6101 |
| Best fixed cap for each hand in hindsight | — | 3.6139 |
| Separately trained fixed gate | — | 3.6145 |

Cost sums $D_{\rm KL}(k\Vert q)$ over all 12 decisions, counting every job from the first. The learner sees only the noisy reports. For the hindsight comparison we replayed the same hand with each cap held fixed. For each training seed we took the cheapest of the three averages over the whole test. The separately trained gate could also tune its thresholds around its single cap.

The **six-bit score** was the primary test. Of the 64 winners, 19 chose less credit at a high miss score, 13 chose more and 32 chose the same cap either way. The mean shifts were small and uncertain. The estimated saving against the best fixed cap was 0.0037 nats per job (−0.0032 to 0.0106). Against the separately trained gate it was 0.0043 (−0.0221 to 0.0308). Neither establishes a saving.

## Was there value in the timing?

The 48-job learner beat the one using every past bill by 0.0134 nats per job. It still cost more than either fixed benchmark. To separate **which caps it used** from **when it used them**, we made an additional comparison after seeing the results.

Take a single life. Suppose Norm chose zero on 100 jobs. Give each job a 100/384 chance of receiving zero. Do the same for the other two caps. The scorer knows the cost each cap would have incurred on each job. This gives the exact average over all permutations of that life's choices. It preserves the counts and removes their timing. This is a retrospective calculation. Norm never saw an alternative bill.

| Step | Difference in nats per job |
|---|---:|
| Cost of randomly placing the learner’s mix above the best fixed cap | +0.16345 |
| Put the same caps back on the jobs Norm chose for them | −0.04297 |
| Net cost above the best fixed cap | **+0.12048** |

The timing saved 0.0430 nats (0.0321 to 0.0539). It recovered about a quarter of the cost of the mix. When we shuffled the jobs and let Norm learn again, this timing advantage disappeared. The cost of the mix includes exploration, noisy estimates and slow adjustment. This comparison cannot apportion the cost among them.

There was room to improve. Let the scorer choose the cheapest cap separately for quiet and changeable jobs for each hand. The cost falls from 3.6139 to 3.5021. That 0.1118 nat difference is the empirical value of knowing which spell one is in for this choice among three caps. As in the [nested records calculation](nested-records.md), the value available and the saving realised are separate questions. Here the scorer knows the hidden spell and uses test averages in hindsight.

## What else could explain it?

* **The mix of jobs.** Frequent swaps also make it more common to need a different answer from the starting hand. In the [balanced control](discount-protocol.md#a-hidden-change-during-practice) half the jobs swap while the proportions at each tick stay the same in expectation. The 48-job learner still lowered the cap by 0.160 and raised it by 0.161. Its timing saved 0.0110 nats against random placement, yet it paid 0.0873 more than the best fixed cap. This control changes the direction frequencies too.
* **How cues are counted.** Replacing the cue run with damped momentum gave the same broad result. In the original two orders the 48-job learner lowered the cap by 0.198 and raised it by 0.196. It paid 0.105 nats more than the best fixed cap. The six-bit score was again close to the fixed benchmark.

Norm discovered something about when to keep less credit using the consequences of its own decisions. We supplied the three possible caps, the bill and the boundaries between jobs. The results do not show that it represented the chance of a change explicitly. The next question is whether Norm could spend less finding out which cap to use. [How often did the caps actually lead to different decisions?](lifetime-credit.md)

## Reproduce

The [protocol](lifetime-protocol.md) gives the search, memory allowances and planned comparisons. The random placement check was added afterwards. The [trainer](train_lifetime.py) and [replay](evaluate_lifetime.py) use Python and NumPy. The recorded run used Python 3.12.3 and NumPy 2.5.5. From the repository root, with NumPy available, run

~~~sh
cd r-equus-agent
python3 -B -m unittest discover
out=$(mktemp -d)
python3 -B train_lifetime.py > "$out/lifetime-rules.csv"
python3 -B evaluate_lifetime.py "$out" --rules "$out/lifetime-rules.csv"
for table in rules scores paths
do
    cmp "$out/lifetime-$table.csv" "lifetime-$table.csv"
done
python3 -B compare_lifetime.py
python3 -B plot_lifetime.py | diff - lifetime.svg
~~~

* [Rules](lifetime-rules.csv) give the low-score cap, high-score cap and threshold. Fixed rules use only the low column.
* [Scores](lifetime-scores.csv) give means over 64 lives per seed, order, test and choice rule. `rise` and `fall` are signed cap shifts when the frequency of change rises or falls. `both` counts lives with both shifts in the expected directions. `random_placement` is the retrospective cost of permuting caps. [Comparisons](compare_lifetime.py) aggregate the paired results.
* [Paths](lifetime-paths.csv) give eight-job averages for the [chart](plot_lifetime.py). The [tests](test_lifetime.py) check the jobs, scalar and batch decisions, access to bills, rolling windows, permutations and fixed controls.

[Back to R-Equus](README.md)
