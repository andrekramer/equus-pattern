# Three ways to update one hand · protocol

**Question.** Can a Bayesian boost and a common scale reproduce the whole Chevron route? How closely can matched R-rule turns approximate it when the gate retains the admitted total? Fix these checks before running the comparison.

## Inputs

* One hidden colour, with probability $4/5$ of red. A report names the correct colour with probability $11/20$, independently given the colour. Thus a red report supplies assents $(11/20,9/20)$ and a blue one reverses them. Use twelve reports. These weak signals allow a long run in either direction without immediately hitting the target limit. Check feasibility explicitly.
* Enumerate all 4,096 histories. At depth $t$ give each prefix with $r$ red reports its probability $[4\cdot11^r9^{t-r}+9^r11^{t-r}]/(5\cdot20^t)$. The scorer alone uses these weights. Share each prefix across its continuations. No sampling or fitting.
* Separately run the two [80/20 flash sensors](README.md#the-same-answer-twice) at their original prior, then give the first sensor a fair prior and reverse its assents at the original prior. These last two cases probe failure during or before the first turn. Keep them out of the twelve-report averages.

## Three calculations

For an incoming red probability $p$ and positive assents $a,b$, compare the red, blue and null weights, in that order. Use ordinary double precision.

1. **Chevron.** Multiply the incoming probabilities by their respective assents. Read the conditional red vote by dividing the red weight by their sum $Z$.
2. **Exact boost and scale.** Compute $\ell=\log(a/b)$, multiply the supports by $e^{\ell/2}$ and $e^{-\ell/2}$, then scale both by $\sqrt{ab}$. Derive the total and vote from those weights independently.
3. **Matched R-rule.** Retain $Z=pa+(1-p)b$ from this method's own input. From $\theta=\arccos\sqrt p$, recompute the [matched target](../lean/Equus/BayesianEvidence.lean#L128-L146) at every turn and apply the original gain with step size $1/n$. Use $n=1,2,4,8,16,32,64$. Issue one route $(Z\hat q,Z(1-\hat q),1-Z)$ after all turns. If the target would leave the quadrant, record the first failed turn (one-based). Never clip it or continue with another rule. Stop the main run on any failure there.

## Comparisons and checks

* **Common prior.** Replay each report from the Chevron prior. Compute the three-outcome KL in nats from the approximation to Chevron. Check the [one-report bound](../lean/Equus/AssentCost.lean#L240-L251) for every prefix and turn count. Also check that the KL equals $Z$ times the conditional vote KL. For the two original sensors the vote should be identical and the second route cost half the first.
* **Own prior.** Start all three methods at $4/5$ and then feed each its own last conditional vote. The history is identical, but the next $Z$ can now differ. Compare the R-rule route with Chevron and check the [slot/null decomposition](../lean/Equus/AssentCost.lean#L54-L77). Check the one-report bound separately against a fresh Chevron calculation at the R-rule's incoming prior. Do not apply it to a comparison across different priors.
* Require absolute disagreement below $10^{-12}$ between the two exact methods in every route component, total and vote. Use $10^{-14}$ absolute slack for KL identities and inequalities. Independently check the exact posterior from the two integer likelihoods. Report maxima over all prefixes as well as weighted means.
* Average route KL over prefixes using the probability above, then give the twelve depths equal weight. Report the change when the turn count doubles. The local bound decays quadratically. The behaviour when carrying errors forward is an empirical question. Report final absolute vote error and examine the 924 balanced histories (six reports of each colour), where exact odds must return to their start.

This is an arithmetic and sequential replay test of a specified two-slot gate. It does not train a gate, alter templates or score downstream decisions.
