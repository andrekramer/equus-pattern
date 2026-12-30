# What the extra dimension remembers

**Two hands give red and blue equal chances. Will the same evidence move them equally far?** It depends on what the learner does with the evidence.

| Initial support for red and blue | Red probability | Count one more red | Apply a likelihood ratio of 2 for red |
|---|---:|---:|---:|
| $(1,1)$ | $1/2$ | $2/3$ | $2/3$ |
| $(100,100)$ | $1/2$ | $101/201$ | $2/3$ |

Each of the last two columns starts again from the first. A count moves the larger record less. A fixed likelihood ratio acts on the odds and gives the same answer at either scale. If we want a long history of success to make Norm more reluctant to reopen a hand, **we have to specify how Norm uses that history**.

## What the hand leaves out

The [Lean model](../lean/Equus/ExtendedGeometry.lean) stores nonnegative supports $\alpha,\beta$. Keep the total $s=\alpha+\beta$ and the balance $d=\alpha-\beta$. When $s>0$,

$$
p=\frac{\alpha}{s}=\frac{1+d/s}{2},\qquad
d=s(2p-1),\qquad
(\alpha,\beta)=(sp,s(1-p)).
$$

An empty record displays half by convention. We can distinguish it from a balanced pair by looking at $s$. A first count gives it support. Multiplying two zeros by likelihood factors leaves it empty.

Let $\mu$ be the nonnegative square root of $s^2-d^2$. The [original R-rule gain](../lean/Equus/GeometricAllowance.lean) gives an exact identity.

$$
\mu^2=s^2-d^2=4\alpha\beta,\qquad
\mu=2s\,g(p),\qquad g(p)=\sqrt{p(1-p)}.
$$

Lean proves $0\leq\mu\leq s$, with $\mu=s$ exactly when the two supports agree. A hundred reds alone give $s=100$ and $\mu=0$. One red and one blue give $s=\mu=2$. The distinction matters whenever we use the word *mass*. Total support governs a count update. The length $\mu$ is invariant under a boost.

For two positive supports the [one-bit theorem](../four-equations/forgetting-one-bit.md) now reads

$$
\log\frac{s}{\mu}=-\log(2g(p))=D_{\rm KL}(1/2\Vert p).
$$

`one_bit_price` proves this is the attained minimum excess cost when a fair cue selects complementary targets and we erase the cue. A common rescaling leaves that price unchanged. The price of forgetting a history of feedback depends on which actions the history favours.

## Three operations

### Count

Add one unit to the indicated support. With $x=1$ for red and $x=0$ for blue, `count_step` gives

$$
p'-p=\frac{x-p}{s+1}.
$$

Counting red increases $\mu^2$ by $4\beta$. Counting blue increases it by $4\alpha$. The order of two counts makes no difference. Even a hand at certainty can move on the first opposite count.

### Discount

Multiply both supports by $r$ with $0<r<1$. The probability stays fixed while both $s$ and $\mu$ shrink by $r$. The denominator of the next count update becomes $rs+1$. For a nonempty record the effect is strictly larger whenever $x\ne p$.

Now discount before **each** count. Order matters. From empty, with $r=1/2$, red then blue gives $1/3$ red and blue then red gives $2/3$. With a common starting record, `order_matters` proves the direction of the inequality for every $0<r<1$.

### Boost

Given a log likelihood ratio $\ell$ for red against blue, use reciprocal factors

$$
(\alpha',\beta')=(e^{\ell/2}\alpha,e^{-\ell/2}\beta).
$$

Their product is one, so $\mu$ stays fixed. The odds acquire the factor $e^\ell$ when the denominator is positive. On every nonempty record, including either certainty, `prob_boost` gives exactly the [Bayesian update](../lean/Equus/BayesianEvidence.lean)

$$
p'=\frac{p e^\ell}{p e^\ell+1-p}.
$$

Boosts compose by adding log likelihood ratios. The choice of reciprocal factors fixes the scale of the posterior. Bayes’ rule on probabilities alone leaves a common factor free. The identity is exact for every finite $\ell$. Approximating the same update by [R-rule turns](../four-equations/bayesian-evidence.md) still requires the evidence to fit the allowed targets.

## Where Clifford algebra enters

The [matrix proof](../lean/Equus/CliffordBoost.lean) uses a real representation of $\mathrm{Cl}(1,1)$.

$$
\gamma_0=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad
\gamma_1=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\quad
B=\gamma_1\gamma_0=\begin{pmatrix}1&0\\0&-1\end{pmatrix}.
$$

The basis vectors anticommute and square to $I$ and $-I$ respectively. Consequently $B^2=I$. The support vector has a particularly simple form.

$$
X=s\gamma_0+d\gamma_1=
\begin{pmatrix}0&2\alpha\\2\beta&0\end{pmatrix},
\qquad X^2=\mu^2 I.
$$

A count adds one of the two null vectors $\gamma_0\pm\gamma_1$. Discounting multiplies $X$ by $r$. Lean verifies the matrix exponential and its action by left multiplication,

$$
X'=e^{hB}X=(\cosh h\,I+\sinh h\,B)X,\qquad h=\ell/2.
$$

This reproduces both updated supports. For a nonempty hand with $v=2p-1$ and $w=\tanh h$, it also gives $v'=(v+w)/(1+vw)$.

## The Four Equations supply a boost

In the [finite control problem](../four-equations/finite-horizon.md), suppose the two states are red and blue. At the current state $i$ take the passive row $P(i,\cdot)$ as the support pair. Let $Z_m=P^m e^{-C}$ be the backward weights with $m$ further moves **after** this decision. The log likelihood ratio to supply is

$$
\ell_m=\log\frac{Z_m(\mathrm{red})}{Z_m(\mathrm{blue})}.
$$

Boost the row and read its probability of red. Writing $p=P(i,\mathrm{red})$ gives

$$
p'=\frac{p Z_m(\mathrm{red})}
{p Z_m(\mathrm{red})+(1-p)Z_m(\mathrm{blue})}
=\frac{P(i,\mathrm{red})Z_m(\mathrm{red})}{Z_{m+1}(i)}.
$$

This is the optimal Doob transition. [`policy_eq_doob`](../lean/Equus/BoostControl.lean) proves equality of both entries at every state and time, including rows with zeros. For a strictly positive passive matrix, `policy_optimal` applies the Four Equations theorem to show that the boost policy attains the minimum cost at **every finite horizon**.

The [two-draw urn](../four-equations/two-draw-urn.md) makes the timing visible. With replacement, the first draw cannot affect the later flash. The two continuation weights agree, so the first boost is zero. On the final draw the flash has likelihood ratio $1/4$. Starting from $(4,1)$, the boost gives $(2,2)$. Total support falls from 5 to 4, while $\mu$ stays at 4. The original price $\log(5/4)$ is exactly the cost previously found for changing the first draw unnecessarily.

## What Norm can test

Read the two coordinates as passes and misses while holding the same response. With fixed discount $r$ and one report per hold, `clock` proves that every history of $n$ holds starting empty has the same total,

$$
s_n=\sum_{j=0}^{n-1}r^j.
$$

A pass followed by a pass and a miss followed by a pass both give total $1+r$ and the same latest report. Their balances differ by $2r$. That is a distinction Norm could keep even when the hand stays at half. The identity holds before rounding or clipping.

The optimal control calculation above was given the transition matrix and the goal. Norm sees cues and reports about its own decisions. The [two-timescales experiment](two-timescales.md#what-would-forgetting-earlier-reports-cost) asks whether remembering the balance ever reverses the cheaper choice between holding and reopening. The [nested records proof](nested-records.md#a-clock-and-a-balance) shows that once the gate knows its age the total adds nothing. After two holds, a single comparison on the exact balance recovers the earlier report if the latest is known. The [four-way results](four-way.md) show how the learned gates used a three-bit balance.

## Check the proofs

After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus
lake env lean CheckExtendedGeometry.lean
~~~

The [exact examples](../lean/CheckExtendedGeometry.lean) cover empty and one-sided records, the two balanced hands, opposite cue orders, matched feedback histories, the [angular Bayesian path](../lean/Equus/BayesianConvergence.lean) and the urn.

[Back to R-Equus](README.md)
