# Can the hand undo a report?

**Yes, for opposite reports of equal strength with the same number of turns.** The [original matched R-rule](three-way.md#why-is-the-drift-in-the-same-direction) drifts above 80% red after six red and six blue reports from the 55% sensor. A small change to the turn restores 80% exactly in [every ordering](../lean/CheckReversibleRRule.lean#L14-L28), even with one turn per report.

**There is a limit.** Two reports of strength $+1/2$ followed by one of strength $-1$ can still leave a trace. [Lean proves why asking every cancelling triple to leave no trace leads back to exact Bayes](#how-much-cancellation-would-force-bayes).

## What changes in the turn?

Start with a red probability $0<p<1$. Supply the same signed log likelihood ratio $\ell$ as before. Choose a positive integer $n$ and put $u=\ell/(4n)$. Repeat this [arithmetic update](../lean/Equus/ReversibleRRule.lean#L20-L35) $n$ times for one observation.

$$
p'=\frac{p(1+u)^2}{p(1+u)^2+(1-p)(1-u)^2}.
$$

The two amplitude multipliers are $1+u$ and $1-u$. We require $|u|<1$ so both are positive. Negating the signal swaps them. Each amplitude then acquires the same factor $(1+u)(1-u)$ and normalising removes it. The intermediate probability can even [cross half](../lean/CheckReversibleRRule.lean#L30-L34). There is no need to save the old hand.

### Where is the R-rule?

Write $p=\cos^2\theta$, $p'=\cos^2\phi$ and $g(p)=\sqrt{p(1-p)}$. The original matched turn takes the gain at the starting angle. The new turn takes it halfway between the two angles and uses the sine of the displacement.

$$
\begin{aligned}
\text{Original}\qquad \phi-\theta
  &= -\frac{\ell}{2n}g(\cos^2\theta),\\
\text{Reversible}\qquad \sin(\phi-\theta)
  &= -\frac{\ell}{2n}g\!\left(\cos^2\frac{\theta+\phi}{2}\right)
   = -u\sin(\theta+\phi).
\end{aligned}
$$

Exchange $\theta$ and $\phi$ and negate $\ell$. The second equation still holds. Expanding the sines gives $\tan\phi=\tan\theta\,(1-u)/(1+u)$, which yields the arithmetic update. [Lean verifies the angle, gain and target identities](../lean/Equus/ReversibleRRule.lean#L67-L126) and [first-order agreement with Bayes](../lean/Equus/ReversibleRRule.lean#L44-L65). At zero evidence the probability response per unit of log evidence is still $p(1-p)$.

The arithmetic rule uses the signed signal directly. To realise that signal with a literal first-quadrant R-rule target, the [target test](../lean/Equus/BayesianEvidence.lean#L128-L146) must hold **at the midpoint**. The arithmetic condition $|\ell|<4n$ alone gives no such guarantee.

### What computation is saved?

Given $\ell$, the update needs multiplication, addition, subtraction and division. It needs no exponential, trigonometric function, iterative equation solver or model of other hands. The factors can be computed once per report. It still needs a source for the evidence. If the two likelihoods $a,b$ are already available, exact binary Bayes is itself a short calculation, $pa/(pa+(1-p)b)$. We have established no speed advantage in that setting. Inferring the likelihoods or a joint distribution over hidden states remains a separate problem.

## What cancels?

In red log odds the [actual increment](../lean/Equus/ReversibleRRule.lean#L128-L191) from one complete report is

$$
E_n(\ell)=2n\log\frac{1+\ell/(4n)}{1-\ell/(4n)}.
$$

Thus the reversible hand acts like Bayes with a slightly changed signal. In square-root odds, one turn replaces the exact multiplier $e^{2u}$ by $(1+u)/(1-u)$. Both start with $1+2u+2u^2$ in their expansion at zero. This is the degree $(1,1)$ Padé approximation to the exponential at $2u$.

The implementation never has to calculate $E_n$. Lean uses half this quantity in its half log odds coordinate. [The hand returns exactly when the effective increments sum to zero](../lean/Equus/ReversibleRRule.lean#L193-L225).

* **Pairs.** $E_n(-\ell)=-E_n(\ell)$. Any collection of reports paired with their negatives cancels in any order, even with different strengths among the pairs.
* **Unequal strengths.** $E_n$ is nonlinear. From half, one turn each for $+1/2,+1/2,-1$ ends at [exactly $59049/119074$](../lean/CheckReversibleRRule.lean#L36-L47), about 49.59% red. Bayes returns to half.
* **Unequal turn counts.** One turn for $+1$ and two for $-1$ [finish above half](../lean/CheckReversibleRRule.lean#L49-L53) from a fair start. A controller that changes the number of turns can lose the inverse.

The restored quantity is the conditional vote. A previous write to a template or a record of how much mass was admitted can still survive.

## How much cancellation would force Bayes?

Consider **any** rule $T(p,\ell)$ that carries only the current probability. Assume it accepts every real signal, keeps interior probabilities interior, leaves zero evidence alone and has derivative $p(1-p)$ in the signal at zero.

Suppose every pair $a,-a$ and every triple $a,b,-(a+b)$ restores every starting hand. Undo the last report of the triple using the pair property. This gives

$$
T(T(p,a),b)=T(p,a+b).
$$

Now the derivative at zero determines the derivative everywhere. If $q(x)=T(p,x)$, then $q'(x)=q(x)(1-q(x))$. Its log odds have derivative one. Hence [the only possible forecast is exact binary Bayes](../lean/Equus/ReversibleRRule.lean#L337-L375).

This result specifies the input-output law under the stated assumptions. It places no lower bound on computing time. It does not cover a rule with extra state or a restricted set of signals. The arithmetic rule above has a restricted range for fixed $n$, and the triple already fails inside that range.

## What does the approximation cost?

For $|\ell|\le 2n$, [Lean bounds the error in half log odds](../lean/Equus/ReversibleRRule.lean#L242-L296) by $|\ell|^3/(72n^2)$. The [price curvature inequality](../lean/Equus/UniformBayesianCost.lean#L19-L43) then gives a [one-report bound](../lean/Equus/ReversibleRRule.lean#L298-L335) in nats, uniform in the incoming probability.

$$
D_{\rm KL}\bigl({\rm Bern}(\hat p)\Vert{\rm Bern}(p_{\rm Bayes})\bigr)
\le \frac{\ell^6}{10368\,n^4}.
$$

Both forecasts start from the same hand. If Chevron retains the exact admitted total $Z$, the bound on the whole route including null is $Z$ times this amount. The [earlier matched-turn bound](../lean/Equus/AssentCost.lean#L240-L251) falls as $1/n^2$ when the targets fit. Neither local bound prices a sequence of decisions from different incoming forecasts.

## Replay of the 55% sensor

The [numerical check](check_reversible.py) reuses [all 4,096 histories](three-way-protocol.md). Each method carries its own forecast forward. The table shows mean absolute error in the final red forecast against exact Bayes, in **percentage points**, weighted by the model probability of each history.

| Turns per report | Original | Reversible |
|---:|---:|---:|
| 1 | 0.99905 | 0.006602 |
| 2 | 0.49935 | 0.001649 |
| 4 | 0.24959 | 0.000412 |
| 8 | 0.12477 | 0.000103 |

On the 924 balanced histories the largest reversible return error across the seven tested counts from 1 to 64 was below $5\times10^{-15}$ in probability on this run. The Lean identity concerns exact real arithmetic.

As a separate stress test, alternate red and blue with one turn per report. After 100 pairs the original hand gives **95.18% red**. The original target first fails to fit on the red report of pair 185. The reversible hand gives **80%** after each completed pair through 200, to rounding precision. This constructed sequence tests accumulation. It gives no estimate of how often such a sequence occurs.

## Reproduce

After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root. The numerical check uses Python 3.9 or later and the standard library.

~~~sh
cd lean
lake build Equus.ReversibleRRule
lake env lean CheckReversibleRRule.lean
cd ../r-connections
python3 check_reversible.py
~~~
