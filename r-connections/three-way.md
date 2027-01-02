# Do six red and six blue reports cancel?

Start at 80% red. A sensor names the correct colour 55% of the time. After six reports of each colour, the odds have been multiplied by $11/9$ six times and by $9/11$ six times. We should be back at 80%, whatever the order.

**Chevron assent and the exact Bayesian boost return to 80%. The matched R-rule finishes above 80% in all 924 orderings**, at every turn count tested. With one turn per report it finishes between 80.71% and 81.43%. With 64 turns the range narrows to 80.011%–80.023%.

![The R-rule's final red vote approaches 80% from above on balanced histories. Across all histories mean route KL falls about fourfold each time the turn count doubles.](three-way.svg)

## What the three methods see

We enumerated all 4,096 strings of twelve reports about **one fixed hidden colour**. Reports are conditionally independent given the colour. Every method receives the same reports in the same order. Each report is a fresh observation. Each internal turn works on that one observation. The [protocol](three-way-protocol.md) specifies the weighting, tolerances and separate tests with stronger signals.

A red report supplies assents $(a,b)=(0.55,0.45)$ and a blue one reverses them. From the current red forecast $p$, each method issues weights for red, blue and null. We record both the total admitted $Z$ and the conditional red vote $q$. When we carry a forecast forward, the next report starts from the vote.

| Method | Calculation for one report |
|---|---|
| Chevron assent | Multiply directly to get $x=pa$ and $y=(1-p)b$. Set $Z=x+y$ and $q=x/Z$. |
| Exact Bayesian boost and scale | Compute $\ell=\log(a/b)$ and $d=\sqrt{ab}$. Boost the two incoming weights by $e^{\ell/2}$ and $e^{-\ell/2}$, scale both by $d$, then read their total and split. |
| Matched R-rule | Retain $Z=pa+(1-p)b$. Run $n$ angular turns from $p$ and issue $(Z\hat q,Z(1-\hat q),1-Z)$. |

The boost changes the odds. The scale $d$ multiplies both boosted weights equally. Their sum after scaling is $Z$, which also depends on the prior.

The [two exact implementations](three_way.py#L45-L54) agree to within $8.9\times10^{-16}$ across every route weight, total and conditional vote at all 8,190 nonempty prefixes. The check includes independently propagated priors and a replay with shared priors. We also computed each reference posterior directly from integer likelihoods. This is a numerical check of the [Lean factorisation](../lean/Equus/ChevronAssent.lean#L48-L53).

## How much does the approximation cost?

We measured $D_{\rm KL}(\text{R-rule route}\Vert\text{Chevron route})$ on **all three weights**, including null. Each history has its model probability. Each of the twelve reporting times gets equal weight. The table gives mean costs in nats per report.

* **Shared prior.** Before each report, give all three methods the same exact prior. This isolates one update. The [Lean bound](../lean/Equus/AssentCost.lean#L240-L251) is $Z(\lvert\ell\rvert/2)^4/[2(2n-1)^2]$ when the targets fit.
* **Carried prior.** Each method keeps its own forecast. The R-rule still computes its total exactly for its incoming prior, but that prior may already differ from Chevron's. A previous error can affect both the next vote and the next admission total.

| Turns per report | Shared prior KL | Mean local bound | Carried prior KL | Mean absolute error in final red vote, percentage points |
|---:|---:|---:|---:|---:|
| 1 | 1.331e−6 | 2.543e−5 | 7.066e−5 | 0.9990 |
| 2 | 3.305e−7 | 2.826e−6 | 1.755e−5 | 0.4993 |
| 4 | 8.236e−8 | 5.191e−7 | 4.373e−6 | 0.2496 |
| 8 | 2.056e−8 | 1.130e−7 | 1.091e−6 | 0.1248 |
| 16 | 5.136e−9 | 2.647e−8 | 2.726e−7 | 0.0624 |
| 32 | 1.283e−9 | 6.408e−9 | 6.812e−8 | 0.0312 |
| 64 | 3.208e−10 | 1.577e−9 | 1.703e−8 | 0.0156 |

All targets fit in the twelve-report study. We checked the bound separately at the exact prior and at the R-rule's own prior, in each case recomputing the reference from that same prior. Across 114,660 local checks, the largest ratio of cost to bound was 26.22%.

**Carrying the forecast forward raised mean route KL by a factor of about 53** compared with starting each report from the exact prior, at every turn count. This comparison includes accumulated errors and falls outside the one-report guarantee. The [slot/null decomposition](README.md#what-would-it-cost-to-throw-the-total-away) attributes about 0.96% of the carried cost to the difference in admission totals. The rest comes from the conditional vote. Doubling the turn count roughly quartered both mean KLs and halved final mean absolute error. The ratios are observations for this sensor, prior and horizon.

## Why is the drift in the same direction?

With one turn per report the two extreme balanced histories were six blues followed by six reds (80.7109%) and six reds followed by six blues (81.4283%). An independent calculation using only the [reduced angular update](../lean/Equus/BayesianConvergence.lean#L114-L120) reproduced the range and mean at every turn count. Swapping the prior and the colour labels reversed the effect in a one-turn check.

**[Lean 4 proves the direction of the drift](../lean/Equus/ConfidenceDrift.lean#L304-L339).** Start with both colours possible. Use any fixed positive number of matched turns per report, with every target feasible. Suppose the log likelihood ratios sum to zero and at least one is nonzero. If the prior and all successive R-rule forecasts stay on the same side of half, the final forecast is strictly farther from half than the prior.

$$
\sum_i\ell_i=0
\quad\Longrightarrow\quad
p_{\rm Bayes}=p_0,\qquad
\left|\hat p_{\rm final}-\tfrac12\right|>\left|p_0-\tfrac12\right|.
$$

Touching half is allowed. It also suffices to check the side of the [exact Bayesian forecast](../lean/Equus/ConfidenceDrift.lean#L209-L224) at each report. For a history of [entirely neutral reports](../lean/Equus/ConfidenceDrift.lean#L341-L353), the hand stays still. A report against the favoured colour can still reduce its probability. The strict increase compares the two ends of the cancelling history.

Write $p=\cos^2\theta$ and let $L(\theta)=2\log\cot\theta$ be the red log odds. On the red side of half, $0<\theta<\pi/4$, this function is decreasing and strictly convex. A feasible matched turn takes

$$
\delta=-\frac{\ell}{4n}\sin(2\theta),\qquad
L'(\theta)\delta=\frac{\ell}{n}.
$$

The tangent line gives exactly the Bayesian increment in log odds. The curve lies strictly above the tangent for a nonzero step **in either direction** that stays on the red side. Evidence for red adds too much to the log odds. Evidence against red subtracts too little. When the Bayesian increments cancel, the errors add. [Lean uses the same argument](../lean/Equus/ConfidenceDrift.lean#L40-L94) in its existing coordinate $\log\tan\theta=-L(\theta)/2$, so its inequality points the other way. Reflecting the dial exchanges red and blue.

Why do these balanced histories stay on that side? Even six blue reports first leave exact odds $4(9/11)^6\approx1.20>1$. The same lower bound holds along the exact fractional steps. Starting from log odds at least as high as the exact ones, the tangent prediction for the next step is positive. At $\pi/4$ the descending tangent is already at or below zero, so the proposed angle must still be on the red side. Strict convexity puts its log odds above the tangent prediction. This repeats through the history. If the hand crosses half, the curvature changes sign and this argument no longer gives a direction.

**[All 924 balanced orders](../lean/CheckConfidenceDrift.lean#L143-L165) finish strictly above 80% for every positive integer turn count.** The proof also [checks feasibility](../lean/CheckConfidenceDrift.lean#L53-L106) for all twelve-report histories. It uses the [one-report error bound](../lean/Equus/UniformBayesianCost.lean#L65-L75) to keep track of how far the hand could move, including errors inherited from earlier reports. For each incoming hand, the exact posterior odds for the next report stay between $1/64$ and $64$. The [posterior test](../lean/Equus/PosteriorFeasibility.lean#L224-L232) then guarantees room for every turn. The numerical ranges in the figure come from the experiment.

**[Can we remove this drift?](reversible.md)** A reversible change to the turn restores the prior in every balanced ordering here. The follow-up keeps the original rule as a control and tests what happens when the evidence comes in unequal amounts.

## What happens with stronger evidence?

The [original flash sensors](README.md#the-same-answer-twice) give the same $\ell=-\log 4$ from the 80/20 prior. Both exact methods give a 50/50 vote. One matched turn gives 54.4433% red with either sensor.

| Flash | Retained $Z$ | Route KL, one turn | Route KL, 64 turns |
|---|---:|---:|---:|
| $(0.2,0.8)$ | 0.32 | 0.00126521 | 2.3553e−7 |
| $(0.1,0.4)$ | 0.16 | 0.00063261 | 1.1777e−7 |

Halving the assents halved the cost of the same vote error at every tested turn count. This is the [proved $Z$ weighting](../lean/CheckAssentCost.lean#L34-L45).

The [target range](../lean/Equus/BayesianEvidence.lean#L128-L146) matters. At each turn the current forecast $p$ must satisfy $-2\sqrt{p}\le\ell\le2\sqrt{1-p}$. With a fair prior and the first flash, one turn fits but all tested subdivisions from two turns upwards fail partway through. With the 80/20 prior and the first sensor's assents reversed, even the first target fails. We record the first infeasible turn and leave the R-rule result blank. The two exact methods remain defined.

## Reproduce

The [Lean checks](README.md#what-lean-4-verifies) include the general theorem and the sensor example. To reproduce the numerical experiment with Python 3.9 or later and the standard library, run from the repository root

~~~sh
cd r-connections
python3 three_way.py
python3 plot_three_way.py
python3 -m unittest -v test_three_way
~~~

* [Summary](three-way.csv) includes the largest local ratio across both sets of priors, the final error and the range over balanced histories.
* [Traces](three-way-traces.csv) follow four balanced orders at 1, 8 and 64 turns. Each row records one report. The columns starting with `own_` use the carried prior.
* [Flash probes](three-way-flashes.csv) include the controls outside the feasible range. [Tests](test_three_way.py) independently check the integer odds, angular updates, average cost by full history, colour symmetry and saved results.

The experiment supplies the likelihoods. Learning them, changing the templates and pricing subsequent actions remain open in the [proposed template replay](README.md#proposed-template-replay).
