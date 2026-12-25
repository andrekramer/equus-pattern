# From heat to agency

**The finite identity is worth formalizing in Lean. The rotor is worth testing against it.** The first is established mathematics. The second needs a precise account of what the rotor observes and what it controls. This is a feasibility review. No new proofs were attempted.

> Given a passive random process and a terminal observation, what is the least costly way to make the process behave as if it had seen that observation? When the controller can choose transition probabilities and pays relative entropy for changing them, the optimal path distribution is exactly the Bayesian posterior.

## What the four expressions share

Take a finite Markov chain with a fixed starting state $x$, horizon $N$, strictly positive transition matrix $P$ and real terminal cost $C$. Write $\mathbb P_x$ for its path law. Use natural logs and unit inverse temperature. The common value is

$$
F(x)=-\log (P^N e^{-C})(x)
    =-\log \mathbb E_{\mathbb P_x}[e^{-C(X_N)}].
$$

| Reading | What is exact | Where it stops |
| --- | --- | --- |
| Propagation | $P^N$ averages the terminal weight over possible futures. | An arbitrary Markov matrix gives a discrete analogue of heat propagation. The heat PDE needs its own generator. |
| Free energy | $F$ is the negative log normalizing constant relative to the passive law. | Identifying it with a physical free energy or work in joules requires a physical model and units. |
| Inference | Over all path laws $Q$ starting at $x$, the minimum of $\mathbb E_Q C(X_N)+D_{\rm KL}(Q\Vert\mathbb P_x)$ is $F(x)$. | A restricted model family can miss the optimum. |
| Control | Time-dependent Markov policies attain the same minimum with expected terminal cost plus the expected sum of transition KLs. | A controller with a fixed menu of actions may be unable to realize those transitions. |

The **unique optimal path law** $Q^*$ weights each passive path by $e^{-C(X_N)}$ and renormalizes. Its final distribution is $q^*(z)\propto P^N(x,z)e^{-C(z)}$. The passive probability matters. With $C(z)=-\log L(y\mid z)$ for positive likelihoods, $F(x)=-\log p(y\mid x)$ and the entire optimal path law is the posterior given $x,y$.

This is the setting of [Todorov's linearly solvable control](https://proceedings.neurips.cc/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf) and [Kappen, Gómez and Opper, §2](https://link.springer.com/article/10.1007/s10994-012-5278-7). The latter already connects control, path inference and the log normalizer.

## The most useful Lean target

Ask how much **any** approximate controller costs above the optimum. Let $K_t$ be its transition probabilities, $Q^K$ its path law and $J(K)$ its expected terminal cost plus the expected sum of KLs relative to $P$. The benchmark policy is the Doob transform

$$
h_t=P^{N-t}e^{-C},\qquad
K_t^*(z\mid s)=P(s,z)\frac{h_{t+1}(z)}{h_t(s)}.
$$

The target statement combines the Gibbs variational identity with the [chain rule for relative entropy](https://sites.stat.columbia.edu/liam/teaching/neurostat-spr11/papers/EM/Cover%26Thomas-Ch2.pdf#page=12).

$$
J(K)-F(x)=D_{\rm KL}(Q^K\Vert Q^*)
=\sum_{t=0}^{N-1}\mathbb E_{Q^K}
D_{\rm KL}\!\left(K_t(\cdot\mid X_t)\Vert K_t^*(\cdot\mid X_t)\right).
$$

It measures error in nats on states the candidate actually visits. Here $Q^*$ is the path law of $K^*$. A zero gap identifies that law. Policy choices at unreachable states can differ.

**Why a posterior fixed point is too weak.** Imagine two draws. Every passive row is $(0.8,0.2)$ and only the last draw supplies evidence, with likelihoods $(0.2,0.8)$. The optimal controller leaves the first draw alone and makes the last one fair. Making both draws fair produces exactly the same final posterior and costs an extra **0.2231 nats**. This is the distinction between getting the answer right and taking an unnecessarily expensive route.

## Does the rotor approximate Bayes?

The [square-root coordinates of categorical probabilities](https://arxiv.org/pdf/2304.14885#page=13) give genuine Fisher–Rao geometry up to scale. The choice of direction and speed still determines which objective, if any, the update follows.

**A stress test independent of the evidence encoding.** Take the original [scalar rule](../lean/Equus/GeometricAllowance.lean) with $\epsilon=0$ and $0<\eta\leq 1$. Start at $p=0.99$ and observe likelihoods $(0.01,0.99)$. Bayes gives $0.50$. The hand needs a turn of about $0.685$ radians to get there. Its maximum angular budget is only $0.0995$ radians, leaving the forecast above $0.96$ for any target angle. A multi-step approximation is still plausible.

**A test of what the impression means.** Start at $p=\cos^2\theta=0.8$, take $\epsilon=0$ and $\eta=1$, and use first-quadrant angles. For this test only, encode an observation by $\cos^2 a=L_1/(L_1+L_2)$. The draft leaves that encoding open. Compare one turn $\theta'=\theta+\sqrt{p(1-p)}\sin(a-\theta)$ with one Bayesian update.

| Likelihoods $(L_1,L_2)$ | Bayes | Rotor $\cos^2\theta'$ | Excess cost in nats |
| --- | ---: | ---: | ---: |
| $(0.8,0.2)$ | 0.9412 | 0.8000 | 0.1147 |
| $(0.5,0.5)$ | 0.8000 | 0.6903 | 0.0336 |
| $(0.2,0.8)$ | 0.5000 | 0.5814 | 0.0133 |

The first row is the telling one. The hand already points at the impression, so changing the learning rate cannot make it turn. Bayes treats the observation as fresh evidence. The second row tests whether uninformative evidence leaves the belief alone. The third shows that learning from an observation can **increase** uncertainty. The table assesses one encoding.

Three questions decide whether a stronger claim is plausible.

1. **What moves?** Rotating each branch separately preserves every squared branch norm and freezes probabilities defined by their ratios. A joint rotation of the binary square-root vector can redistribute weight between its two components.
2. **Which dynamics?** For a binary prior $r$ and positive likelihoods, likelihood tempering $q_s\propto r L^s$ reaches the posterior at $s=1$. Continuing reuses the evidence. Fisher–Rao descent on KL to a fixed posterior instead treats it as an equilibrium. A shared $p(1-p)$ factor cannot select between them. See [Chopin, Crucinio and Korba](https://proceedings.mlr.press/v235/chopin24a.html).
3. **What happens at the optimum?** The combined direction must produce no tangential motion there. The twist $IN$ is perpendicular to the norm vector $N$ when defined. It can still move the state away from the optimum. Normalizing $G$ also discards magnitude and needs a rule at $G=0$. Even a correct equilibrium leaves descent, convergence and finite-step error to assess separately.

## What Lean changes

- **Good first project.** Finite sums, arbitrary finite horizon, positive passive rows, real costs and a fixed start. The substantive work is relating path laws to transition costs and checking the explicit policy realizes the optimum. Keep zero-mass terms explicit. For sparse passive rows require support inclusion, since `Real.log 0 = 0` in Lean.
- **Library check.** The [local project](../lean/lean-toolchain) pins Lean 4.28.0. Its [Mathlib revision](../lean/lake-manifest.json) includes KL divergence, tilted measures and `spinGroup`. [CSLib Frontier](https://www.cslib.io/cslib-frontier/CslibFrontier/Probability/DonskerVaradhan.html) documents Gibbs optimality and the exact excess KL. [Current Mathlib](https://leanprover-community.github.io/mathlib4_docs/Mathlib/InformationTheory/KullbackLeibler/ChainRule.html) documents a joint-measure chain rule. Those latter modules are outside the inspected local pin. No claim of a first formalization is warranted.
- **Separate, much larger project.** For Brownian noise $\sqrt{2\alpha}$ on $\mathbb R^d$, $\alpha>0$, finite horizon, smooth bounded cost with bounded first two derivatives and adapted finite-energy controls, the draft's $1/(4\alpha)$ is correct. The feedback is $2\alpha\nabla\log h(t,z)$ with $h(t,z)=(e^{(T-t)\alpha\Delta}e^{-C})(z)$. This uses time remaining and the propagated weight. The general variational formula uses an infimum. Attainment needs hypotheses. See [Boué and Dupuis](https://doi.org/10.1214/aop/1022855876), [Lehec, §2.5](https://arxiv.org/pdf/1006.3028#page=9) and the [Lean Brownian motion project](https://github.com/RemyDegenne/brownian-motion).

## How far the analogies go

Keep the rotation analogy to [individual heat modes](https://www.math.toronto.edu/mpugh/simple_pde_examples.html). Different modes decay at different rates and a constant mode can survive. Likewise, absorbing endpoints depend on the update law. The repository's `original_stuck` and `revises_certainty` already distinguish two such rules. In [`equally_certain`](../lean/Equus/OrientedDifference.lean), two retained states with the same certain reading even respond differently to the same input.

**The research question for Equus** is how much information a rotor must retain to stay within a given excess cost over several steps. Compare it with a simple controller given the same observations, memory and computation. Supplying the exact posterior or optimal policy as the aim would hide the work of inference.
