# Can Norm learn when to discount its own confidence?

**Norm learned to carry less success forward when changes were frequent. We found little evidence that it gained by waiting for a miss to do so.**

Give Norm one setting for how much earlier success to keep. With a steady job, only **2 of 64** winners chose to clear old positive credit on every report. When the job changed in three quarters of practice runs, **49 of 64** chose to clear it.

Now let Norm choose separately after a pass and a miss. We expected more winners to keep their confidence after a pass and shed it after a miss. At the highest change rate just **9 of 64** chose a lower limit after a miss, down from 13 with steady jobs. **33 of 64** set both limits to zero.

![Of 64 gates counting cue runs, the number clearing earlier positive credit on either report rose from 1 to 33. The number choosing a lower limit specifically after a miss went from 13 to 9.](discount.svg)

## What the gate could learn

The [previous four-way experiment](four-way.md) gave Norm a small balance of passes and misses. A hand that had served it well stayed at half for longer, then took longer to recover when blue took over. In practice the job had always stayed fixed.

This time the job could change once, after 3 to 8 of the 12 practice decisions. No announcement. No reset. The next cue came from the new job. The bill available for that choice still described the previous one.

We kept the angle, cue record, latest bill and three-bit balance. After a hold, first discount the balance as before. Limit the old positive credit to 0, 1 or 2. Then count the new pass or miss. At maximum confidence, a miss leaves the balance at −1, 0 or +1 respectively. Even a zero limit preserves the latest report and allows earlier failures to accumulate.

The [protocol](discount-protocol.md) compares the latest report alone, the original balance, one learned limit and two learned limits. We repeated all four with consecutive cue runs and with damped momentum. Unless stated otherwise, the results below and the opening figures refer to cue runs. Across 64 fresh seeds per condition, selection saw only realised misses. Each winner kept its settings in all tests. A gate could respond to its reports during a run. It was never told the chance of a change.

## Did the timing pay?

We froze the winners and played 2,048 fresh runs per seed at each change rate. These are average costs in nats over 12 decisions when practice and test conditions match. Lower is better. The rows use different mixtures of jobs, so compare rules **across a row**.

| Chance of one change | Latest report | Original balance | One limit | Separate limits |
|---|---:|---:|---:|---:|
| 0% | 1.997 | 1.789 | 1.778 | 1.793 |
| 25% | 3.156 | 3.139 | 3.088 | 3.102 |
| 50% | 4.108 | 4.142 | 4.080 | 4.046 |
| 75% | 4.835 | 4.916 | 4.796 | 4.780 |
| 50% balanced | 4.004 | 3.973 | 3.861 | 3.826 |

At 75%, giving the run gate one learned limit saved **0.120 nats** against retraining the original balance (approximate 95% paired interval 0.069 to 0.171). Two limits saved a further **0.016 nats** against one (−0.040 to 0.072). With momentum the extra saving was also 0.016 (−0.006 to 0.039). Neither comparison establishes an advantage for separate limits. All intervals use the 64 independent seed pairs.

Some winners did use the distinction. Take the winners with two limits and force the miss limit to equal the pass limit. Leave the latest bill and all other settings alone. With 25% change practice this altered at least one issued probability in 7.68% of fresh runs and raised cost by 0.117 nats. With 75% change practice the corresponding figures were 1.69% and 0.051 nats. This tests how much a particular winner relies on its two settings. Training a one-limit gate from scratch also lets it adjust its other settings.

As a further check, restore the original discount in the one-limit winners without retraining their thresholds. At 75% this raised cost by 0.618 nats. The smaller saving of 0.120 above is the comparison that allows the old gate to adjust its other settings too.

## Catch the hand in the act

Start at half. Give both copies red, blue, red, blue. Let the hand pass three times and then miss. One copy uses its learned miss limit and the other uses its pass limit on that miss. Both still know they missed. Now give them another blue.

| Change in practice | Held to the comparison | Lower threshold after discounting | Extra releases on blue | Releases avoided |
|---|---:|---:|---:|---:|
| 0% | 64 | 13 | 6 | 19 |
| 25% | 63 | 12 | 10 | 1 |
| 50% | 51 | 6 | 2 | 0 |
| 75% | 35 | 2 | 1 | 0 |
| 50% balanced | 63 | 18 | 14 | 0 |

Counts are out of 64 run-based winners. At 75%, **26 already reopened half on the first cue**. They had received no feedback at all. Only one extra release on the fifth cue came from applying a different limit to the miss. With momentum, 25 reached this comparison and there were no extra releases.

## Did the job mix explain it?

Initially three quarters of jobs suit the starting hand. An ordinary swap takes an aligned job away and brings a misaligned one back. With a 50% chance of swapping, half the jobs end aligned. In the balanced control, we swap one third of aligned jobs and all misaligned jobs. Half the runs still change, but three quarters are aligned at every tick in expectation.

Even here, **40 of 64** one-limit winners cleared old credit, against 2 with steady jobs. The learned common limit saved 0.112 nats over the original balance. The extra saving from separate limits was 0.035 (−0.012 to 0.082). The control also changes which direction a swap takes. The two 50% experiments show why the headline change rate alone cannot describe the pressure to reopen.

## Back to the same surprise

Use the [previous test histories](four-way-protocol.md#practice-and-transfer). Start fair, wait 60 decisions and copy the whole state. Both copies see blue. One job stays fair and one turns blue for 12 decisions. Here are the run gates with separate limits, including hands that left half early.

| Practice | Held half throughout 60 | Cost over 60 | Next 12 fair, cost | Blue recovery wait | Next 12 blue, cost |
|---|---:|---:|---:|---:|---:|
| 0% | 39.10% | 8.55 | 3.20 | 2.44 | 5.42 |
| 25% | 9.39% | 14.12 | 4.22 | 1.30 | 3.24 |
| 50% | 0.07% | 18.17 | 4.16 | 1.43 | 2.98 |
| 75% | 0 observed | 18.42 | 3.88 | 1.68 | 3.02 |
| 50% balanced | 9.49% | 12.22 | 3.65 | 1.80 | 3.36 |

The wait counts decisions before a final blue majority lasting at least three ticks. Failure costs 12. Training at 75% instead of 0% shortened the mean wait by **0.76 decisions**, but added **9.87 nats** during the quiet spell. On the 75% winners, tying the limits changed the mean wait by just **0.003 decisions** (−0.027 to 0.033).

Were the faster gates already away from half? Among 65,536 paired quiet histories we saw **none** where both the 0% and 75% winners held half throughout. We therefore [summed the probabilities](discount_exact.py) of the surviving states and their continuations. Until either gate moves, both issue half, so a shared bill coin gives both the same report. After the fork we follow each gate's own decisions and bills.

For this cohort the chance of both surviving was about **one in 7.5 million**. Conditional on those rare histories, the 75% winners took 2.38 decisions to recover against 4.26 for the 0% winners. When the job stayed fair, only 6.27% protected half for another 12 decisions against 82.54%. That comparison describes an exceptionally small part of the population.

## What this leaves open

Selection adapted to the practice environment. On fresh runs with a 75% chance of a change, the 75% winners spent 4.78 nats against 6.84 for the 0% winners. On fresh steady jobs the ranking reversed, 2.66 against 1.79.

The most promising setting for a further test is one where the hand still accumulates successes and sometimes has a reason to doubt them. In the balanced condition 14 of 64 run gates actually changed the fifth decision in response to the miss limit. Here we selected a different population for each environment. In the [lifetime experiment](lifetime.md), one learner carries experience across jobs as the frequency of change rises and falls. It learns to revise its discount, though the timing benefit falls short of the cost of the choices it tries.

## Reproduce

Use Python with NumPy. The recorded run used Python 3.12.3 and NumPy 2.5.5. The [trainer](train_discount.py) shares the [four-way simulator](four_way.py). The [evaluation](evaluate_discount.py) pairs new training seeds 830000–830063 with the previous test streams in order. The [tests](test_discount.py) compare scalar and batched decisions, check the switch laws and enumerate short histories independently.

From the repository root, in a shell with NumPy available, write the replay to a fresh directory.

~~~sh
cd r-equus-agent
python3 -B -m unittest discover
out=$(mktemp -d)
python3 -B train_discount.py > "$out/discount-rules.csv"
python3 -B evaluate_discount.py "$out" --rules "$out/discount-rules.csv"
for table in rules transfer probes forks pairs common
do
    cmp "$out/discount-$table.csv" "discount-$table.csv"
done
python3 -B compare_discount.py
python3 -B plot_discount.py | diff - discount.svg
~~~

* [Rules](discount-rules.csv) and [fresh costs](discount-transfer.csv) give one row per winner, with a test column per environment in the cost table. The extra `tied` rows replace the learned miss cap with the pass cap. The additional `restored` check sets the common cap to two.
* [Probes](discount-probes.csv) give the matched cue comparison and fraction of fresh runs with any changed output after tying. [All forks](discount-forks.csv) include both red starts, all five ages and results conditional on survival where observed. [Pairs](discount-pairs.csv) give the individual seed means at half after 60 ticks.
* [Common histories](discount-common.csv) give per-seed probabilities from finite-state propagation with floating point weights. Sum `kept_mass` or `delay_mass` and divide by summed `common` within each gate and practice condition. [Comparisons](compare_discount.py) report paired intervals and transfer between environments.

[Back to R-Equus](README.md)
