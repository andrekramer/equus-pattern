# What does one transition cost?

Suppose a draw from an urn favours red over blue by four to one. A sensor is four times as likely to flash on blue as on red. We've seen a flash. If we could steer a fresh draw, what odds should we give it?

**The best choice is an even chance of each colour.** For any finite number of outcomes, the one-step Gibbs identity gives both the best distribution and the extra cost of choosing any other one. [Lean checks the result](../lean/Equus/Gibbs.lean) including rows with zero probabilities.

## The identity

Let $p$ be the passive distribution for the next state and $q$ the distribution we choose. Reaching outcome $i$ costs $c_i$ in nats. We also pay relative entropy for changing the odds. Define

$$
J(q)=\sum_i q_i c_i + D_{\rm KL}(q\Vert p),\qquad
Z=\sum_i p_i e^{-c_i},\qquad
q^\star_i=\frac{p_i e^{-c_i}}{Z}.
$$

Every $c_i$ is real, so $Z>0$ and $q^\star$ has exactly the same possible outcomes as $p$. For every candidate $q$,

$$
\boxed{J(q)=-\log Z+D_{\rm KL}(q\Vert q^\star).}
$$

The minimum is $-\log Z$. Only $q^\star$ attains it. The KL term on the right measures exactly how much we pay for using the wrong odds.

To see why, first suppose $q$ uses only possible outcomes. At each $i$ with $q_i>0$,

$$
\log\frac{q_i}{q_i^\star}=\log\frac{q_i}{p_i}+c_i+\log Z.
$$

Multiply by $q_i$ and sum. The weights sum to one. An outcome that $q$ never uses contributes zero. If $q$ assigns positive mass to an outcome forbidden by $p$, both divergences are infinite. The proof handles this case explicitly with `WithTop ℝ`.

## The flash as a control problem

Take a positive likelihood $L_i$ and set $c_i=-\log L_i$. Then $Z$ is the evidence and $q^\star_i=p_iL_i/Z$ is the Bayesian posterior.

The [Lean examples](../lean/CheckGibbs.lean) add a third colour that is absent from the urn.

| Colour | Passive probability | Chance of a flash | Product | Optimal probability |
|---|---:|---:|---:|---:|
| Red | 4/5 | 1/5 | 4/25 | 1/2 |
| Blue | 1/5 | 4/5 | 4/25 | 1/2 |
| Green | 0 | 1 | 0 | 0 |

The flash has probability $8/25$. The minimum cost is $-\log(8/25)$. Always choosing red incurs a KL charge of $\log(5/4)$ relative to the passive row. Including the terminal cost, this policy pays $\log 2$ nats above the optimum. Forcing green costs infinity.

## Check the proof

After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus.Gibbs Equus.ForgettingBit
lake env lean CheckGibbs.lean
~~~

The main declarations are in `Equus.Gibbs`.

| Declaration | Result |
|---|---|
| `partition_pos`, `tilt_mem`, `supported_tilt_iff` | The normalising constant is positive and the tilted row is a probability distribution with the same support. |
| `kl_nonneg`, `kl_eq_zero_iff` | KL is nonnegative and vanishes exactly at equality. |
| `gibbs_finite`, `gibbs_identity` | The cost decomposition as a real sum on supported rows and with infinite costs allowed on the whole simplex. |
| `gibbs_minimum`, `optimal_iff` | The minimum is attained and the minimiser is unique. |
| `bayes` | Negative log likelihood gives the posterior and minus the log evidence. |

The same identity applies if the outcomes are whole finite paths. The next step is to show how to realise the optimum one transition at a time. In the [two-draw urn](README.md#why-the-path-matters), the flash concerns the second draw. Can we prove that changing the first draw to even odds wastes exactly $\log(5/4)$ nats?

[Back to Four Equations](README.md#what-we-hope-to-prove-in-lean-4)
