# What does it cost to approximate Bayes?

A flash makes the [80/20 urn](two-draw-urn.md) exactly fair on the last draw. One matched R-rule turn gives red a probability of about 54.44%. Nine smaller turns give 50.44%. What does the remaining error cost the controller?

**With nine or more turns, Lean proves the excess cost is below 0.0004 nats for the two draws together.** Adding more draws before the flash leaves the bound unchanged. The controller gets every earlier transition exactly right.

The [general result](../lean/Equus/BayesianCost.lean) applies to a fixed finite horizon on two states. If the required targets fit, the error in a row probability is at most a constant times $1/n$. The bound on excess cost for the whole path is a constant times $1/n^2$. Here $n$ counts internal turns for each decision. The controller issues just one transition row after those turns.

## One observation

Start with $p=\cos^2\theta$ strictly between zero and one. Let $\ell$ be the log likelihood ratio for red against blue and $q$ the exact posterior,

$$
q=\frac{p e^\ell}{p e^\ell+1-p}.
$$

Use the [matched target](bayesian-evidence.md#can-the-original-target-supply-it) with the original unsoftened gain. At each of $n\geq1$ turns set $a_k=\theta_k+\arcsin(-\ell/2)$ and take a step of size $1/n$. The same observation supplies $\ell$ throughout. Each target must stay in the first quadrant. Equivalently, at every current forecast $p_k$ before a turn,

$$
-2\sqrt{p_k}\leq\ell\leq2\sqrt{1-p_k}.
$$

Write $r_n$ for the probability issued after all $n$ turns. The [earlier proof](../lean/Equus/BayesianConvergence.lean) gives

$$
|r_n-q|\leq A(\ell)/n,\qquad
A(\ell)=\frac{|\ell|}{16}\left(e^{|\ell|/2}-1\right).
$$

Why does the cost bound contain a square? Apply $\log x\leq x-1$ to each positive ratio in the binary KL divergence. A term with zero candidate mass contributes zero. For any $0\leq r\leq1$ and $0<q<1$,

$$
\begin{aligned}
D_{\rm KL}(r\Vert q)
&\leq r\left(\frac rq-1\right)
 +(1-r)\left(\frac{1-r}{1-q}-1\right)\\
&=\frac{(r-q)^2}{q(1-q)}.
\end{aligned}
$$

This is the binary [KL upper bound by chi-squared divergence](https://arxiv.org/pdf/2004.11197#page=4). Combining the two inequalities gives

$$
0\leq D_{\rm KL}(r_n\Vert q)\leq\frac{C(q,\ell)}{n^2},\qquad
C(q,\ell)=\frac{A(\ell)^2}{q(1-q)}.
$$

The order matters. The approximation is the first argument, and the exact posterior is the reference. The factor $q(1-q)$ is the square of the [R-rule gain](bayesian-evidence.md#what-geometry-gives-us) at that reference. A given probability error can be expensive near certainty.

## From one row to a whole path

Take a strictly positive two-state stochastic matrix $P$, a real terminal cost $c$ and a horizon of $T$ decisions. The [Four Equations](finite-horizon.md#where-an-approximation-pays) give the minimum cost $F(s)$ starting at $s$. With $m$ moves still to come **after** the current decision, the [optimal boost](../r-equus-agent/extended-geometry.md#the-four-equations-supply-a-boost) uses

$$
Z_m=P^m e^{-c},\qquad
\ell_m=\log\frac{Z_m(0)}{Z_m(1)},\qquad
q_{m,i}=\frac{P(i,0)Z_m(0)}{Z_{m+1}(i)}.
$$

At state $i$, start a fresh hand at $\arccos\sqrt{P(i,0)}$. Give it $n$ matched turns with evidence $\ell_m$. Its final forecast and complement form the approximate row of $K_n$. Both policies use the same exact backward weights. We are measuring the cost of approximating the turn given those weights.

Let $Q_n$ be the path law of $K_n$ and $Q^\star$ the optimal law. The [excess-cost theorem](../lean/Equus/FourEquations.lean) sums row divergences at the states visited under **the candidate’s own law**. At each time this average is bounded by the larger of the two row bounds. Summing gives

$$
\boxed{
0\leq J(K_n)-F(s)
=D_{\rm KL}(Q_n\Vert Q^\star)
\leq \frac{1}{n^2}\sum_{m=0}^{T-1}\max_{i\in\{0,1\}} C(q_{m,i},\ell_m).
}
$$

The coefficient can depend on the horizon and the model. For a fixed problem, if every row’s targets fit for all sufficiently large $n$, this proves an $O(1/n^2)$ upper bound. Doubling $n$ quarters the bound. The theorem makes no claim that the actual cost quarters, that the coefficient is sharp, or that clipping an infeasible target preserves the rate.

## One test for every subdivision

The [posterior feasibility theorem](../lean/Equus/PosteriorFeasibility.lean) answers the question left by the conditional bound. Check the evidence range at the **exact posterior** $q$,

$$
-2\sqrt q\le\ell\le2\sqrt{1-q}.
$$

This holds exactly when every positive turn count fits. It is also equivalent to feasibility for arbitrarily large turn counts. A single coarse update can work even when this test fails. With a 60% prior and the same flash as the 80/20 urn, [Lean proves](../lean/CheckPosteriorFeasibility.lean) that one turn fits but the second of two cannot.

For any feasible $n$, the [uniform cost proof](../lean/Equus/UniformBayesianCost.lean) measures the error in half log odds. With $w=|\ell|/2$ the error is at most $w^2/(2n-1)$. The price curvature then gives

$$
D_{\rm KL}(r_n\Vert q)\le\frac{w^4}{2(2n-1)^2}.
$$

This upper bound stays finite near certainty. For the controller, test both exact rows at each time to certify all turn counts. For any particular count that fits,

$$
J(K_n)-F(s)=D_{\rm KL}(Q_n\Vert Q^\star)
\le\frac{\sum_{m=0}^{T-1}(|\ell_m|/2)^4}{2(2n-1)^2}
\le\frac{T}{2(2n-1)^2}.
$$

The [proof and numerical comparison](../papers/r-rule-bayes/posterior-test.md) show why either upper bound can be tighter.

## The flash on the final draw

Replacement makes the two passive rows identical. With at least one later draw, the two backward weights agree, so $\ell_m=0$. Every turn leaves the hand at 80% red. Only the final draw has $\ell_0=-\log 4$ and $q=1/2$. The [urn checks](../lean/CheckBayesianCost.lean) verify feasibility for every positive turn count. For every positive number of draws the bound reduces to

$$
J(K_n)-F(s)\leq\frac{(\log 4)^2}{64n^2}.
$$

| Turns per decision | Final red probability | Excess cost in nats | Upper bound in nats |
|---:|---:|---:|---:|
| 1 | 0.54443299 | 0.0039537950 | 0.0300283134 |
| 2 | 0.52132030 | 0.0009093863 | 0.0075070783 |
| 5 | 0.50810447 | 0.0001313706 | 0.0012011325 |
| 9 | 0.50441571 | 0.0000389976 | 0.0003707199 |
| 10 | 0.50396389 | 0.0000314252 | 0.0003002831 |
| 100 | 0.50038769 | 0.0000003006 | 0.0000030028 |

The table is rounded numerical illustration. In the earlier [two-draw calculation](two-draw-urn.md), changing the first draw unnecessarily cost $\log(5/4)$ nats even with a perfect final draw. Here the first draw contributes zero. The entire excess comes from how closely the last row approaches half.

## Check the proofs

In [BayesianCost.lean](../lean/Equus/BayesianCost.lean), `kl_le_quadratic` handles both deterministic and mixed candidate rows. `bayesian_cost_bound` and `bayesian_cost_rate` apply it to the R-rule. `excess_le_of_row_bound` lifts any uniform bound per time to a finite state space. The two-state controller uses `doob_row`, `row_bound`, `excess_bound`, `path_kl_bound` and `excess_rate`.

[CheckBayesianCost.lean](../lean/CheckBayesianCost.lean) checks a deterministic candidate and a zero horizon. For the urn it proves `earlier_draw`, `fits`, `urn_excess` and `nine_turns`. After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus.UniformBayesianCost Equus.TwoDrawUrn
lake env lean CheckBayesianCost.lean
lake env lean CheckPosteriorFeasibility.lean
~~~

To reproduce the table with Python’s standard library, use

~~~python
from math import asin, atan, cos, log, pi, sin

for n in (1, 2, 5, 9, 10, 100):
    theta = atan(1/2)
    for _ in range(n):
        target = theta + asin(log(4)/2)
        assert 0 <= target <= pi/2
        theta += sin(theta)*cos(theta)*sin(target-theta)/n
    p = cos(theta)**2
    cost = p*log(2*p) + (1-p)*log(2*(1-p))
    print(f"{n} {p:.8f} {cost:.10f} {log(4)**2/(64*n*n):.10f}")
~~~

[Back to Four Equations](README.md#what-signal-matches-bayesian-evidence)
