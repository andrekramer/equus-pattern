# The price of forgetting feedback

The hand starts at half. The first cue is blue. Norm holds. The second cue is also blue. **What would it cost to forget whether holding passed or missed?**

If we score only the second decision, **nothing**. Norm should reopen either way. If we count the consequences through decision 12, forgetting costs **0.5123 nats** on average. The [learned rules](learn-norm.md) saved **0.5031 nats** of that. The information available at the second blue stayed exactly the same.

![The first report becomes useful for 43 of 64 rules when scoring through tick 7 and for all 64 through tick 8. The learned rules save almost all the available cost by tick 12.](feedback-price.svg)

Each column changes where we stop adding up costs. **We always make the choice at tick 2.** The learner has no clock. The bars show the most it could save by using the report at this decision. The line shows what it actually saved against the best choice without the report. A rule trained for 12 decisions can fare poorly if we stop early.

## One decision we can change

This is a follow-up using the [64 saved winners](learn-norm-rules.csv) from the [Norm experiment](learn-norm-protocol.md). Every winner holds at half on the first blue. At the second blue we try both available actions.

* **Hold** at $k=0.5$ red and keep the count of two blues.
* **Reopen** and let Action turn once on the second blue. That gives $k=0.17518$ red and clears the count.

From tick 3 each copy resumes the same learned rule with the state its own action produced. Each receives fresh reports about its own decisions. The first report is replaced after tick 2 in both copies. The cost of tick 1 is already paid and cancels.

For each rule we find the best common action with the first report erased, the best action for each report, and the choice the rule itself made. We then average over the 64 seeds, retaining repeated winners. Choosing the cheaper action after pooling the rules could give a different answer.

| Costs in nats | Hold after pass | Reopen after pass | Hold after miss | Reopen after miss |
|---|---:|---:|---:|---:|
| Tick 2 alone | 0.4318 | **0.2715** | 1.2913 | **0.3557** |
| Ticks 2–12 | **1.9410** | 2.9546 | 4.8926 | **1.7209** |

Reopening after a miss is cheaper throughout. After a pass, holding first becomes cheaper for 43 winners when we score through tick 7, then for all 64 through tick 8. With the report erased, **every** winner should still reopen through tick 9. Only by tick 11 do all prefer to hold without it.

| Decision at tick 2 | Tick 2 alone | Ticks 2–12 |
|---|---:|---:|
| Best with report erased | 0.2851 | 2.4177 |
| Best with report kept | 0.2851 | 1.9055 |
| Learned rule | 0.4219 | 1.9146 |
| **Price of erasure** | **0** | **0.5123** |
| Saving achieved by the learner | −0.1368 | 0.5031 |

Through tick 12 the price ranges from 0.4335 to 0.5874 nats. **63 of 64** winners take both preferred actions. The exception, seed 710019, requires three blues after a miss. At the second blue it holds either way.

## Why a pass changes the longer decision

Given a half start, the hidden job is fair with probability $3/4$, blue with $1/8$ and red with $1/8$. Their respective chances of a blue cue are $0.5,0.9,0.1$. Two blues occur on **29%** of half starts. Conditioning on them breaks colour symmetry, so we keep the rare red job.

For each job multiply its prior by the probability of two blues and by the probability of the first report at $k=0.5$. The [feedback rule](learn-norm-protocol.md#one-new-observation-after-acting) gives a miss probability of $0.05+0.90\,D_{\rm KL}(k\Vert q)/\log 100$ for hidden target $q$. Normalise over jobs. A pass occurs **83.85%** of the time given the two blues.

| Hidden job | Chance given pass | Chance given miss | Hold, ticks 2–12 | Reopen, ticks 2–12 |
|---|---:|---:|---:|---:|
| Fair | 73.25% | 20.01% | 0.4583 | 3.5743 |
| Blue | 26.42% | 79.01% | 5.9805 | 1.1809 |
| Red | 0.33% | 0.98% | 7.7537 | 7.4332 |

When half is right, disturbing it costs only 0.2291 nats immediately. But reopening lets later fair cues move the hand about. Over the remaining run that disturbance costs an extra **3.1160 nats** on average. A pass makes this the most likely job. A miss makes blue the most likely job, where waiting costs an extra **4.7997 nats**.

These prices are conditional on reaching this particular choice. The [earlier comparison](learn-norm.md#what-did-practice-buy) of two separately trained populations covered all starts and all reports.

## What Lean proves

Let $H_i$ and $R_i$ be expected costs after holding or reopening, including the chosen continuation, given report $i$. Expectations use the same report probabilities in both comparisons. For any finite set of reports, [`GatePrice.lean`](../lean/Equus/GatePrice.lean) proves

$$
\begin{aligned}
V &= \min(\mathbb E H,\mathbb E R)-\mathbb E\min(H,R)\\
  &= \tfrac12\left(\mathbb E\lvert H-R\rvert-\lvert\mathbb E(H-R)\rvert\right)\ge 0.
\end{aligned}
$$

* `erased_minimum` and `informed_minimum` show that both minima are attained even when the gate may randomise between the two actions. `saving_le_price` bounds the saving of any learned gate by $V$.
* `price_formula` gives the second expression. `price_pos_iff` says **forgetting costs something exactly when two possible reports give opposite strict preferences**. A tie or a report of zero probability cannot force the choice to change.
* `pass_miss` gives a way to read the price directly. If holding wins on a pass and reopening wins on a miss, with pass probability $p$, the price is the smaller of the two penalties for always taking the same action.

$$
V=\min\{p(R_{\rm pass}-H_{\rm pass}),\ (1-p)(H_{\rm miss}-R_{\rm miss})\}.
$$

Through tick 12, always reopening wastes 0.8498 nats on passes and always holding wastes 0.5123 on misses, weighted by how often each occurs. The latter is cheaper for every winner.

### Where the Four Equations enter

The [finite-horizon identity](../four-equations/finite-horizon.md#where-an-approximation-pays) says that a policy pays its path KL above the optimal value. In `control_price` the report selects between two whole policies. Subtracting the same optimal value from both costs for a given report leaves the price unchanged. We can therefore price the choice using either total cost or path KL to the optimal Doob law.

For Norm we need a more specific connection. Fix one replay, its hidden target $0<q<1$ and the probabilities $k_t$ it issued. Imagine independent red or blue **scoring draws** with those probabilities. They never feed back into the learner. Give the passive walk red probability $q$ from either state and zero terminal cost. Its optimal value is zero and its Doob law is the passive law. `replay_charge` specialises the Four Equations to give

$$
J-F
= D_{\rm KL}\!\left(\bigotimes_t {\rm Bern}(k_t)\,\middle\Vert\,\bigotimes_t {\rm Bern}(q)\right)
= \sum_t D_{\rm KL}\!\left({\rm Bern}(k_t)\Vert{\rm Bern}(q)\right).
$$

`replay_price` then averages over hidden jobs and future histories under **each action's own probabilities**. The price computed from the sum of charges is exactly the price computed from the scoring paths. The actual cues and reports supply the weights in this average. Their distribution is a different object from the law of the scoring draws.

Lean proves these identities. The numerical tables use floating-point sums over the possible histories. The optimality claim covers one decision with a specified continuation.

### What if Action could issue any probability?

Even at tick 2 alone the report would then be worth **0.03885 nats**. Minimising expected $D_{\rm KL}(k\Vert q)$ sets the log odds of $k$ to the conditional mean log odds of $q$. The best red probabilities are 0.23165 after a pass, 0.02697 after a miss and 0.17016 with the report erased. Randomly choosing between holding and reopening still incurs the cost of whichever action is taken.

The [extension to nested records](nested-records.md) gives us a test for a longer memory. Take hands with the same present angle, count and last report. Does an earlier record of success ever reverse which action is cheaper? If so, how much of that saving does the learner realise?

## Reproduce

From the repository root, the [calculation](feedback_price.py) and [chart](plot_feedback_price.py) use the Python standard library. The [704 rows](feedback-price.csv) give one comparison per seed and stopping time. The [tests](test_feedback_price.py) enumerate short histories and scoring paths, and compare the unforced decisions with the original evaluator at ticks 2, 7 and 12.

~~~sh
python3 -B r-equus-agent/feedback_price.py --summary
python3 -B r-equus-agent/feedback_price.py | diff - r-equus-agent/feedback-price.csv
python3 -B r-equus-agent/plot_feedback_price.py | diff - r-equus-agent/feedback-price.svg
python3 -B -m unittest discover -s r-equus-agent -p 'test_feedback_price.py'
~~~

After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run the proof and [exact examples](../lean/CheckGatePrice.lean).

~~~sh
cd lean
lake build Equus
lake env lean CheckGatePrice.lean
~~~

[Back to R-Equus](README.md)
