# Can Norm protect a successful half without slowing recovery?

**Norm learned to protect half for longer. It paid for that protection when the job changed.** Adding three bits for earlier feedback raised the chance of staying at half for 60 fair decisions from **15.21% to 39.65%**. When blue took over, the mean wait for sustained recovery rose from **1.18 to 2.60 decisions**.

![The two gates with a balance of past reports stayed at half more often and took longer to recover than their counterparts with only the latest report.](four-way.svg)

## Give both copies the same surprise

Start at even odds. For 60 decisions the job really does call for half. Now copy the learner, including all pending objections and the last report. Give both copies a blue cue. One job stays fair. In the other, blue takes over and stays. Each copy acts **before** receiving its next report. Its first action must be identical in the two worlds.

The [protocol](four-way-protocol.md) keeps the [earlier practice task](learn-norm-protocol.md). Each job lasts all 12 decisions of a practice run. Selection only counts the noisy misses the hand actually earns. We test what transfers to a change within a longer run. The settings stay fixed during the test.

Each gate remembers the latest report. We varied how it counts cues and whether it also remembers a balance of earlier passes and misses. A positive balance can make the hand harder or easier to reopen. Selection chooses the direction and strength. We supplied the counters and the ability to reopen.

## All histories count

We trained 64 independent populations per family on fresh seeds, sharing practice jobs across families. Each frozen winner faced 1,024 new paired histories for each start. This gives 65,536 forks per family at each age. The figures below are simulation estimates. We count the decisions before the final uninterrupted blue majority. It must last at least three decisions, otherwise the wait is 12.

| Gate | Held all 60 | Away from half in 60 | Held next 12 if fair | Steady KL | Recovered if blue | Wait | Switch KL |
|---|---:|---:|---:|---:|---:|---:|---:|
| Run | 15.21% | 32.65 | 10.28% | 4.36 | 98.39% | 1.18 | 3.41 |
| Momentum | 20.56% | 30.96 | 15.80% | 3.50 | 96.99% | 1.63 | 3.70 |
| Run + balance | 39.65% | 22.21 | 33.98% | 3.28 | 94.64% | 2.60 | 5.82 |
| Momentum + balance | 40.48% | 21.82 | 34.81% | 2.89 | 94.37% | 2.63 | 5.42 |

Both KL columns sum $D_{\rm KL}(k\Vert q)$ in nats over the 12 decisions after copying. A hand can already be away from half at the fork. The run gate spent 12.76 nats during the 60 quiet decisions, compared with 8.73 with a balance. Charging another 0.01 nat per hold or release brings those totals to 13.22 and 9.24. The charged steady and switch costs are 4.44 and 3.51 for the run gate, 3.38 and 5.92 with the balance.

The primary comparison was run + balance against run. Protection improved in 53 of 64 seed pairs. **All 64 took longer to recover on average.** The paired gain was 24.44 percentage points (approximate 95% interval 19.58 to 29.30). The extra wait was 1.42 decisions (1.19 to 1.65), well above the quarter-decision allowance. Adding the balance to momentum gained 19.92 points and cost 1.00 decision. The 64 independent seed pairs supply the uncertainty estimate.

## Was the quicker hand already wrong?

Often. A gate that has already wandered into blue can look quick when blue becomes correct. Restrict the comparison to hands that held throughout the quiet spell.

| Gate | Reached the fork at half throughout | Held another 12 if fair | Wait if blue |
|---|---:|---:|---:|
| Run | 15.21% | 67.60% | 3.24 |
| Momentum | 20.56% | 76.84% | 4.11 |
| Run + balance | 39.65% | 85.70% | 4.79 |
| Momentum + balance | 40.48% | 85.98% | 4.83 |

These groups differ. In a further check, keep the **8,457 identical histories on which both run gates held half throughout**. With earlier feedback, continued protection rose from 67.51% to 82.71%. Recovery still took 4.54 decisions against 3.24. The trade persists even when both hands start the surprise in the right place.

Clear just the balance at the fork and let it build again. Among the run + balance survivors, continued protection falls from 85.70% to 73.68% and the wait falls from 4.79 to 3.52. Clearing the score is an intervention by the experimenter. Norm has no signal telling it when to do this.

## What did the extra bits buy?

| Fraction holding throughout | 12 fair ticks | 24 | 60 | 120 |
|---|---:|---:|---:|---:|
| Run | 71.39% | 48.12% | 15.21% | 2.27% |
| Run + clock | 72.71% | 53.11% | 26.13% | 11.87% |
| Run + balance | 80.57% | 66.45% | 39.65% | 19.29% |
| Momentum | 71.62% | 50.55% | 20.56% | 6.29% |
| Momentum + clock | 75.65% | 56.90% | 26.13% | 8.56% |
| Momentum + balance | 80.92% | 67.11% | 40.48% | 19.73% |

The clock counts holds, reaching its ceiling at three. It helped, though both balances kept more hands at half. Spending the spare bits on a longer run or finer momentum gave 16.18% and 22.28% at 60 ticks. The [previous winners](learn-norm.md) gave 14.63% on these simulations, close to [14.50% by exact propagation](two-timescales.md#what-the-present-gate-forgets).

**Change one earlier report.** Give the hand red, blue, red, blue. Compare pass–pass–miss with pass–miss–miss before the fourth cue. The latest report, age and cues agree. Of the 64 run + balance winners, 54 held to this point under both histories. Of those, 31 held after the first history but reopened after the second. The other 23 held both times. With three misses, only six made it to this comparison under both histories. Many had already acted.

At half, 58 of 64 run + balance winners and 61 of 64 momentum + balance winners gave past success positive weight. The rest ignored the score. The [matched replays](compare_four_way.py) show why a learned setting alone tells us little about when the gate actually uses it.

## The price of forgetting the balance

The fork above gives old and new jobs identical pasts by construction. To see when earlier reports tell us something about the **current** job, go back to the original mixture of fair, red and blue jobs starting at half.

At decision four, match hands that held throughout by all four cues and the last report. Within each group, ask whether different balances make opposite actions cheaper. Try both actions once, then resume the same frozen gate. Each action generates its own future reports. The [calculation](price_four_way.py) sums over the finite histories, including the hidden jobs, and checks the [nested records identity](nested-records.md#nested-records). Weight groups by how often the gate reaches them.

| Gate and scoring horizon | Best short record | Best with balance | Available saving | Learned cost | Learned saving |
|---|---:|---:|---:|---:|---:|
| Run + balance, tick 4 only | 0.1337 | 0.1259 | 0.0078 | 0.1843 | −0.0507 |
| Run + balance, through 12 | 0.8910 | 0.8790 | 0.0120 | 0.9137 | −0.0227 |
| Momentum + balance, tick 4 only | 0.1390 | 0.1286 | 0.0104 | 0.1864 | −0.0474 |
| Momentum + balance, through 12 | 0.9059 | 0.8926 | 0.0132 | 0.9211 | −0.0153 |

All entries are nats conditional on reaching decision four at half, which happened 81.49% and 82.77% of the time respectively. Through tick 12, the run + balance gate encountered a group with a strict reversal 25.87% of the time. The clock had zero additional value once age was given.

**A useful distinction can still be used poorly.** The best short choice has the full cue sequence, exact conditional costs and freedom to choose separately in each group. The trained gate has a compressed record and a threshold. In an extra check we hid the balance from that threshold only on decision four, preserving it for later use. Reading it saved the run gate 0.1263 nats through tick 12 against its own rule with the input set to zero. That comparison starts from a weaker choice than the best short rule, so it can exceed the 0.0120 nat price.

## Which mistakes matter?

For the 12 decisions after tick 60, compare the run + balance gate with the best mixture of simpler rules under two budgets. Pick one rule before the quiet spell. We include the earlier winners, the longer and finer cue records, holding, the original and softened R-rules and running averages. Each objective gets its own [mixture](compare_four_way.py). These comparisons use the test averages.

| Limit on the steady branch | Balance wait | Reference wait | Balance switch KL | Reference switch KL |
|---|---:|---:|---:|---:|
| At most 66.02% ever away from half | 2.60 | 3.87 | 5.82 | 7.02 |
| At most 3.28 nats | 2.60 | 0.75 | 5.82 | 2.55 |

At equal risk of leaving half, the balance offers a better trade than these mixtures. Including the two clocks improves the reference to 3.55 decisions and 6.79 nats. At equal steady cost, a softened hand can move away from half often by small amounts and still respond quickly. Preserving an exact half and keeping expected error low are different goals.

The same tension appears at 99% red. Adding the balance to the run gate cut the risk of ever favouring blue on steady red after the fork from 5.89% to 0.43%. The wait after a real switch rose from 1.53 to 2.86 decisions. From certainty, the risks were 6.15% and 0.45%, with waits of 1.49 and 2.79 respectively.

## What happened when practice included changes?

Practice rewarded finding a job that stayed fixed for 12 decisions. Earlier successes were useful evidence about that job. We then asked the same rule to cope with a change it had never practised. The [follow-up](discount.md) varied the chance of a change during practice while keeping the memory budget and held-out forks fixed. In more changeable jobs, selection favoured carrying less credit forward. Giving a miss its own discount offered no clear advantage over learning one limit for both reports.

## Reproduce

The [protocol](four-way-protocol.md) fixes the search and primary comparisons. The [trainer](four_way.py) used 57,344 candidate runs per seed and family. The [frozen replay](evaluate_four_way.py) and [tests](test_four_way.py) use Python and NumPy. The recorded run used Python 3.12.3 and NumPy 2.5.5. From the repository root, use a shell with NumPy available.

~~~sh
cd r-equus-agent
python3 -B -m unittest discover
python3 -B four_way.py | diff - four-way-rules.csv
out=$(mktemp -d)
python3 -B evaluate_four_way.py "$out"
diff "$out/four-way.csv" four-way.csv
diff "$out/four-way-pairs.csv" four-way-pairs.csv
python3 -B price_four_way.py | diff - four-way-price.csv
python3 -B compare_four_way.py
python3 -B plot_four_way.py | diff - four-way.svg
~~~

* [Rules](four-way-rules.csv) give thresholds and gains. [Scores](four-way.csv) separate the quiet spell, steady continuation and switch. `sample=kept` conditions on survival. `reach` gives the denominator as a fraction. The reset column identifies the field cleared at the fork. `updates` includes turns on release and `resets` counts releases from a settled colour.
* [Paired scores](four-way-pairs.csv) use the seed in the sample column at age 60 from half. The old winners are indexed in order against the fresh test streams.
* [Fourth-decision costs](four-way-price.csv) store probability-weighted contributions. Sum each column over seeds and divide by summed reach for that family and horizon. `reversal_mass` counts groups with a strictly positive price. `readout_saving` compares the learned action with hiding the score at this choice alone.

[Back to R-Equus](README.md)
