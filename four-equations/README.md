# From heat to agency

Given a clue about where a random walk ended, which paths probably led there? Now give the same clue to someone steering a new walk. How should they bias each step?

**Our thesis** is that propagation, free energy, variational inference and optimal control give the same value when the controller can choose transition probabilities and pays relative entropy for changing them. In the Brownian case, the propagation is heat flow. When the terminal cost is the negative log-likelihood of the clue, the optimal controller generates exactly the Bayesian posterior over paths.

Lean 4 now checks this established identity [for every finite horizon](finite-horizon.md). We can use the optimum to test a [simple rotor](#the-geometry-of-the-r-rule) as a practical approximation. This takes us back to a question at the heart of [Equus](../README.md). **How much must a learner remember to act nearly as well as the optimal controller?**

[What should a learner leave alone?](assessment.md) explores what the proofs and experiments contribute, how they build on earlier work and what to test next.

## Why the path matters

Draw a ball from an urn, replace it and draw again. Each draw gives red with probability $0.8$ and blue with probability $0.2$. A sensor looks only at the second ball. It flashes with probability $0.2$ for red and $0.8$ for blue. We see a flash. Given the flash, the second ball was equally likely to have been either colour. The first is still 80% likely to have been red.

To generate new pairs consistent with the flash, we can change the odds before each draw. Each change has a price, measured by [relative entropy](#4-optimal-control).

| Policy | Red on draw 1 | Red on draw 2 | Cost above the optimum |
| --- | ---: | ---: | ---: |
| Leave the first draw alone | 80% | 50% | 0 |
| Make both draws fair | 50% | 50% | 0.2231 nats |

Both policies get the final distribution right. The [two-draw proof](two-draw-urn.md) shows that the entire $\log(5/4)$ penalty comes from changing the first draw. The example also shows how learning something can **increase** uncertainty about the second ball.

## The four equations

Start at $x$ and take $N$ steps on a finite state space. The passive transition matrix $P$ describes what happens without intervention. Every entry is positive and each row sums to one. Write $X_t$ for the state at step $t$, $\mathbb{P}_x$ for the resulting distribution over paths and $C(z)$ for a real-valued terminal cost at $z$. We use natural logarithms and measure costs in nats. Each equation gives the same number $F(x)$.

### 1. Propagation

Give each endpoint weight $e^{-C(z)}$. Average those weights back through the possible steps, then take the negative logarithm. This is the finite analogue of heat propagation.

$$
F(x)=-\log\!\left((P^N e^{-C})(x)\right).
$$

### 2. Free energy

Average the same weight over whole walks under the passive dynamics. The negative log of this average is the dimensionless free energy relative to that process.

$$
F(x)=-\log \mathbb{E}_{\mathbb{P}_x}\!\left[e^{-C(X_N)}\right].
$$

### 3. Variational inference

Choose any probability distribution $Q$ over paths starting at $x$. Pay the expected terminal cost plus the Kullback–Leibler divergence (KL) from the passive path distribution. For finite distributions we use $D_{\mathrm{KL}}(q\Vert r)=\sum_{i:q_i>0}q_i\log(q_i/r_i)$ with positive reference probabilities $r_i$.

$$
F(x)=\min_Q\left\{
\mathbb{E}_Q[C(X_N)]+D_{\mathrm{KL}}(Q\Vert\mathbb{P}_x)
\right\}.
$$

### 4. Optimal control

Choose a transition row $K_t(\cdot\mid s)$ at each time $t$ and state $s$. Write $Q^K$ for the resulting path distribution. The controller pays for changing the odds at the states it actually visits.

$$
\begin{aligned}
F(x)&=\min_K J(K),\\
J(K)&=\mathbb{E}_{Q^K}\!\left[
C(X_N)+\sum_{t=0}^{N-1}
D_{\mathrm{KL}}\!\left(K_t(\cdot\mid X_t)\Vert P(\cdot\mid X_t)\right)
\right].
\end{aligned}
$$

Equation 3 allows a choice over whole histories. In equation 4, the controller can use just the time and current state. That is enough to attain the same minimum. Restricting the available actions or the family of distributions can break the equality.

## What is already known

[Todorov](https://proceedings.neurips.cc/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf) showed how a KL control cost makes the transformed control problem linear. [Kappen, Gómez and Opper](https://link.springer.com/article/10.1007/s10994-012-5278-7) describe the connection to probabilistic inference over paths.

The Gibbs variational principle gives a unique optimal path distribution $Q^\star$. It reweights each passive path $\omega$ according to its endpoint. Write $Z(x)=e^{-F(x)}$.

$$
Q^\star(\omega)=\frac{\mathbb{P}_x(\omega)e^{-C(\omega_N)}}{Z(x)}.
$$

For a positive likelihood $L(y\mid z)$, set $C(z)=-\log L(y\mid z)$. Then $Z(x)$ is the evidence for $y$ given $x$, and $Q^\star$ is the posterior. A policy that generates it is the **Doob $h$-transform**.

$$
h_t=P^{N-t}e^{-C},\qquad
K_t^\star(z\mid s)=P(z\mid s)\frac{h_{t+1}(z)}{h_t(s)}.
$$

Here $h_t(s)$ tells us how much weight to expect at the end if we start from $s$ with $N-t$ steps left. A possible next step gets more weight when it leads to promising continuations.

### Where heat enters

For passive Brownian motion $dX_t=\sqrt{2\alpha}\,dW_t$ starting at $x$ in $\mathbb{R}^d$, propagation solves the heat equation $\partial_\tau\psi=\alpha\Delta\psi$ with $\psi(0,z)=e^{-C(z)}$. Take $\alpha,T>0$ and a bounded smooth cost with bounded first and second derivatives. With $\mathbb{P}_x$ now the Brownian path law, the four expressions become

$$
\begin{aligned}
F_T(x)
&=-\log\!\left((e^{T\alpha\Delta}e^{-C})(x)\right) \\
&=-\log \mathbb{E}_{\mathbb{P}_x}\!\left[e^{-C(X_T)}\right] \\
&=\min_{Q\ll\mathbb{P}_x}\left\{\mathbb{E}_Q[C(X_T)]+D_{\mathrm{KL}}(Q\Vert\mathbb{P}_x)\right\} \\
&=\inf_u\mathbb{E}\!\left[C(X_T^u)+\frac{1}{4\alpha}\int_0^T\lVert u_t\rVert^2\,dt\right].
\end{aligned}
$$

The drift $u$ can use information available up to the current time and must have finite expected energy. It steers $dX_t^u=u_t\,dt+\sqrt{2\alpha}\,dW_t$ from $x$. The optimal drift $2\alpha\nabla\log\psi(T-t,z)$ uses the **time remaining**. The coefficient of the effort term is tied to the noise level. Interpreting this cost as physical work requires a further model.

See [Boué and Dupuis](https://doi.org/10.1214/aop/1022855876) for the variational formula and [Lehec, §2.5](https://arxiv.org/pdf/1006.3028#page=9) for the drift. The continuous case is background for the finite project.

## Work in progress

| Question | What we know | What to try next |
| --- | --- | --- |
| How did the R-rule land on the [Fisher–Rao sphere](#why-square-the-coordinates)? | [Lean confirms](#two-goals-for-the-binary-r-rule) that the gain is the speed of the forecast per unit of Fisher–Rao length. [Half the log likelihood ratio, with a minus sign](bayesian-evidence.md), gives the Bayesian response to first order. | [The error falls at least as fast as $1/n$](bayesian-evidence.md#how-fast-do-smaller-turns-approach-bayes) when all $n$ targets fit. What happens if the hand clips a target? |
| Can [certainty act as a ratchet](#when-one-question-settles-can-we-open-another) and uncertainty as a hinge? | [Passing on a bit](escape.md#what-changed) left a 99% red detector able to revise its answer. Writing the bit back into the detector froze it. | Compare the rotor with a running average at matched steady error. |
| Can a learner escape a bad commitment? | [Two fixed hands](escape.md) can recover by changing which hand acts. Waiting for confirmation cuts false alarms but delays a switch. | [Two hands learn their roles](roles.md), but a [third job](competition.md) can displace a colour. Can using the mean during training protect both colours? |

**[A first two-state test](escape.md).** When the optimal red probability fell from 0.99 to 0.01, we started the learner at 0.99 or 1. Starting at certainty, replacing a duplicate red hand with a blue one cut the expected excess cost from 55.26 to 7.07 nats over 12 decisions. The selector needed two contrary cues to switch. We supplied the second hand in advance.

**[Finding and keeping the other hand](discovery.md).** With two local trials per tick, the population found the exact blue hand within 12 ticks with probability 69.58%. When blue returned after 12 ticks of red, protecting the idle reserve during red cut expected return cost from 21.67 to 7.38 nats.

**[Learning both roles](roles.md).** Start both hands at even odds with no colour assigned to either. After 12 ticks of blue and 12 of red, the hands favoured opposite colours with probability 98.81%. With their angles then frozen, the same pair finished correctly in both a blue and a red continuation with probability 94.72%.

**[Three responses, two places](competition.md).** Among pairs that stored both colours after blue then red, 93.26% still held both after another 12 ticks of red. After 12 ticks of even odds, only 0.21% did. Setting the other hand active before the change reversed which colour usually survived.

A three-site extension could track [mean width](shared-bit.md#a-possible-benchmark-for-equus) as State, Action and Norm change. Does their disagreement predict the extra cost of the next decision?

## What Lean 4 checks

We develop the proofs in public, using Codex to help write them and Lean to check them.

### What does it cost to forget one bit?

- [x] [One-step control](forgetting-one-bit.md). A fair cue selects the optimal red probability $p$ or $1-p$, with $0<p<1$. If both cues leave the same record, the unique best choice is $1/2$. The [least extra cost](../lean/Equus/ForgettingBit.lean) is $-\log(2g(p))$ nats, using the original R-rule gain $g(p)=\sqrt{p(1-p)}$. Keeping the cue eliminates this excess.
- [x] [Four Beats](../lean/Equus/FourBeatsCost.lean). Taking the readings after a common nod as the two targets, the whole silent trace leaves an excess of $\tfrac12\log 2$ nats even for the best controller.

### One transition on a finite state space

- [x] [Gibbs variational identity](gibbs.md). For any finite passive row $p$ and real costs $c$, the unique optimal row is $q_i^\star=p_i e^{-c_i}/Z$ with $Z=\sum_i p_i e^{-c_i}$. Every candidate $q$ pays $-\log Z+D_{\rm KL}(q\Vert q^\star)$. [Lean](../lean/Equus/Gibbs.lean) includes zero probabilities and the Bayesian special case. The [checks](../lean/CheckGibbs.lean) cover an impossible outcome and agreement with the binary KL formula.

### Two draws with replacement

- [x] [The two-draw urn](two-draw-urn.md). The unique optimum leaves the first draw alone and makes the second fair after either colour. The [two-step chain rule](../lean/Equus/TwoStep.lean) splits the excess cost between decisions. [Lean verifies](../lean/Equus/TwoDrawUrn.lean) that making both draws fair costs exactly $\log(5/4)$ extra nats, including the rounding to 0.2231.

### The four equations for any finite number of steps

[The finite-horizon proof](finite-horizon.md) covers every number of steps, including zero, for a strictly positive passive transition matrix.

- [x] [Matrix propagation](../lean/Equus/Doob.lean) agrees with the sum over weighted paths.
- [x] [The variational problem](../lean/Equus/FourEquations.lean) has a unique optimal path distribution. For a positive terminal likelihood it is the Bayesian posterior.
- [x] The [Doob transition rows](../lean/Equus/Doob.lean) sum to one, generate $Q^\star$ and attain the same minimum using only the current state and time remaining.
- [x] The [KL chain rule](../lean/Equus/FinitePaths.lean) accounts for the excess cost of **every** candidate Markov policy, including [deterministic choices](../lean/CheckFourEquations.lean).

The last result gives us a way to evaluate an approximation. In the urn example, all 0.2231 nats of excess cost come from the first draw.

$$
\begin{aligned}
J(K)-F(x)
&=D_{\mathrm{KL}}(Q^K\Vert Q^\star)\\
&=\sum_{t=0}^{N-1}\mathbb{E}_{Q^K}
\left[D_{\mathrm{KL}}\!\left(K_t(\cdot\mid X_t)\Vert K_t^\star(\cdot\mid X_t)\right)\right].
\end{aligned}
$$

This tells us where along the walk the controller paid too much. It combines the Gibbs variational identity with the [chain rule for relative entropy](https://sites.stat.columbia.edu/liam/teaching/neurostat-spr11/papers/EM/Cover%26Thomas-Ch2.pdf#page=12). [CSLib Frontier](https://www.cslib.io/cslib-frontier/CslibFrontier/Probability/DonskerVaradhan.html) and [Mathlib](https://leanprover-community.github.io/mathlib4_docs/Mathlib/InformationTheory/KullbackLeibler/ChainRule.html) document related results. Those modules are outside the [existing project’s dependencies](../lean/lake-manifest.json), pinned for [Lean 4.28.0](../lean/lean-toolchain).

### Two goals for the binary R-rule

We use the existing [forecast and update](../lean/Equus/GeometricAllowance.lean) with $\epsilon=0$, $p=\cos^2\theta$ and $0<\theta<\pi/2$.

- [x] [Fisher–Rao gain](../lean/Equus/RRuleGeometry.lean). The binary Fisher information gives $ds^2=4\,d\theta^2$. The rate of change of the forecast per unit of Fisher–Rao length, $\left|dp/ds\right|$, equals the original gain $\sqrt{p(1-p)}$.
- [x] [Natural-gradient step](../lean/Equus/RRuleGeometry.lean). For a fixed target $a\in[0,\pi/2]$, the squared Hellinger distance is $1-\cos(\theta-a)$. For $\eta>0$, `update 0 η θ a` takes one step along the negative Fisher natural gradient of this loss with step size $4\eta\sqrt{p(1-p)}$.

### What signal matches Bayesian evidence?

- [x] [First-order agreement](../lean/Equus/BayesianEvidence.lean). Let $\ell=\log(L_R/L_B)$ for positive red and blue likelihoods. When the step size is also the fraction of evidence applied, the original turn matches Bayes to first order exactly when $\sin(a-\theta)=-\ell/2$. A first-quadrant target exists exactly when $-2\sqrt p\leq\ell\leq 2\sqrt{1-p}$.
- [x] [Convergence to Bayes](../lean/Equus/BayesianConvergence.lean). Split one observation across $n$ equal turns and recompute the target each time. Whenever all targets fit, the forecast error is at most $|\ell|(e^{|\ell|/2}-1)/(16n)$. If they fit for all sufficiently large $n$, the forecasts converge to the posterior.
- [x] [The cost of approximating Bayes](bayesian-cost.md). With $n$ feasible turns per decision, [Lean](../lean/Equus/BayesianCost.lean) bounds the binary KL cost by a constant times $1/n^2$. For a fixed finite horizon and strictly positive two-state dynamics, the same rate bounds both the excess control cost and the KL divergence of the whole path from the optimum.
- [x] [One test for every subdivision](bayesian-cost.md#one-test-for-every-subdivision). The exact posterior passes the evidence test if and only if every turn count fits. Measuring error in half log odds gives a [uniform excess-cost bound](../lean/Equus/UniformBayesianCost.lean) of $T/[2(2n-1)^2]$ nats for any feasible subdivision over $T$ decisions.

In the [urn example](bayesian-evidence.md#how-fast-do-smaller-turns-approach-bayes), Lean verifies that the targets always fit and that nine or more turns guarantee a forecast error below one percentage point. The [two-draw checks](../lean/CheckBayesianCost.lean) also put the excess cost below 0.0004 nats.

### Price curvature and prediction loss

For the [shared-bit example](shared-bit.md#the-connection-to-the-r-rule) in [Feng, Proposition 19.1](https://arxiv.org/pdf/2612.21913#page=127), let $s$ denote log radius. Use natural logs and Feng's choice of scale.

$$
U(s)=3\log(1+e^{2s}),\qquad
p_s=\frac{e^{2s}}{1+e^{2s}},\qquad
P_s=(1-p_s,p_s).
$$

- [x] [Price curvature](../lean/Equus/PriceCurvature.lean). For every real $s$, $U''(s)=12p_s(1-p_s)=12g(p_s)^2$, where $g(p)=\sqrt{p(1-p)}$ is the original R-rule gain. The curvature reaches its maximum of 3 only at even odds.
- [x] [Tangent gap and KL divergence](shared-bit.md#what-does-the-tangent-gap-measure). For all real $s,h$, $U(s+h)-U(s)-hU'(s)=3D_{\mathrm{KL}}(P_s\Vert P_{s+h})$. Dividing by three gives the excess log loss when $P_s$ generates the observations and $P_{s+h}$ supplies the forecast.

[Starting at even odds](shared-bit.md#starting-at-even-odds), this loss equals $\tfrac12\log(U''(0)/U''(h))$, the least cost of forgetting a fair cue that selects between $p_h$ and $1-p_h$. The [Lean checks](../lean/CheckPriceCurvature.lean) recover the urn's $\log(5/4)$ penalty at $h=\log 2$.

## The geometry of the R-rule

**How much does it cost to be slow to change your mind?** A light misses a beat. Keeping our clock steady may be sensible if fog hid one flash. What if the rhythm has changed?

The rotor uses the angle $\theta$ of a clock hand to forecast the probability $p$ of a flash. An observation supplies a target angle $a$ and $\eta$ sets the learning rate. The simplest update is

$$
p=\cos^2\theta,\qquad
\theta'=\theta+\eta\sqrt{p(1-p)}\sin(a-\theta).
$$

The [existing Lean results](../lean/Equus/GeometricAllowance.lean) show when this hand freezes at certainty (`original_stuck`) and when a modified gain lets it move again (`revises_certainty`).

### Why square the coordinates?

For positive probabilities $p_b$ summing to one, let $\psi_b=\sqrt{p_b}$. The vector $\psi$ lies on the positive part of the unit sphere. Squaring each component recovers its probability. This Born-like rule has a classical explanation in [information geometry](https://arxiv.org/pdf/2304.14885#page=14).

The squared length of a small displacement $v$ in a metric $g$ is $v^\top g v$. For a change in probabilities with $\sum_b dp_b=0$, the Fisher–Rao metric gives

$$
ds^2=\sum_b\frac{(dp_b)^2}{p_b}
    =4\sum_b(d\psi_b)^2,\qquad \|\psi\|^2=1.
$$

We can measure lengths using Euclidean coordinates while the surface remains spherical. Fisher–Rao distance is twice the length of the shorter great-circle arc on this unit sphere. A unit rotor $R$ preserves the norm under $\psi'=R\psi\widetilde{R}$. A turn in a fixed plane containing $\psi$ traces a great-circle arc, a Fisher–Rao geodesic while it stays in the positive region. Successive turns in different planes can change course.

### Where the gain comes in

For two outcomes the hand is $\psi=(\cos\theta,\sin\theta)$ in the first quadrant. In the interior,

$$
ds^2=\frac{(dp)^2}{p(1-p)}=4(d\theta)^2,
\qquad
\left|\frac{dp}{ds}\right|=\sqrt{p(1-p)}.
$$

**The R-rule's gain is exactly how fast the forecast changes per unit of Fisher–Rao distance.** Using that gain to damp the turn is a modelling choice.

For a fixed target angle $a$ in the first quadrant, the [squared Hellinger distance](https://cs.brown.edu/courses/csci1951-w/lec/lec%2011%20notes.pdf#page=3) to the target distribution is $1-\cos(\theta-a)$. At an interior angle the negative Fisher natural gradient of this loss is $\tfrac14\sin(a-\theta)$. The R-rule follows that direction with a step size of $4\eta\sqrt{p(1-p)}$.

### What does it cost to share one bit?

In [Euclidean tensor geometry](https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf#page=2), the spectral price of one binary label shared across several sites is the normalized mean width of their convex hull. For three sites it is half the perimeter of their triangle.

[Feng's weighted example](https://arxiv.org/pdf/2612.21913#page=127) keeps the triangle fixed and varies the odds of the two labels. The [price curve](#price-curvature-and-prediction-loss) bends most where the R-rule gain is largest. Starting at even odds and moving to four-to-one, the gap above the tangent divided by three is $\log(5/4)$ nats. That is exactly the extra cost of making the first draw fair in [our urn example](#why-the-path-matters).

Could we use this geometry to measure disagreement among State, Action and Norm? [The shared-bit note](shared-bit.md) explores that possibility and explains what we would need to establish before calling it a lower bound on the cost of synchronising them.

## What is still speculative

The KL terms in [equation 3](#3-variational-inference) and [equation 4](#4-optimal-control) have the same [local geometry](https://www.jmlr.org/papers/volume18/14-467/14-467.pdf#page=7). For nearby distributions, KL is half the squared Fisher–Rao distance to second order. Moving closer to an observation in Hellinger distance gives no guarantee of reducing the cost of a whole path. We use Bayes as a benchmark for the approximation.

The [two-state test](escape.md#should-we-wait-for-confirmation) compares an isolated false alarm with a lasting change using a noisy sensor. Does the rotor adapt faster than a running average after a change, at the same level of error on steady nights? The rates in that test were fixed in advance.

To test **control**, we also need to specify how the hand selects transition probabilities and account for any memory it retains beyond the current state. Then we can measure excess cost over whole paths. A fair comparison would give competing rules the same observations, storage and computation.

### When one question settles, can we open another?

We suspect that learning can alternate between **settling a distinction** and **opening a new one**. A detector might pass one bit per beat to the next layer, *flash* or *no flash*. That record acts as a ratchet. The next layer can learn a rhythm without reconsidering every flicker, even while the detector remains free to revise its judgement on future beats.

For a binary forecast, entropy and the original rotor gain $\sqrt{p(1-p)}$ both vanish at $0$ and $1$. Both peak at $p=1/2$, where entropy is $\log 2$ nats and the gain is $1/2$. A given signed discrepancy has its greatest influence on the hand there. Whether noise or an extra orthogonal turn keeps a belief near that point depends on the dynamics.

Now ask [whether there are two lights](../The-Cost-of-a-Difference.md#the-other-light). With neither answer favoured, we could start a second hand at $1/2$. But it cannot recover the bearing of a flash we failed to record. At a fixed memory budget, could we keep just one bit for each flash decision and spend the bits saved on bearing? Would we notice the second light sooner? How often would we imagine one on a foggy night?

**Committing to an action has a measurable price.** If we always take a step the optimal policy would choose with probability $q$, the excess cost at that state and time is $-\log q$ nats per visit. That is about $0.0101$ at $q=0.99$ and $0.6931$ at $q=0.5$. This measures the cost of forcing a transition. We still have to measure what we save by storing a decision as a bit.

### Can a population change its mind when every hand is stuck?

Suppose one hand is certain of red and another is certain of blue. Neither moves under the original R-rule. Yet on the [second draw](#why-the-path-matters) a controller that chooses between them with equal probability gets the odds exactly right. The ability to change can live in **which hands we keep and how we choose among them**.

**Within a learner**, the R-rule decides how far to turn the hand after each observation. **Across learners**, we can try different rules for turning it. Comparing a rotor with a running average is a benchmark. The comparison becomes part of **variation, selection and retention (VSR)** when the results help decide which learners survive and which variants we try next. In [inertial VSR](../enriched-four-strokes.md#retain), offspring also inherit part of a parent's last direction of change.

Our [proposed Lean test](inertial-vsr.md) asks how the excess cost falls as the learner gets more chances to find and keep a missing response. Whether inherited momentum helps it do so sooner is a separate question.

### Can VSR select its own rules?

We took a first step in [Four Beats](../four-beats/retention.md#what-did-we-supply). One population learnt how to respond to the music. Across many practice duets, a second population evolved rules for deciding which teams to keep and when to bring them back.

We could apply VSR **recursively**. Let the second population vary the rules for generating offspring as well as the rules for retention. How wide a variation should we try after a run of mistakes? How long should we keep a losing team? Score each set of rules by how well the populations it guides cope with later changes. We could then use the same process to select the second population's own rules for variation and retention.

Does another level help on unfamiliar changes once we count the memory, trials and computation used at every level?

[Original post, including the earlier claims](4eq-thesis-post.txt) · [Project note](project-note.md) · [Feasibility review and numerical checks](feasibility-review.md)
