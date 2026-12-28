# What does changing the first draw cost?

**Making both draws fair wastes $\log(5/4)$ nats, or 0.2231 to four decimal places.** Both policies give the right answer for the second ball. The difference is entirely in how often the first ball is red.

## What the flash tells us

Draw twice with replacement. Each draw has probabilities $p=(4/5,1/5)$ for red and blue. A sensor looks only at the second ball. The probabilities of a flash are $L=(1/5,4/5)$. We see a flash.

| First, second | Before the flash | Pair and flash | Given the flash | Make both fair |
|---|---:|---:|---:|---:|
| Red, red | 16/25 | 16/125 | 2/5 | 1/4 |
| Red, blue | 4/25 | 16/125 | 2/5 | 1/4 |
| Blue, red | 4/25 | 4/125 | 1/10 | 1/4 |
| Blue, blue | 1/25 | 4/125 | 1/10 | 1/4 |

The flash has probability $8/25$. In each of the last two columns, the rows ending in red add up to $1/2$. Look instead at the rows **starting** in red. The posterior gives them $4/5$ in total. Making both draws fair gives them only $1/2$.

## Where the extra cost falls

We can steer the first draw with a distribution $q$ and the second with a distribution $k_i$ chosen after seeing the first colour $i$. The resulting probability of the pair $(i,j)$ is $q_i k_i(j)$. For each draw we pay KL divergence from the chosen distribution to the original urn. We also pay $-\log L_j$ for the second colour.

Apply the [Gibbs identity](gibbs.md) to the four pairs. The unique optimal path distribution is the posterior in the table, and the minimum cost is $J^\star=-\log(8/25)$. We can generate that posterior by leaving the first draw alone and using the fair row $f=(1/2,1/2)$ after either colour.

The [two-step KL chain rule](../lean/Equus/TwoStep.lean) splits the excess between the two decisions.

$$
J(q,k)-J^\star
= D_{\rm KL}(q\Vert p)
+ \sum_i q_i D_{\rm KL}(k_i\Vert f).
$$

The second term weights each decision by how often the controller actually reaches it. The identity also holds when the controller rules out a colour.

Both policies in the table use $k_i=f$ after either colour, so the second term vanishes. Choosing $q=f$ instead of $p$ leaves

$$
D_{\rm KL}(f\Vert p)
= \tfrac12\log(5/8)+\tfrac12\log(5/2)
= \log(5/4).
$$

## What Lean checks

The [urn proof](../lean/Equus/TwoDrawUrn.lean) uses exact real arithmetic.

* `evidence` and `posterior_eq` compute the probability of the flash and the conditional law on pairs. `same_final` checks that the second draw has the same distribution under both policies.
* `optimal_path` and `optimal_policy` prove the minimum and its equality case over all pair distributions and all two-stage policies respectively. The second policy decision can depend on the first colour.
* `excess` splits the cost. `first_only` isolates the first decision, and `penalty` gives the exact logarithm.
* `penalty_bounds` bounds the logarithm between 0.22314355 and 0.22314356 using five terms of the log series at $x=1/9$, where $(1+x)/(1-x)=5/4$. `penalty_rounded` checks the rounding to 0.2231.

After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus.TwoDrawUrn
~~~

[Back to Four Equations](README.md#the-four-equations-for-any-finite-number-of-steps)
