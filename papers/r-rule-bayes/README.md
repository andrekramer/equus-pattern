# Can smaller turns always recover Bayes?

[aiXiv:2701.00067](https://aixiv.online/abs/2701.00067) · [Two-page PDF](r-rule-bayes-extended.pdf) · [LaTeX](r-rule-bayes-extended.tex) · [Proofs and experiments](r-rule-bayes-extended-source.zip) · [AI contribution](research-summary-extended.md)

Page two opens with Proust and asks which bit it pays to remember. The [additional Lean proofs](CheckHostTurn.lean) recover the neuron paper’s pair loss, apply the posterior test to both Monty Hall hosts and derive the two readings of the R-rule at zero expected turn.

## A reading guide to the Four Equations

**How much of inference, learning and agency can be understood as knowing which probabilities to change, which to leave alone, and what it costs to get that distinction wrong?**

1. [From heat to agency](../../four-equations/README.md) introduces the four ways to calculate the value of a random walk and explains where heat flow enters the picture.
2. [The two-draw urn](../../four-equations/two-draw-urn.md) makes the question concrete. A sensor sees only the second draw. Making both draws fair gets the final odds right but wastes 0.2231 nats on the first draw.
3. [The finite-horizon equivalence](../../four-equations/finite-horizon.md) shows why steering one step at a time can achieve the same minimum cost as choosing a distribution over whole paths.
4. [The Lean proofs](../../lean/Equus/FourEquations.lean) let you check the equivalence in `four_way`, see when the optimal path law is the Bayesian posterior in `bayes_optimal`, and trace the cost of each decision in `excess`.

## Notes for a future revision

These notes collect aiXiv’s three suggestions for [version 1](https://aixiv.online/pdf/2701.00067v1) and subsequent reader feedback. The paper and its source archive are unchanged.

### Page 1 · Which probability must reach 48.05%?

For the flash, $\ell=-\log 4$. The threshold $b=(\log 2)^2\approx 48.05\%$ answers two different questions.

* **Can the hand take the next matched turn?** The current red forecast must be at least $b$. Both observers can start because both priors exceed $b$.
* **Can it complete every equal subdivision?** The [posterior test](../../lean/Equus/PosteriorFeasibility.lean#L307-L316) requires the exact posterior to satisfy $q=p/(4-3p)\ge b$. Equivalently, the prior must satisfy $p\ge 4b/(1+3b)\approx 78.72\%$. Only the 80% observer qualifies.

The last inequality in **The Four Equations** depends on feasibility. Even the first matched turn in each row requires $\sin(a-x)=-\ell_m/2$, so $|\ell_m|/2\le 1$. Summing over $T$ decisions gives [the bound used in the paper](../../lean/Equus/UniformBayesianCost.lean#L152-L161), $\sum_{m=0}^{T-1} (|\ell_m|/2)^4\le T$. Without feasibility, $\ell_0=c(B)-c(R)$ can be arbitrarily large.

### Page 2 · What does Norm decide?

**Reader feedback on “Norm and the price of a report”.** The identity for $V$ is clear, but the replay assumes the reader already knows the experiment. Give it the same self-contained introduction as Monty Hall. In the next revision, introduce the decision before the formula and explain “pair loss” where it first appears.

**Does seeing blue twice mean we should abandon even odds?** A learner has 12 turns to estimate a hidden probability of red. Each turn it sees a red or blue cue. Norm is its learned rule for deciding whether to change the estimate. The learner starts at 50% red, and even a fair source can give two blue cues in a row.

In the [replay](../../r-equus-agent/feedback-price.md#one-decision-we-can-change), the first cue is blue. Norm keeps the forecast at 50% red and receives a noisy assessment of that forecast, either a pass or a miss. A worse forecast makes a miss more likely. The report gives no direction for a correction. Then the second blue arrives.

**We intervene only at decision 2.** We make two copies of the learner. One keeps the forecast at 50% red (*hold*). The other takes one R-rule turn towards blue, giving 17.52% red (*reopen*). From decision 3 each copy follows the same trained rule from its own resulting state, receiving fresh feedback on its own forecasts.

We score each forecast $k$ by $D_{\rm KL}(\mathrm{Bern}(k)\Vert\mathrm{Bern}(q))$. The [hidden target](../../r-equus-agent/learn-norm-protocol.md#one-new-observation-after-acting) $q$ stays fixed at 0.01, 0.5 or 0.99 for all 12 decisions. For each possible first report, $H$ and $R$ are the expected costs of holding and reopening, including any later decisions we score. **The price $V$ of forgetting the report** is how much more the best single choice costs on average than choosing separately after a pass and a miss.

Scoring decision 2 alone favours reopening after either report, so erasure costs zero. Summing costs from decisions 2 through 12 favours holding after a pass and reopening after a miss. Without the report, holding is best.

Given two blues and an initial forecast of 50% red, the first report is a miss 16.152% of the time. On those histories, reopening saves 3.1717 nats on average. Weighting by the miss probability gives **0.5123 nats** for the optimal use of the report. The learned rules save **0.5031 nats**. We compare actions for each [training winner](../../r-equus-agent/feedback-price.csv) before averaging over all 64 seeds, retaining repeated winners.

**What is “pair loss”?** In [*When Must a Neuron Learn Opposites?*](../neuron-opposites/neuron-opposites.tex#L38-L54), two equally likely signals $x,y$ leave the same memory, so the learner must take the same action for both. Acting pays $2(s-t)$ for signal $s$ and threshold $t$. Waiting pays zero. Pair loss is the least average payoff sacrificed by having to choose one action for both signals. It is positive only when the signals lie strictly on opposite sides of the threshold. [Lean checks](CheckHostTurn.lean#L14-L28) that this is the special case of $V$ with $H-R=2(s-t)$. The pass and miss in the Norm replay have unequal probabilities.

### Page 2 · How much do the Monty Hall results vary?

With the informed host, the first mark identifies the initially chosen door after shuffling. Norm keeps the best comparison only if it reduces held-out squared error by more than the [preset margin of 0.02](../../r-equus-agent/monty-hall-protocol.md).

| Reading | Kept first mark | 95% Wilson interval for keeping it | Wins if always kept | Wins after selection |
|---|---:|---:|---:|---:|
| Win frequency | 64/64 | 94.3–100% | 66.57% ± 0.10 | 66.57% ± 0.10 |
| Raw R-rule | 27/64 | 30.9–54.4% | 66.57% ± 0.10 | 56.91% ± 1.04 |
| Rescaled R-rule | 63/64 | 91.7–99.7% | 66.57% ± 0.10 | 66.30% ± 0.28 |

Win rates show the mean ± one standard error in percentage points. Within each of the [64 independent seeds](../../r-equus-agent/monty-hall.csv), all three readings used the same 4,096 decision rounds. The standard error is the sample standard deviation across seeds divided by eight. For [paired comparisons](../../r-equus-agent/compare_monty.py), subtract the win rates within each seed first.

In 36 runs, rescaling kept the first mark while the raw reading used a single forecast. After selection, **rescaling gained 9.39 percentage points** over raw [7.29, 11.49] and win frequency gained **9.67 points** over raw [7.57, 11.76]. The observed gap between frequency and rescaling was **0.27 points** [−0.27, 0.82]. The brackets give the paired mean ± two standard errors. Only one run separated frequency from rescaling, too little evidence to prefer either on wins.

## Earlier drafts

**31 December 2026 · Unpublished one-page draft**

This draft presents the posterior feasibility test and the quadratic cost bound. The [published paper](https://aixiv.online/abs/2701.00067) clarifies what it means to match the Bayesian update at each turn and adds the Norm and Monty Hall results.

[One-page PDF](drafts/one-page/r-rule-bayes.pdf) · [LaTeX](drafts/one-page/r-rule-bayes.tex) · [Source archive with Lean proofs](drafts/one-page/r-rule-bayes-source.zip) · [Research summary](drafts/one-page/research-summary.md)

## Literature assessment for the third aiXiv paper

31 December 2026 · [Equus revision reviewed](https://github.com/andrekramer/equus-pattern/tree/be314ff5cab744ad1c444366286e166889d99ea2)

> Two people with an equal endowment of memory do not remember the same things.
>
> — Marcel Proust, *Time Regained* ([Proust Ink, vol. 6, p. 414](https://www.proust-ink.com/quotable-m))

Two observers have the same dial. One gives red an 80% chance, the other 60%. Both see a flash four times as likely under blue. Bayes takes them to $1/2$ and $3/11$ respectively. Both can make one R-rule turn. **Ask them to take two smaller turns and only the first observer can finish.** The second runs out of room on the dial. Proust suggests the question. The mathematics concerns the effect of a retained prior, without making a claim about human memory capacity.

I would write a short paper around **which observations a bounded turn can assimilate**. The strongest result is a [test at the posterior](posterior-test.md) that decides whether every equal subdivision is possible. The cost of following Bayes then has an explicit bound for an entire controlled path. Lean 4 now verifies the posterior test, the uniform quadratic cost bound and the two observers’ different responses to the same flash. The [proof guide](posterior-test.md#lean-verification) links the arguments to the theorems.

## Where the earlier work leaves the question

The closest precedent is Andre Kramer's own [*The Big Mill on the Hill*](https://andrekramermsc.substack.com/p/the-big-mill-on-the-hill). Equation A14 gives the angular Euler step, A15 budgets one observation over time, and the discussion following A16 asks what the original rotor must supply. The essay already identifies the uncertainty factor. The [original R-rule](../../The-Cost-of-a-Difference.md#the-r-rule) adds a restriction that matters here. It must obtain the direction and strength of the turn from another hand on the same dial.

Write $p=\cos^2\theta$ with $0<\theta<\pi/2$, $g(p)=\sqrt{p(1-p)}$ and $\ell=\log(L_R/L_B)$ for positive likelihoods. Compare the unsoftened rule with a fraction $h$ of one observation,

$$
R(h)=\cos^2\!\big(\theta+h\,g(p)\sin(a-\theta)\big),
\qquad
B(h)=\frac{p e^{h\ell}}{1-p+p e^{h\ell}}.
$$

Hold the target $a$ fixed during this comparison. At zero the slopes are $-2p(1-p)\sin(a-\theta)$ and $p(1-p)\ell$. Matching them forces $\sin(a-\theta)=-\ell/2$. As $a$ runs from $0$ to $\pi/2$ the sine increases strictly from $-\sqrt{1-p}$ to $\sqrt p$. Thus there is exactly one admissible target when the signal fits.

| Question | Necessary and sufficient condition | Status |
|---|---|---|
| Can the hand start? | $-2\sqrt p\le\ell\le2\sqrt{1-p}$ | [Lean, `feasible_iff` and `target_iff`](../../lean/Equus/BayesianEvidence.lean) |
| Can it finish for every positive turn count, or even for arbitrarily large counts? | $-2\sqrt q\le\ell\le2\sqrt{1-q}$, where $q=B(1)$ | [Lean, `all_targetsFit_iff` and `unbounded_targetsFit_iff`](../../lean/Equus/PosteriorFeasibility.lean) |

In $n$ turns take $h=1/n$ and reset $a_k=\theta_k+\arcsin(-\ell/2)$ before each turn. The signal still contains the full $\ell$. The factor $1/n$ already apportions the observation. For the two observers $\ell=-\log 4$, so the hand needs a red probability of at least $(\log 2)^2\approx0.48045$ before each turn. Both start above it. The 80% observer's posterior stays above it, certifying every subdivision. The 60% observer reaches about 43.11% after the first of two turns. The next target would lie beyond the blue end of the dial.

The [proof](posterior-test.md#one-estimate-proves-both-statements) tracks the error in half log odds up to the last point where a target is needed.

This also explains why an observation cannot in general be stored as one absolute target angle for every observer. Even neutral evidence must point to the current hand. In the [earlier test](../../four-equations/feasibility-review.md#does-the-rotor-approximate-bayes), aiming at normalised equal likelihoods moved an 80% forecast to 69%. Matching leaves it at 80%.

## What the literature already supplies

| Question | Closest result found | Implication for this paper |
|---|---|---|
| Why use an angle? | [Miyamoto, Meneghetti, Pinele & Costa, §3.5](https://arxiv.org/pdf/2304.14885#page=13) give the spherical square-root representation of categorical Fisher geometry. [Wright & Jordanov, p. 3](https://researchportal.port.ac.uk/files/7898001/ICAE_QIEA_post_print.pdf#page=3) describe bounded rotations of binary probability angles in evolutionary search. | The representation and the idea of rotating a probability have precedents. Our [geometry proof](../../lean/Equus/RRuleGeometry.lean) identifies the gain and the scaled Hellinger descent step for a fixed target. A likelihood requires a separate encoding. |
| Is Bayes a flow? | [Pathiraja & Wacker, Eq. 2.3](https://arxiv.org/pdf/2411.16366#page=7) obtain replicator dynamics with log likelihood as fitness. [Maurais & Marzouk, ICML 2024](https://proceedings.mlr.press/v235/maurais24a.html) use the geometric mixture path as a Fisher–Rao flow. [Chopin, Crucinio & Korba, ICML 2024](https://proceedings.mlr.press/v235/chopin24a.html) connect tempering with entropic mirror descent. | The binary path obeys $\dot p=p(1-p)\ell$. Writing it in our angle gives $\dot\theta=-(\ell/4)\sin(2\theta)$. These results explain the desired velocity. The restriction on the target is extra. |
| Why first order? | [Savarino et al., §§1 and 5](https://ipa.math.uni-heidelberg.de/ipa-bib-generate/Papers/Savarino2017.pdf) integrate Fisher–Rao replicator systems numerically. [Driscoll & Braun, Theorem 6.2.1](https://fncbook.com/euler/) give the standard convergence argument for one-step methods. | Once the signal fits, the matched turn is explicit Euler in the angle. A first-order global error is expected. The explicit coefficient and the condition that makes each Euler step available are useful here. |
| Why does the cost fall quadratically? | [Nishiyama & Sason, Eq. 16](https://arxiv.org/pdf/2004.11197#page=4) give the KL upper bound by chi-squared divergence. [Nielsen, §1.3](https://arxiv.org/pdf/2202.10726#page=2) reviews the exponential-family identity for KL in natural parameters. | Both probability error and log-odds error admit quadratic KL estimates. The contribution lies in bounding those errors for this rule. |
| Does a path cost equal an inference error? | [Todorov, Eqs. 4 and 13](https://proceedings.neurips.cc/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf) gives KL control and the optimal transition. [Kappen, Gómez & Opper, §2](https://arxiv.org/pdf/0901.0633#page=4) give the trajectory objective, exponential tilt and optimal cost. | Substitution gives the excess as path KL. The [Four Equations](../../four-equations/finite-horizon.md#where-an-approximation-pays) let us charge the R-rule for the rows actually visited. |
| Is quadratic policy loss itself unusual? | [Hao, Jiang & Qiu, preprint, pp. 9–10](https://arxiv.org/pdf/2610.18839#page=9) control suboptimality by squared action-value estimation error in offline KL-regularised learning. | Their resource is data. Here $n$ counts internal turns with the exact evidence supplied. The two rates answer different questions. |
| Which parts have formal precedents? | [Mathlib](https://leanprover-community.github.io/mathlib4_docs/Mathlib/InformationTheory/KullbackLeibler/ChainRule.html) documents the KL chain rule. [CSLib Frontier](https://www.cslib.io/cslib-frontier/CslibFrontier/Probability/DonskerVaradhan.html) documents the Gibbs excess identity and minimiser. | Credit the existing formal results. The Equus development checks the particular chain from the target constraint to an explicit control guarantee. |

## What the quadratic bound buys

The [Lean convergence proof](../../lean/Equus/BayesianConvergence.lean) bounds the forecast error by $A(\ell)/n$ whenever the targets fit, with $A(\ell)=|\ell|(e^{|\ell|/2}-1)/16$. Writing $r_n$ for the probability issued after the last turn, the [Lean cost proof](../../lean/Equus/BayesianCost.lean) gives the following bound in nats.

$$
D_{\rm KL}(\operatorname{Bern}(r_n)\Vert\operatorname{Bern}(q))
\le \frac{A(\ell)^2}{n^2 q(1-q)}.
$$

[Proposition 2](../../lean/Equus/UniformBayesianCost.lean) bounds the same KL by $(|\ell|/2)^4/[2(2n-1)^2]$. It stays finite near certainty. The first bound is slightly tighter for the 80/20 urn at nine turns. Use the smaller whenever both apply.

Take a strictly positive two-state transition matrix $P$, a fixed horizon $T$ and real terminal costs $c$. With $m$ decisions after the current one, use the [exact backward weights](../../r-equus-agent/extended-geometry.md#the-four-equations-supply-a-boost) $Z_m=P^m e^{-c}$, evidence $\ell_m=\log(Z_m(0)/Z_m(1))$ and optimal red probability $q_{m,i}=P(i,0)Z_m(0)/Z_{m+1}(i)$. Start each decision at the passive row $P(i,\cdot)$. Issue one row after $n$ turns. The control cost $J$ adds expected terminal cost to the expected KL paid for changing the passive rows.

The [excess identity](../../lean/Equus/FourEquations.lean) averages row KL under the candidate's own path law $Q_n$. Bounding each average by the larger row bound gives the committed theorem, subject to feasibility,

$$
0\le J(K_n)-F(s)=D_{\rm KL}(Q_n\Vert Q^\star)
\le \frac{1}{n^2}\sum_{m=0}^{T-1}\max_{i\in\{0,1\}}
\frac{A(\ell_m)^2}{q_{m,i}(1-q_{m,i})}.
$$

For the [replacement urn](../../lean/CheckBayesianCost.lean), only the last transition changes. Lean proves feasibility for every positive $n$ and excess below 0.0004 nats for $n\ge9$, however many earlier draws there are. At nine turns the [numerical cost](../../four-equations/bayesian-cost.md#the-flash-on-the-final-draw) is about 0.000039 nats. A [four-decision example](posterior-test.md#numerical-checks) checks the identity when all four transitions contribute.

## What this contributes and where to stop

A defensible claim for the paper is that the original bounded sine rule admits a unique local encoding of Bayesian evidence, that a single test at the posterior characterises feasibility under arbitrarily fine equal subdivision, and that feasible turns have an explicit quadratic upper bound on excess control cost. The posterior criterion is the most distinctive part. The uniform estimate is a useful consequence of the same proof. The power of two by itself follows from familiar mathematics.

Three qualifications matter.

- **Fix the scale.** The step size equals the fraction of the observation applied. If the gain is multiplied by $b>0$, the required sine becomes $-\ell/(2b)$. Feeding an unrestricted signed signal directly also changes the problem. The impossibility claim concerns the specified hand.
- **Keep the benchmark visible.** Exact binary Bayes takes one addition in log odds. The agent here receives the likelihood ratio or exact backward weights. The calculation measures the price of using a given mechanism. It establishes neither a speed advantage nor the ability to learn those inputs.
- **State an upper bound.** No matching lower bound, exact quartering of observed loss, guarantee for clipped targets or general many-state angular rule follows from these results.

For a short paper I would lead with the two observers, prove the posterior criterion and the log-odds estimate together, then give the path result as a corollary. The [reproducible checks](check.py) suffice for illustration. The [two-observer check](../../lean/CheckPosteriorFeasibility.lean) proves the failure on the second turn analytically, so the argument does not depend on the rounded 43.11% forecast.

### Scope of the search

The review used the committed Equus sources, the author's earlier public account, web and arXiv searches, and Lean library documentation. Searches combined the project terminology with *square-root probabilities*, *angular Bayesian update*, *bounded rotation*, *replicator equation*, *likelihood tempering*, *Fisher–Rao Euler discretisation*, *Bernoulli log odds*, *KL control* and *quadratic policy suboptimality*. The closest sources above cover much of the apparatus. I found no statement of the same posterior criterion or prefix estimate for this constrained sine rule. This targeted review cannot establish priority. The epigraph uses the shorter wording indexed by Proust Ink. Check the translation against the edition cited if retaining it in the paper.
