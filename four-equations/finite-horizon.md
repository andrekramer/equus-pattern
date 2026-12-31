# The four equations at any finite horizon

**How much of the walk must an optimal controller remember?** Given the passive dynamics and the terminal cost, the current state and the number of moves left suffice. A controller with that information can generate the unique best distribution over whole paths.

## One value, two attained minima

Start at $x$ on a finite state space. At every step the passive walk uses the same matrix $P$ with strictly positive entries and row sums of one. Write $\mathbb P_x$ for its path distribution and $C$ for a real terminal cost. The controller may choose any time-dependent Markov transition rows, including deterministic ones. The horizon $N$ can be zero.

[`four_way`](../lean/Equus/FourEquations.lean) proves

$$
\begin{aligned}
F(x)&=-\log\!\left((P^N e^{-C})(x)\right)\\
&=-\log\mathbb E_{\mathbb P_x}\!\left[e^{-C(X_N)}\right]\\
&=\min_Q\left\{\mathbb E_Q[C(X_N)]+D_{\rm KL}(Q\Vert\mathbb P_x)\right\}\\
&=\min_K J(K).
\end{aligned}
$$

Here $Q$ ranges over **all** path distributions. The [control cost](README.md#4-optimal-control) $J(K)$ adds the expected terminal cost to the expected sum of the KL divergences of the chosen rows from the passive rows. Lean uses `IsLeast` for each minimum, so the proof supplies a choice that achieves it.

## Why the controller needs only the state and time

Let $Z_m=P^m e^{-C}$. Splitting each path at its first move gives the same recursion as matrix multiplication. With $m+1$ moves left, choose the next state $y$ from $s$ using the [Doob transition](../lean/Equus/Doob.lean)

$$
K_t^\star(y\mid s)=P(s,y)\frac{Z_m(y)}{Z_{m+1}(s)},\qquad m=N-t-1.
$$

The denominator is positive and equals the sum of the numerators. Multiply the transition probabilities along a path and every intermediate $Z$ cancels. The resulting law is

$$
Q^\star(\omega)=\mathbb P_x(\omega)\frac{e^{-C(X_N(\omega))}}{Z_N(x)}.
$$

The [Gibbs identity](gibbs.md) applied to whole paths makes this the unique minimiser. Policies can still differ at states and times they never reach. When $C=-\log L$ for a positive terminal likelihood, `bayes_optimal` identifies $Q^\star$ as the Bayesian posterior and $Z_N(x)$ as the evidence.

## Where an approximation pays

The [chain rule](../lean/Equus/FinitePaths.lean) treats the first step and the remaining walk as the two outcomes in the [two-draw argument](two-draw-urn.md). Combining the resulting identity with the Gibbs identity gives `excess` for every candidate policy $K$ with path law $Q^K$.

$$
\begin{aligned}
J(K)-F(x)&=D_{\rm KL}(Q^K\Vert Q^\star)\\
&=\sum_{t=0}^{N-1}\mathbb E_{Q^K}\!\left[
D_{\rm KL}\!\left(K_t(\cdot\mid X_t)\Vert K_t^\star(\cdot\mid X_t)\right)\right].
\end{aligned}
$$

The candidate's own visits determine how much each decision counts. The [R-rule controller](bayesian-cost.md#from-one-row-to-a-whole-path) starts each decision at the passive row and uses $n$ matched turns to approximate the optimal boost. When every target fits, [Lean bounds the entire excess](../lean/Equus/BayesianCost.lean) by a constant times $1/n^2$ for fixed positive two-state dynamics, terminal cost and horizon.

[What does Norm pay for forgetting feedback?](../r-equus-agent/feedback-price.md) At the second blue, Norm can hold the hand at half or reopen it. The [gate proof](../lean/Equus/GatePrice.lean) applies `excess` to the probabilities issued on each replay. It then prices a single report by comparing the best common choice with the best choice for each report.

[On two states](../r-equus-agent/extended-geometry.md#the-four-equations-supply-a-boost), the ratio of the two backward weights tells us how to boost the odds in each passive row. [Lean proves](../lean/Equus/BoostControl.lean) that reading the resulting probability gives exactly the Doob transition and that the boost policy attains the finite-horizon minimum.

## Reproduce the checks

[The examples](../lean/CheckFourEquations.lean) recover $C(x)$ at zero steps, the Gibbs normaliser at one step and the urn's $\log(5/4)$ penalty at two steps. With zero terminal cost, forcing red on every draw of the 80% red urn costs exactly $N\log(5/4)$ nats.

After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus.FourEquations Equus.TwoDrawUrn
lake env lean CheckFourEquations.lean
~~~

[Back to Four Equations](README.md#the-four-equations-for-any-finite-number-of-steps)
