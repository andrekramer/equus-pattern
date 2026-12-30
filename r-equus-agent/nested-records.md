# What is an earlier report worth?

Norm has held a hand at half. The latest report is a miss. Should it reopen? Would it help to know whether the previous report was a pass or another miss?

[The price of forgetting feedback](feedback-price.md#what-lean-proves) compared seeing a report with seeing nothing. We can now keep everything the gate already knows and ask what it gains by remembering one more thing.

**Extra memory has positive value exactly when the old gate merges two possible records for which different actions are strictly cheaper.** The costs to compare are the averages for each record the gate can read. Two hidden jobs can call for opposite actions while remaining indistinguishable even with the extra memory.

## Two reports

In this [example checked in Lean](../lean/CheckNestedRecords.lean) we choose the costs to make the distinction easy to see. These figures are illustrative. The [four-way experiment](four-way.md#the-price-of-forgetting-the-balance) measures the extra saving for learned rules.

| Earlier | Latest | Probability | Hold | Reopen |
| --- | --- | ---: | ---: | ---: |
| Pass | Pass | 1/4 | 1 | 3 |
| Miss | Pass | 1/4 | 1 | 3 |
| Pass | Miss | 1/8 | 1 | 2 |
| Miss | Miss | 3/8 | 3 | 1 |

* With no reports, always hold. The expected cost is $7/4$.
* With the latest report, hold after a pass and reopen after a miss. The cost falls to $9/8$.
* With both reports, reopen only after two misses. The cost falls to $1$.

The latest report saves $5/8$. **The earlier report saves a further $1/8$.** It changes the decision only on a pass followed by a miss, where holding saves one unit. That history occurs one time in eight.

We can also work from the latest report backwards. After a pass the earlier report is worth nothing. After a miss it is worth $1/4$ on average. Half the histories reach that choice, giving the same $1/8$ overall.

## Nested records

Take finitely many histories $\omega$ with probabilities $w_\omega$. Holding costs $H_\omega$ and reopening costs $R_\omega$. Include the consequences of each action under the same continuation rule throughout the comparison. We change what Norm can see for **this choice alone**.

Call the richer record $F$ and the shorter one $S$. They are nested if $S=d(F)$ for some function $d$. Appending a balance to a record always qualifies. Replacing the latest report with a balance could lose information and needs a separate comparison.

For any record $X$, collect the weighted costs for each reading $i$,

$$
A_X(i)=\sum_{\omega:X(\omega)=i} w_\omega H_\omega,\qquad
B_X(i)=\sum_{\omega:X(\omega)=i} w_\omega R_\omega.
$$

The gate has to use the same probability of reopening whenever it sees $i$. Hence its best cost is $C(X)=\sum_i\min(A_X(i),B_X(i))$. Randomising cannot improve that minimum. Write $M_X(i)=A_X(i)-B_X(i)$. A positive margin favours reopening.

The [Lean proof](../lean/Equus/NestedRecords.lean) gives the saving

$$
V(S,F)=C(S)-C(F)
=\frac12\left(\sum_i\lvert M_F(i)\rvert-\sum_j\lvert M_S(j)\rvert\right)\ge 0.
$$

The formula follows from $2\min(a,b)=a+b-\lvert a-b\rvert$. Each short margin is the sum of the richer margins it groups together. A saving arises precisely where opposite signs cancel. Ties and unreachable readings both have zero margin. Different short records can already prompt different actions.

* `conditional_price` applies the original one-report theorem inside each short record and weights the answer by the probability of reaching it.
* `value_chain` adds successive savings exactly. For an intermediate record $T$, $V(S,F)=V(S,T)+V(T,F)$. With everything erased at one end and the full history at the other, `full_erasure` recovers the original price.
* `free_iff_canJudge` connects this to [the general memory question](../lean/README.md#when-is-an-exact-answer-possible). Forgetting is free exactly when the shorter record can answer the question “which action is cheaper?” for every richer reading, allowing either answer at a tie.

One consequence is that **one extra bit suffices for this particular decision** (`one_bit_suffices`). Given the richer record, probabilities and costs, store “reopen” exactly when the margin is positive. Computing that bit could take the full history. A change of goal could also change which bit to keep.

## A clock and a balance

Start [Norm’s two counts](extended-geometry.md#what-norm-can-test) empty. Add one report per hold with a fixed positive multiplier $\rho$ on the old counts. If the short record already gives the number of holds, **any finite reading of total support adds zero value** (`clock_redundant`). A clock could still help a gate that does not know its age.

The balance is different. Write $y=+1$ for a pass and $y=-1$ for a miss. After two reports,

$$
m_2=\rho y_1+y_2,\qquad m_2>y_2\ \Longleftrightarrow\ y_1=+1.
$$

If Norm knows the latest report, one comparison recovers the earlier one. `two_report_value` proves that this comparison is worth exactly as much as storing the earlier report, for any costs. In our example that is $1/8$. The identity uses exact arithmetic after exactly two holds. Rounding can erase the difference.

## What the learned gate saved

Subtracting the same baseline from both actions leaves the saving unchanged, even when the baseline varies by history. Take the [Four Equations](../four-equations/finite-horizon.md#where-an-approximation-pays) optimum as that baseline. `control_value` gives the same saving in total cost and in path KL to the optimal law. For [Norm’s replays](feedback-price.md#where-the-four-equations-enter), `replay_value` uses each action’s own distribution of future histories. The path KL here is for the auxiliary scoring draws.

At the [fourth decision](four-way.md#the-price-of-forgetting-the-balance), we held age, cues and the latest report fixed. Priced through tick 12, the rounded balance was worth **0.0120 nats** for the gate counting consecutive objections. The learned gate spent **0.0227 nats more** than the best short choice. The available saving bounds the realised one from above (`saving_le_value`). The learned saving can be negative.

## Check the proofs

After [setting up Lean](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus
lake env lean CheckNestedRecords.lean
~~~

[Back to R-Equus](README.md)
