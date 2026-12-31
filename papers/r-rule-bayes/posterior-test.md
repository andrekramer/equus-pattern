# Can the hand finish what it starts?

[Back to the literature assessment](README.md)

Lean 4 verifies both propositions below. The [earlier convergence proof](../../lean/Equus/BayesianConvergence.lean) assumes that every target fits for the chosen number of turns and establishes this for the urn. The [posterior test](../../lean/Equus/PosteriorFeasibility.lean) decides feasibility for all subdivisions at once. The [uniform bound](../../lean/Equus/UniformBayesianCost.lean) also applies to an individual feasible subdivision.

## The test

Let $0<p=\cos^2\theta<1$, with $0<\theta<\pi/2$. One observation has finite log likelihood ratio $\ell$ for red against blue and exact posterior

$$
q=\frac{p e^\ell}{1-p+p e^\ell}.
$$

Keep the original unsoftened R-rule and the [same scale for evidence and step size](../../four-equations/bayesian-evidence.md#matching-one-small-update). For $n\ge1$ equal turns, recompute $a_k=\theta_k+\arcsin(-\ell/2)$ and take

$$
\theta_{k+1}=\theta_k+\frac{\sin\theta_k\cos\theta_k}{n}\sin(a_k-\theta_k).
$$

A subdivision **fits** when every required angle $a_k$ exists in $[0,\pi/2]$ for $0\le k<n$. The last issued forecast $r_n=\cos^2\theta_n$ needs no further target.

**Proposition 1.** The following are equivalent.

1. The targets fit for every positive integer $n$.
2. They fit for arbitrarily large $n$.
3. The exact posterior passes the same test as a single turn would at its start,

$$
\boxed{-2\sqrt q\le\ell\le2\sqrt{1-q}.}
$$

The endpoints are included. When the posterior fails this test, a coarse subdivision may still work. At $p=0.8$ and $\ell=-1.7$, one turn fits but two fail. Here $q\approx0.4222$ and the required lower limit on red probability is $0.85^2=0.7225$.

**Proposition 2.** For any particular $n$ that fits, even if the posterior test fails, set $w=|\ell|/2$. Then

$$
\boxed{
D_{\rm KL}(\operatorname{Bern}(r_n)\Vert\operatorname{Bern}(q))
\le \frac{w^4}{2(2n-1)^2}.
}
$$

There is no factor $1/[q(1-q)]$. The proof controls the error in log odds directly.

## One estimate proves both statements

When $\ell=0$ the hand stays still. For nonzero evidence, call the outcome with the smaller likelihood for this observation **red** for this proof. If the original evidence favours red, exchange the labels and reflect both angles about $\pi/4$. This replaces $(p,q,\ell)$ by $(1-p,1-q,-\ell)$ and leaves KL unchanged.

Now $\ell=-2w<0$. Write $x$ for the angle, $g(x)=\sin x\cos x$ and $y(x)=\log\tan x$, half the log odds of blue against red. The exact posterior angle $x_*$ satisfies $y(x_*)=y(x_0)+w$. The local target fits precisely when $w\le\cos x$. A feasible turn goes from $x$ to $x+d g(x)$ with $d=w/n$. In particular $w<1$ whenever even one turn fits.

Consider any feasible turn. For $0\le t\le d$, let $z=x+t g(x)$. Because $d\le1$ and $g(x)<\pi/2-x$, the entire segment is interior. Sine increases there and cosine is 1-Lipschitz, so

$$
\frac{g(z)}{g(x)}
\ge\frac{\cos z}{\cos x}
\ge 1-t\sin x
\ge 1-\frac{\cos x\sin x}{n}
\ge 1-\frac{1}{2n}.
$$

Since $|g'|\le1$ and $y'=1/g$,

$$
\left|\frac{d}{dt}\big[y(x+t g(x))-y(x)-t\big]\right|
=\left|\frac{g(x)}{g(z)}-1\right|
\le\frac{t}{1-1/(2n)}.
$$

Integrate from $0$ to $d$. Summing over **only the first $k$ turns already known to fit** gives

$$
\left|y(x_k)-y(x_0)-\frac{kw}{n}\right|
\le\frac{k w^2}{n(2n-1)}. \tag{1}
$$

**Sufficiency.** Suppose $w\le\cos x_*$, the posterior test. For any $k<n$ whose preceding turns fit, including the empty prefix, (1) gives

$$
y(x_k)-y(x_0)
\le\frac{(n-1)w}{n}\left(1+\frac{w}{2n-1}\right)
\le w.
$$

Thus $x_k\le x_*$ and $w\le\cos x_*\le\cos x_k$. The next target fits. Induction proves feasibility for every $n$. The unused final increment of evidence is what makes the boundary case work.

**Necessity.** Along any sequence of feasible subdivisions with $n\to\infty$, take $k=n-1$ in (1). Then $y(x_{n-1})\to y(x_*)$, hence $x_{n-1}\to x_*$ by continuity of $y^{-1}(u)=\arctan(e^u)$. Each last turn requires $w\le\cos x_{n-1}$. Passing to the limit gives $w\le\cos x_*$. This completes the equivalence since feasibility for every $n$ implies feasibility for arbitrarily large $n$.

**Cost.** At $k=n$, (1) bounds the difference of the full log odds by $2w^2/(2n-1)$. For Bernoulli laws in log odds $u$ (candidate) and $v$ (exact), write $A(u)=\log(1+e^u)$. Direct substitution gives

$$
D_{\rm KL}=A(v)-A(u)-A'(u)(v-u)\le (v-u)^2/8,
$$

since $A''(u)=e^u/(1+e^u)^2\le1/4$. This proves Proposition 2. The final inequality is standard [exponential-family calculus](https://arxiv.org/pdf/2202.10726#page=2). The step specific to this hand is (1).

## Whole paths

Under the [two-state control assumptions](../../four-equations/bayesian-cost.md#from-one-row-to-a-whole-path), both rows at time $m$ share $\ell_m$. Apply the posterior test to each exact row $q_{m,i}$ to certify all $n$. For a particular $n$ it suffices that the actual targets fit. Summing Proposition 2 using the [existing excess-cost identity](../../lean/Equus/FourEquations.lean) gives

$$
0\le J(K_n)-F(s)=D_{\rm KL}(Q_n\Vert Q^\star)
\le\frac{\sum_{m=0}^{T-1}(|\ell_m|/2)^4}{2(2n-1)^2}
\le\frac{T}{2(2n-1)^2}.
$$

The last inequality uses $|\ell_m|/2\le1$ on feasible rows. For a given row one may take the smaller of the [probability error bound](../../lean/Equus/BayesianCost.lean) and Proposition 2. Neither dominates everywhere.

## Lean verification

In [PosteriorFeasibility.lean](../../lean/Equus/PosteriorFeasibility.lean), `halfLogOdds_prefix` proves (1) for either sign. It uses Cauchy’s mean value theorem to compare the local error with $t^2$ directly. The hypothesis mentions only completed turns. This lets `targetsFit_of_posterior` use the estimate to prove that the next turn is legal. The two equivalences are `all_targetsFit_iff` and `unbounded_targetsFit_iff`.

In [UniformBayesianCost.lean](../../lean/Equus/UniformBayesianCost.lean), `halfLogOdds_error` specialises (1) to the final forecast. The [price-curvature result](../../lean/Equus/PriceCurvature.lean) gives a second route to the KL estimate. In the price coordinate $s=-y$, the curvature is at most three and the gap above the tangent is three times KL. Taylor’s theorem gives `PriceCurvature.kl_le_half_sq`. Combining these results gives `uniform_cost_bound` for any feasible subdivision and `uniform_cost_of_posterior` for every positive count under the posterior test.

For the two-state controller, `all_fits_iff` and `unbounded_fits_iff` test the exact Doob rows. The theorems `uniform_excess_bound` and `uniform_path_kl_bound` use the sum of fourth powers. `horizon_bound` replaces this sum by $T$.

[CheckPosteriorFeasibility.lean](../../lean/CheckPosteriorFeasibility.lean) checks both signs of the flash, both endpoints, a zero horizon and the two observers. With the 60% prior, the proof bounds the drop in cosine on the first half-step, establishing that the second target cannot fit. The one-turn cost bound still applies.

After [setting up Lean](../../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus.UniformBayesianCost
lake env lean CheckPosteriorFeasibility.lean
~~~

## Numerical checks

Run `python3 papers/r-rule-bayes/check.py` from the repository root. The [script](check.py) uses the sine and target angles directly. It checks 29,953 combinations of prior, evidence and turn count, including both signs and values on either side of the posterior boundary. Of these, 16,295 fit. The checks use floating point with an absolute tolerance of $2\times10^{-13}$, so the proof above carries the equality case.

For $\ell=-\log4$ and $n=9$, all costs below are in nats.

| Prior | Posterior | Actual KL | Probability bound | Log odds bound |
|---:|---:|---:|---:|---:|
| 0.800 | 0.500000 | 0.000038998 | 0.000370720 | 0.000399369 |
| 0.999 | 0.996012 | 0.000004917 | 0.023332556 | 0.000399369 |

A separate four-decision check starts at state 0, with passive rows $(0.8,0.2)$ and $(0.3,0.7)$ and terminal costs $(\log 2,0)$. The backward weights differ at every decision. The script enumerates all 16 paths and compares the expected cost minus the optimum, KL to the terminally reweighted passive path law, and the candidate-weighted sum of row KLs. At nine turns all three give $0.00000442637$ nats, below the two path bounds $0.00002861745$ and $0.00002666216$. This example exercises the accumulation of errors that the replacement urn leaves invisible.
