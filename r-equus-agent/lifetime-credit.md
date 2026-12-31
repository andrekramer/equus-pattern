# Which discount deserves credit?

**Norm learned more from the occasions when the caps disagreed.** It adjusted its discount in both directions in 61.38% of fresh lives, up from 49.26% with the [previous 48-job learner](lifetime.md) on the same jobs. It saved 0.049 nats per job over that learner. The best fixed cap for each hand still cost 0.072 nats less.

The cap limits how much earlier success Norm keeps before counting a new report. Zero means the strongest discount. Two lets more confidence accumulate. Norm chooses once before each job of twelve decisions. It knows the cues and receives a noisy pass or miss for each answer it gives.

## Two misses in one job

Take job 27 from the first quiet-first life of hand 840000. Norm chose cap 2 and started at half. Given this same choice, the old learner would record two misses against cap 2. But what did each miss tell Norm about that choice?

![The first miss follows a unanimous hold. On decision six cap 0 would reopen while caps 1 and 2 hold and receive a miss. Cap 1 would reopen on decision seven. Only cap 2 remains.](lifetime-credit.svg)

* **Decision 1.** Every cap would have held half. The miss changes the balances inside the hand. It gives no reason to prefer one cap over another.
* **Decision 6.** Cap 0 would have reopened. Caps 1 and 2 still agree, so both take the same charge for the miss. Norm has no report for reopening.
* **Decisions 7–12.** Cap 1 would have reopened on the seventh cue. Only cap 2 has followed the actual path all the way. Its six passes count towards the consequences of that choice.

Norm can do this with one hand and two extra balances, marking which caps remain. It compares the next answers **before** receiving each report. Once an alternative would have acted differently, Norm stops following it for this job. Even if the answers later coincide, the intervening reports are missing.

Across 3,145,728 jobs, at least one decision differed in **28.16%** of jobs. That happened in 19.10% of quiet jobs and 37.21% of changeable jobs. Just **13.96% of all decisions** fell at or after the first disagreement. Five of the 64 hands never showed a disagreement on these lives.

## How well can Norm tell the caps apart?

We first gave three ways of scoring credit exactly the same observations. For this check alone we marked the start of each spell. Draw caps uniformly for 48 jobs. Estimate the differences between their mean bills. Then use the lowest estimate to pick a cap for the next 80 jobs, averaging ties.

| How Norm counts the reports | Mean squared error in bill differences | Saving on the next 80 jobs, nats per job vs uniform |
|---|---:|---:|
| Whole job charged to the chosen cap | 0.18966 | 0.1258 |
| Chosen cap from the first disagreement | 0.02731 | 0.2133 |
| Share each report among caps still following the same path | **0.01493** | **0.2311** |

The scorer could replay all caps and check the three pairwise estimates against the actual differences on those 48 jobs. Sharing reduced the mean squared error by **92.1%** against the whole-job score. It also saved an extra 0.1053 nats per subsequent job (0.0857 to 0.1249). The 80-job comparison excludes the cost of trying the caps and uses known boundaries.

## Did it pay during a lifetime?

Now remove the boundary signal. Keep the [same hands](lifetime-rules.csv) for 384 jobs, in three spells of 128. Quiet jobs keep the same target throughout. In a changeable spell each job has a 75% chance of a hidden swap. Norm starts with no experience of the caps, remembers the last 48 jobs across boundaries and keeps exploring. Every job counts.

| How the cap is chosen | Both adjustments in one life | Cost per job, nats |
|---|---:|---:|
| Whole job, weighted | 40.22% | 3.7795 |
| From the first disagreement, weighted | 57.70% | 3.7086 |
| Shared credit, weighted | **61.38%** | **3.6888** |
| Previous learner, mean of whole bills | 49.26% | 3.7379 |
| Previous learner, mean counting misses only from disagreement | 60.97% | 3.7052 |
| Six-bit miss history | 21.88% | 3.6138 |
| Best fixed cap per hand in hindsight | — | 3.6168 |
| Separately trained fixed gate | — | 3.6163 |

The three weighted rules use the same lottery and differ only in credit. The [planned comparison](lifetime-credit-protocol.md) gave a saving of **0.0907 nats per job** for shared over whole (0.0693 to 0.1122). Sharing with a second cap while it still agreed saved 0.0198 (0.0107 to 0.0289) over charging the chosen cap alone from the first disagreement.

Even the old learner saved 0.0327 (0.0259 to 0.0395) just by leaving out earlier misses. The full change to shared credit saved 0.0491 (0.0378 to 0.0605) over the old learner. The old rule tries missing caps first and compares sample means. The new rule weights each report by the chance of seeing that path. The full saving includes both changes.

| Order | Mean cap at end of first spell | Second | Third |
|---|---:|---:|---:|
| Quiet → changeable → quiet | 1.13 | 0.65 | 1.14 |
| Changeable → quiet → changeable | 0.67 | 1.12 | 0.65 |

Comparing the last 32 jobs of each spell, the mean cap fell by 0.472 as changes became frequent and rose by 0.466 when they subsided. Both happened strictly in the expected direction in **5,028 of 8,192 lives**. Shuffling the same whole jobs and starting the learner afresh gave 31.62% with both movements. The difference was 29.76 percentage points (25.54 to 33.99).

## Where did the fixed cap still win?

We broke down the result by spell after seeing the totals. Choose the cheapest **single** cap for each hand across both orders in hindsight. Keep that cap in both rows.

| Spell | Best fixed cap, nats per job | Shared credit | Extra cost of sharing |
|---|---:|---:|---:|
| Quiet | 2.1070 | 2.0334 | −0.0736 |
| Changeable | 5.1266 | 5.3442 | +0.2177 |
| Both equally | 3.6168 | 3.6888 | **+0.0720** |

Norm gained in quiet spells. It gave back nearly three times as much in changeable spells. The extra cost overall was 0.0543 to 0.0898 nats per job on the paired interval. The separately trained fixed gate also beat shared credit by 0.0725 (0.0395 to 0.1055).

The [timing comparison](lifetime.md#was-there-value-in-the-timing) helps explain how a better learner could still lose. Place the same counts of each cap randomly within each life and they cost 0.1483 more than the best fixed cap. Norm's timing recovered 0.0763 (0.0611 to 0.0914). That leaves 0.0720. This calculation cannot separate the cost of exploration from slow adjustment or mistakes in the rankings.

The advantage over the previous learner survived both controls. With the [balanced change law](discount-protocol.md#a-hidden-change-during-practice) it saved 0.0235 nats per job. With momentum in place of consecutive cues it saved 0.0373. It still paid more than its best fixed cap in both.

## Why the comparison works

The idea comes from [Four Beats decision credit](../four-beats/decision-credit-protocol.md). Here the identity of the alternatives that still agree can change **within** a job.

Let $p_i$ be the probability of drawing cap $i$ before the job. At decision $t$ let $C_t$ contain every cap that would have made all the same decisions so far, including this one. Write $Y_t=1$ for a miss and $0$ for a pass. Give each surviving cap the following cost, and the others zero.

$$
\frac{Y_t-1/12}{\sum_{j\in C_t}p_j}
$$

When all agree, the amount cancels in every comparison. The reference rate of one miss per job is a design choice. Lower scores win. Each weighted rule picks the lowest total, breaking ties uniformly. It plays that cap with probability 0.9 and gives each other cap 0.05. It stores two score differences per job for 48 jobs. We charged neither learner for its memory. The [protocol](lifetime-credit-protocol.md) gives the exact probabilities after averaging over ties.

Fix the job, cues and report coins. For any cap $i$, the chance of drawing a cap with its decision history through $t$ is exactly the denominator for that history. Every such draw gives the same report $Y_{i,t}$. Multiplying the charge by its probability leaves $Y_{i,t}-1/12$. Subtract two caps and sum over decisions. **The expected score difference equals the difference in their complete miss totals**, even though Norm sees only one path.

The [bill rule](learn_norm.py) makes the miss probability $0.05+0.90\,D_{\mathrm{KL}}(k\Vert q)/\log 100$. Averaging over report coins therefore makes the expected difference in bills proportional to the expected difference in the hand's [Four Equations cost](feedback-price.md#where-the-four-equations-enter). This explains the direction of the comparison. The size of the error reduction and the saving in play are empirical.

Norm learned which cap to favour. We supplied the caps, the test of agreement and the credit rule. The remaining question is whether it can avoid expensive trials of a high cap once the evidence for a stronger discount is good, while still noticing when the world settles.

The [adaptive-confidence experiment](adaptive-confidence.md) let Norm learn when to trust a shorter record. In the primary test it beat both fixed benchmarks. Keeping exploration at 2% did slightly better than raising it when the memories disagreed.

## What Lean proves

For a fixed job let $M_i$ be the number of misses if cap $i$ played the whole job. Write $S_i(a)$ for the score Norm gives $i$ from the single path observed when it draws $a$. The [Lean proof](../lean/Equus/DecisionCredit.lean) gives

$$
\sum_a p_a \bigl(S_i(a)-S_j(a)\bigr) = M_i-M_j.
$$

The lottery may depend on previous jobs. We hold it fixed for this job and average over **one draw** at the start. Any two caps issuing the same answers up to a decision must receive the same reports up to that point. The fixed report coins ensure this in the experiment.

* `survives_iff` proves that checking each new answer against the observed history keeps exactly the caps whose separate replays would have produced that history. The score takes the chosen history and the known rules. Only the replay has access to the function that generates reports.
* `expected_difference` proves the identity for all three weighted rules, any finite set of caps, any finite horizon and any common fixed baseline, with positive probability for each cap. `norm_shared` specialises it to three caps, twelve decisions and a baseline of $1/12$. Dropping unanimous charges preserves the differences.
* `expected_difference_of_covered` and `shared_covered_iff` go further. Under shared credit it suffices that each of the two complete paths being compared has positive probability. Another cap can supply that probability by following the very same path.

In the [four-decision check](../lean/CheckDecisionCredit.lean), cap 2 has two misses and cap 1 has three. Drawing cap 2 gives a score difference of $-10$. Averaging over the lottery gives exactly $-1$. An unbiased comparison can still be noisy on a single job.

The checks also remove cap 2 from the lottery. Cap 1 represents it for two decisions. They part company on the third. A separate example shows what can go wrong when a path is unreachable. The expected score difference is zero while the hidden difference is one miss. Norm generally cannot know before the job which alternatives will agree throughout.

To check the proof and examples from the repository root, run

~~~sh
cd lean
lake build Equus
lake env lean CheckDecisionCredit.lean
~~~

## Reproduce

The [protocol](lifetime-credit-protocol.md) fixes the comparisons and fresh streams. Each of 64 frozen hands played 64 lives in each order. We paired methods within seed, averaged the orders equally and used the mean difference ± two standard errors across the 64 seeds for approximate 95% intervals. These are fresh lives of existing hands.

From the repository root with Python and NumPy available (recorded with 3.12.3 and 2.5.5), run

~~~sh
cd r-equus-agent
python3 -B -m unittest discover
out=$(mktemp -d)
python3 -B evaluate_credit.py "$out"
cmp "$out/lifetime-credit-probe.csv" lifetime-credit-probe.csv
cmp "$out/lifetime-credit-scores.csv" lifetime-credit-scores.csv
python3 -B compare_credit.py
python3 -B plot_credit.py | diff - lifetime-credit.svg
~~~

* The [replay](evaluate_credit.py) writes the [uniform trial results](lifetime-credit-probe.csv) and [lifetime scores](lifetime-credit-scores.csv). The [comparisons](compare_credit.py) report both orders and the controls.
* The [tests](test_credit.py) check the observations against a single hand, the score identity, access to reports, timing and paired results. The [illustration](plot_credit.py) replays the first 27 choices.

[Back to R-Equus](README.md)
