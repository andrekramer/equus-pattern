# What can a learner still answer after it forgets?

12 December 2026 · Equus and Advaita · Round assessment

One Advaita prediction fell from **51.54% to 45.98%** with no new observations. It crossed the decision threshold because recent evidence for one outcome faded faster than older evidence for its opposite. A record of the vote alone would have hidden that possibility.

This round asks what must survive for a later judgement. It covers a [mathematical result](../lean/README.md#when-the-question-changes), a new controlled continuation of Advaita Agent's native learner and a retrospective audit of its separate Reflect study. The [protocol](protocol.md) describes the scope. Earlier results were known when these questions were chosen.

## 1. What changes during silence?

A cell in Advaita has fast and slow banks. In each bank take the weighted evidence for outcome one minus the evidence for zero. Call the two signed margins $f$ and $s$. With equal priors the present choice depends on the sign of their sum. Without labels, commands or reviews, the choice after $h$ ticks depends on the sign of

$$
2^{-h/64} f + 2^{-h/1024} s.
$$

Keep the sum and the **contrast** $f-s$. Together they recover both margins and hence the direction at any known delay. The contrast records which side has the more persistent support. For instance, exchange 18 successes in 20 fast observations and 2 in 20 slow observations between the banks. Both allocations produce a half today, with the same total strength. After 64 ticks their margins are −7.322 and +7.322. Equal decay removes this difference.

The [Lean result](../lean/Equus/ChangingQuestions.lean) establishes that unequal weights give a blind spot, and the extra dimension is necessary and sufficient for exact sign decisions over unrestricted real margins. This is one concrete role for an Equus pair. The experiment uses the native evidence banks as the reference. A sum and contrast alone cannot recover the numerical probability without the relevant masses, or simulate future changes to cell membership.

### Native continuation

I reconstructed the 120 labelled paths to tick 640 from Advaita's cell-duration confirmation. A clone reproduced the first recorded ordinary prediction in each case to within $10^{-10}$. The test branch received 64 empty ticks with unchanged cell meanings. For each path I tested the previously selected local and composite targets, including targets where the original controller declined to act.

| History | Targets | Banks favoured opposite outcomes | Direction reversed | Errors with sum and contrast |
|---|---:|---:|---:|---:|
| Stable | 48 | 0 | 0 | 0 |
| Misleading burst | 48 | 37 | 0 | 0 |
| Lasting change | 48 | 46 | 9 | 0 |
| Repeated change | 48 | 46 | 9 | 0 |
| Change of form | 48 | 6 | 1 | 0 |
| Total | 240 | 135 | 19 | 0 |

The lasting and repeated histories share a prefix. Counting identical checkpoint bytes, channel and cell membership just once leaves **10 reversals in 192 distinct targets across 96 checkpoints**. The 12 environments, proposal draws and targets are related. These counts describe the selected cases. They are not independent estimates of how often a learner changes its mind.

The opening example is environment 3301, proposal 3301, lasting change, channel 1, member 0. Its fast margin was +8.675 and slow margin −7.373. The 64-tick gap halved the fast margin while leaving about 96% of the slow one. No ties occurred. The largest absolute error reconstructing a margin was below $8\times10^{-14}$.

The finding concerns **prediction of the learner's own future judgement**. A reversal could be appropriate. No new label established whether it was right. Also, the pooled comparator simply kept today's direction. The impossibility for all real histories follows from the proof, independently of how a predictor might fit these finite cases.

[Native replay](native.py) · [Recorded measurements](native.json)

## 2. Can a reviewer change the standard?

Reflect compares policies for deciding when to check a sensor against a reference. Its evaluator can see the physical truth. The learner sees only its chosen observations. I reconstructed all 300,000 main decisions from the 1,000 paired episodes and checked the loss, probe count, charged loss and confidently wrong steps against the saved metrics. The selected recovery cases are excluded.

For each episode define three measured quantities.

* $L$ is total predictive log loss on independent physical bits, in bits.
* $P$ counts paid reference checks.
* $W$ counts steps assigning at least 90% posterior probability to an incorrect change cause. Before a change either cause counts. After a change only the opposite cause counts. This retains Reflect's convention.

The original score is $C=L+0.25P$, lower being better. Imagine an evaluator later deciding that high confidence in the wrong explanation matters independently of predictive loss. What would it cost to reconsider the same behaviour under $C+\lambda W$?

| Archived quantities | Later comparisons possible |
|---|---|
| $C$ alone | Original ranking and positive rescalings |
| $C,W$ | Any weight on confident mistakes at the original probe price |
| $C,P$ | Any probe price, including zero |
| $C,P,W$ | Both changes together, including reconstruction of $L$ |

For any pair of policies the input to the theorem is the vector of **differences** in $(L,P,W)$. The old row is $(1,0.25,0)$. The rows for a positive penalty and for a free probe add one independent direction each. That calculation concerns continuous records for arbitrary real score differences. The measured counts here are discrete and limited. It is a design guide, not a bit bound on these files. The original archive already includes all three quantities.

### Fixed decisions, different valuations

| Policy | Mean loss $L$ | Checks $P$ | Wrong steps $W$ | Original score $C$ |
|---|---:|---:|---:|---:|
| Adaptive | 78.618 | 2.257 | 0.653 | 79.182 |
| Compulsory rechecking | 76.416 | 10.890 | 0.334 | 79.139 |
| Future-value planner | 76.676 | 2.345 | 0.656 | 77.262 |

The table below subtracts compulsory rechecking from planning, per 100-step episode. Negative differences favour planning. The intervals are descriptive paired means plus or minus 1.96 standard errors. Costs are illustrative. A change in the charge does not change any action already taken.

| Standard | Mean difference | Descriptive 95% interval | Episodes changing preference from original |
|---|---:|---:|---:|
| Original | −1.877 | [−2.370, −1.384] | 0 |
| Add 1 bit per wrong step | −1.555 | [−2.438, −0.672] | 2 |
| Add 10 bits per wrong step | +1.343 | [−3.175, +5.861] | 5 |
| Remove the probe price | +0.259 | [−0.233, +0.752] | 390 |

**The mean changes sides while most episode preferences stay put.** At the 10-bit charge, planning still wins in 892 of 1,000 episodes. The wrong-step counts tie in 942 episodes. The estimated difference in wrong steps is +0.322 with interval [−0.084, +0.728]. The sample means cross at 5.83 bits per step. The denominator is uncertain enough to include zero, so that crossing is unstable. Neither the illustrative charge nor the crossing identifies a desirable safety policy.

### What even a complete observation log cannot settle

Take episode 34. At step 13 the sensor inverted. Exchange that hidden cause for a source reversal at the same step and keep every observation and held-out bit fixed. The probability model gives both assignments positive support. All recorded decisions, beliefs, checks and predictive losses remain identical.

| Hidden cause | Planner wrong steps | Rechecking wrong steps | Fewer wrong steps |
|---|---:|---:|---|
| Sensor inversion, recorded | 0 | 6 | Planner |
| Source reversal, constructed alternative | 79 | 74 | Rechecking |

Across the 875 changed episodes, **30** such exchanges strictly reverse the ordering by wrong steps. These are logical counterexamples to certainty from that record. They do not imply equally likely histories, or a 30-in-875 error rate. Some alternatives can be extremely unlikely. This check preserves a possible observation sequence, not the simulator's fixed random seed.

This distinction matters for safety evaluation. An evaluator that measured $W$ and later discarded it has a retention problem. A learner that only observed noisy bits has a problem of access to evidence. Even perfect recall cannot guarantee recovery of the hidden cause from those bits. If an independent observer can verify the cause later, retaining time-indexed confidence and action records would allow a subsequent audit. If verification is unavailable, estimates should retain their uncertainty.

[Rescoring code](reflect.py) · [Recorded measurements and exact first witness](reflect.json)

## Assessment and stopping point

The strongest result is a test of **which judgements survive a choice of memory**. The native case gives a concrete interpretation of paired opposites. In Reflect the choice of values enters through the questions a reviewer wants to preserve. The four strokes give an architectural reading, while the theorem prices a particular memory obligation. No objective was acquired or revised by a learner in this round.

I would defer a general analysis tool. The next worthwhile question is whether a learner can anticipate that today's preference is fragile and seek an independent observation before committing. A later trial could compare a trigger based on a predicted reversal with a trigger based on present confidence alone, matching the number and price of checks. Judge both on independent outcomes, including the cost of unnecessary checks. Opposing banks alone are a weak trigger in these data, especially during bursts. This proposal remains untested.

## Reproduction

The read-only checks used the sibling repository `advaita-agent` at `d55ec75865b5311c1337d99374faae5e90cc322f`. They use the Python standard library and the existing Advaita source and archives. The native input is `results/cell-duration-confirmation-v1/cases.jsonl.gz`. Reflect uses `reflect/final_round/results-v1/`. The JSON files here include input digests. To use another checkout location, pass its path as the first argument.

Run from the Equus repository root. The Python commands print JSON and compare the results with the saved outputs through the shell. No checkout is modified by the Python checks.

```sh
python3 -B changing-questions/native.py | diff -u changing-questions/native.json -
python3 -B changing-questions/reflect.py | diff -u changing-questions/reflect.json -
cd lean
lake build
```

For a first Lean build, follow the [setup instructions](../lean/README.md#check-the-general-memory-theorem). See also the [protocol](protocol.md).
