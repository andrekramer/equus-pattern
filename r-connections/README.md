# What does attention lose when it normalises?

**It can forget how much weight the gate admitted.** Two memories may share the vote equally whether the gate admitted almost everything or almost nothing. Would we want to write back to them just as strongly in both cases?

[Chevron Attention][soft] already keeps the missing quantity. Which operations [need the total](#does-one-extra-number-suffice)? What does it mean for [the integrity of a memory](#three-questions-about-memory-integrity)? Does it help an agent [decide when to write less](#proposed-template-replay)?

**[Do six red and six blue reports cancel?](three-way.md)** Across all 4,096 twelve-report histories, Chevron assent and the exact Bayesian boost with scale agreed to within $8.9\times10^{-16}$. In all 924 balanced histories they returned to the 80% prior. The matched R-rule retained the admitted total at each step, yet finished at 80.71%–81.43% with one turn per report. With 64 turns the range narrowed to 80.011%–80.023%. [Lean proves the drift](three-way.md#why-is-the-drift-in-the-same-direction) for every positive number of turns per report.

**[Can the hand undo a report?](reversible.md)** Evaluating the gain at the midpoint and taking the sine of the turn gives an arithmetic update. Opposite reports with matching turn counts cancel exactly, even in a different order. All 924 balanced histories return to **80%**. [Three reports of mixed strength](reversible.md#what-cancels) show where reversibility falls short of Bayes.

**Could the three tribes of AI meet in a single Chevron gate?** A connectionist asks how the network learns to recognise a match. A Bayesian asks how much that match should change the odds. A logician asks which possibilities are inconsistent with the rules of the task. The R-rule gives us a way to approximate the Bayesian update when the evidence fits the dial. Could an agent also learn to distinguish a poor match from a contradiction?

## The same answer twice

Take the [80/20 urn and the flash](../four-equations/gibbs.md#the-flash-as-a-control-problem). A sensor flashes four times as often on blue as on red. Replace it with one that flashes half as often on **both** colours. We see a flash. Which colour was drawn?

| Sensor | Prior | Flash given red, blue | Admitted weights | Chance of a flash | Posterior given a flash |
|---|---|---|---|---:|---|
| First | 80%, 20% | 20%, 80% | 16%, 16% | 32% | 50%, 50% |
| Second | 80%, 20% | 10%, 40% | 8%, 8% | 16% | 50%, 50% |

Both observers should give the same odds. In the [Lean checks](#what-lean-4-verifies) the two colours stand for two memory slots. The first case gives each slot **twice the write weight** of the second. No rule given just the final 50/50 split can reproduce both writes. What if we [look at the same flash several times](#can-an-ai-think-twice-without-counting-the-evidence-twice)?

### Where Chevron keeps the difference

[Phase 7][soft] uses softmax to retrieve a distribution $\alpha$ over slots. A separate gate compares the current input with each stored template and gives it an assent $r_i\in[0,1]$. The weights sent to the answer are

$$
w_i=\alpha_i r_i,\qquad Z=\sum_i w_i,\qquad w_\bot=1-Z.
$$

The null channel $\bot$ receives whatever was refused. **The normalisation in question is a second one**, dividing the admitted weights by $Z$ and keeping only $q_i=w_i/Z$. For $Z>0$, keeping $(Z,q)$ recovers the entire route, including null. At $Z=0$ everything goes to null and there is no conditional vote.

If we draw slot $I$ with law $\alpha$ and admit it with probability $r_I$, then $Z$ is the probability of admission and $q$ is the posterior over slots given admission. This gives the gate an exact Bayesian interpretation under that sampling model. Whether its learned sigmoid predicts a real-world event accurately is a separate empirical question.

For a [direct template write][write] towards input $v$ at rate $\rho$,

$$
\Delta N_i=\rho\,Zq_i(v-N_i).
$$

Holding the old template and the input fixed makes the difference in the table visible. A refused write leaves the template alone. Erasing a template would be a different operation.

### Does one extra number suffice?

For the weighted read and the direct write, yes. To decide whether to start a new memory, [Phase 8][novelty] asks how well the best of the likely candidates matches. Let $T$ contain the top $k$ active slots by retrieval weight. The weight eligible for provisional memory is

$$
(1-Z)\left(1-\max_{i\in T} r_i\right).
$$

Take both slots as candidates. The first row above gives $0.68(1-0.80)=0.136$. Retrieving them equally and giving each assent $0.32$ produces **the very same weights** $(0.16,0.16)$, yet gives $0.68(1-0.32)=0.4624$. We cannot recover the separate contributions of retrieval and assent from $(Z,q)$ alone.

This matters for [what deserves a hand](../markov-matrices-mc/what-deserves-a-hand.md). The agent can have enough information to use its present memories and still lack what it needs to decide whether to make another one.

## What would it cost to throw the total away?

For positive assents put $c_i=-\log r_i$. The [Gibbs identity](../lean/Equus/Gibbs.lean#L144-L181) gives, for any candidate distribution $\pi$ supported on the retrieved slots,

$$
\mathbb E_\pi c+D_{\rm KL}(\pi\Vert\alpha)
=-\log Z+D_{\rm KL}(\pi\Vert q).
$$

Halving all the assents leaves the optimum $q$ alone and raises the minimum cost by $\log 2$ nats. A hard zero needs an explicit exclusion from the allowed support. A finite real cost cannot forbid an outcome of positive prior weight.

Now compare **whole routes**, writing $\Pi(Z,q)=(Zq_1,\ldots,Zq_k,1-Z)$. The last entry is the probability of using no memory. Let $(\hat Z,\hat q)$ be the proposed total and vote. For any finite set of slots, [Lean proves the KL chain rule](../lean/Equus/AssentCost.lean#L54-L77) whenever the proposal uses only outcomes allowed by the reference.

$$
D_{\rm KL}\bigl(\Pi(\hat Z,\hat q)\Vert\Pi(Z,q)\bigr)
=D_{\rm KL}\bigl({\rm Bern}(\hat Z)\Vert{\rm Bern}(Z)\bigr)
+\hat Z D_{\rm KL}(\hat q\Vert q).
$$

**How often do we use a memory?** The first term is the price of getting that frequency wrong. [No choice of vote can reduce it](../lean/Equus/AssentCost.lean#L79-L93). **Which memory do we use?** The second term charges for the error in the vote, weighted by how often the *proposal* uses a memory. If $\hat Z>0$, only the exact vote attains the minimum at that total.

If $\hat Z=0$, [the vote drops out entirely](../lean/Equus/AssentCost.lean#L131-L138). The cost is $-\log(1-Z)$ for $Z<1$. Giving positive weight to any [forbidden outcome](../lean/CheckAssentCost.lean#L72-L91) costs infinity. This includes using a slot after a complete veto, refusing when $Z=1$, or using a masked slot.

### The two sensors again

Both sensors give a 50/50 colour vote after a flash. The first flashes twice as often as the second. Take the same proposed colour vote $\hat q$ for both and let $C=D_{\rm KL}(\hat q\Vert(1/2,1/2))$.

| Sensor | Admitted total $Z$ | Always use a slot with the exact vote | Keep $Z$ and use the proposed vote |
|---|---:|---:|---:|
| First | $8/25$ | $-\log(8/25)\approx 1.1394$ nats | $8C/25$ |
| Second | $4/25$ | $-\log(4/25)\approx 1.8326$ nats | $4C/25$ |

Halving the assents [adds $\log 2$ nats to the price of forcing admission](../lean/CheckAssentCost.lean#L21-L32) and [halves the cost of the same error in the vote](../lean/CheckAssentCost.lean#L34-L45) when each sensor retains its own total. The [forced admission price](../lean/Equus/AssentCost.lean#L108-L129) applies to replacing the whole route by $\Pi(1,q)$. Merely answering the conditional colour question incurs no such penalty.

### Can more R-rule turns repair a missing total?

For two positive retrieval weights and assents $a,b\in(0,1]$, write $\ell=\log(a/b)$. Suppose all targets for $n\ge1$ matched R-rule turns fit on the dial. Keeping the exact total, the [route bound](../lean/Equus/AssentCost.lean#L240-L251) follows from the [uniform cost bound](../lean/Equus/UniformBayesianCost.lean#L78-L92).

$$
D_{\rm KL}\bigl(\Pi(Z,\hat q)\Vert\Pi(Z,q)\bigr)
=Z D_{\rm KL}(\hat q\Vert q)
\le Z\,\frac{(\lvert\ell\rvert/2)^4}{2(2n-1)^2}.
$$

With a [different total](../lean/Equus/AssentCost.lean#L219-L238), the same estimate with $\hat Z$ in place of $Z$ bounds only the cost **above** the Bernoulli term. More turns can improve the vote. If we always force admission, even a perfect vote still costs $-\log Z$.

The [posterior test](../lean/Equus/PosteriorFeasibility.lean#L307-L316) says when every subdivision fits. [Both sensors satisfy the bound for every positive turn count](../lean/CheckAssentCost.lean#L47-L70). Their common signal is $\ell=-\log 4$ and the posterior $1/2$ exceeds [the threshold $(\log 2)^2$](../papers/r-rule-bayes/README.md#page-1--which-probability-must-reach-4805). This prices the routing probabilities. To price a mistake in **later decisions** we need the actions and consequences of those writes.

## Positive assent on two slots is a boost and a scale

Let $x,y\ge0$ be the two weights before assent. In the coordinates of [the extended hand](../r-equus-agent/extended-geometry.md),

$$
s=x+y,\qquad z=x-y,\qquad s\ge\lvert z\rvert,\qquad
p=\frac{s+z}{2s},\qquad \mu=\sqrt{s^2-z^2}=2s\sqrt{p(1-p)}.
$$

The probability formula needs $s>0$. An empty hand displays half by convention. For a retrieval over two slots we start with $s=1$ and finish with $s'=Z$.

Multiplying $(x,y)$ by $(a,b)$ component by component acts on the column $(s,z)$ by a single matrix. For $a,b>0$ it factors as

$$
W(a,b)=\frac12
\begin{pmatrix}a+b&a-b\\a-b&a+b\end{pmatrix}
=\sqrt{ab}\,
\underbrace{\begin{pmatrix}
\cosh\eta&\sinh\eta\\
\sinh\eta&\cosh\eta
\end{pmatrix}}_{B(\eta)},\qquad
\eta=\tfrac12\log(a/b).
$$

**Lean 4 verifies the factorisation on the whole record**, including an empty slot or an empty record. [`assent_factor`](../lean/Equus/ChevronAssent.lean#L48-L53) gives equality of both weights. [`assent_coordinates` and `assent_matrix_factor`](../lean/Equus/ChevronAssent.lean#L97-L116) give the same result in the total and balance coordinates above.

To see why the scale is fixed, write $d$ for the common multiplier. The two slots require $d e^\eta=a$ and $d e^{-\eta}=b$. Multiplying gives $d^2=ab$. Dividing gives $e^{2\eta}=a/b$. If **both slots start positive**, their weights before and after one application [determine both parameters uniquely](../lean/Equus/ChevronAssent.lean#L55-L63). With only one occupied slot we see just one of the two products.

This also tells us where a soft update ends. If both slots start positive, [a finite boost and a positive scale exist exactly when both assents are positive](../lean/Equus/ChevronAssent.lean#L64-L77). A gate that rules out one of those slots needs an explicit mask.

The [Clifford boost](../lean/Equus/CliffordBoost.lean#L83-L90) takes care of the odds and preserves $\mu$. The common factor multiplies $\mu$ by $\sqrt{ab}$. **That factor need not equal the admitted total** $ax+by$. In the first example it is $0.40$ while $Z=0.32$. The second sensor halves the factor and leaves the boost unchanged.

Lean's [`Support.boost`](../lean/Equus/ExtendedGeometry.lean#L243-L270) takes the full log ratio $\ell=2\eta$. Its [readout is Bayes](../lean/Equus/ExtendedGeometry.lean#L306-L320). When the two likelihoods are proportional to the two backward weights for the remaining steps in the [Four Equations](../four-equations/finite-horizon.md), [`policy_eq_doob`](../lean/Equus/BoostControl.lean#L33-L56) identifies that readout with the optimal transition. A learned gate would have to supply that ratio to make the same claim.

## Can an AI think twice without counting the evidence twice?

A looped transformer can run the same block of layers several times, passing the result of one pass into the next before producing a token. [Huginn](https://arxiv.org/abs/2502.05171), [Ouro](https://arxiv.org/abs/2510.25741) and [Nanbeige](https://huggingface.co/Nanbeige/Nanbeige4.3-3B) are examples. A second pass can uncover a consequence the first pass missed. Does that give the original observation a second vote?

We could test this in a two-channel Chevron. Run the same cell again, let attention retrieve the same memory and let Norm decide when to stop turning the hand. Whether to write back to the memory on each pass is a separate choice. A transformer can refine its working state without making a persistent memory write.

### One flash, several passes

Return to the [80/20 urn](#the-same-answer-twice). We see **one flash**. Red starts at odds of four to one. The flash multiplies those odds by $1/4$, so the answer is half. Give the learner $n$ passes over that observation.

| Passes | Count the same flash again | One flash, exact Bayes | One flash, matched R-rule |
|---:|---:|---:|---:|
| 1 | 50.00% | 50.00% | 54.44% |
| 2 | 20.00% | 50.00% | 52.13% |
| 4 | 1.54% | 50.00% | 51.02% |
| 8 | 0.0061% | 50.00% | 50.50% |

Each row starts again at 80% red and reports the final probability of red. In the first calculation the odds become $4(1/4)^n$. Those odds would be justified by $n$ separate flashes, conditionally independent given the colour. In the second, each pass multiplies the odds by $(1/4)^{1/n}$. Their product always gives the likelihood ratio of one flash.

For the last column start at $\theta_0=\arccos\sqrt{0.8}$ with $\ell=-\log 4$. The [matched R-rule](../lean/Equus/BayesianConvergence.lean#L74-L84) recomputes its target at every turn using the full signal $\ell$. The step size $1/n$ divides the work. When the targets fit, [each turn](../lean/Equus/BayesianConvergence.lean#L114-L120) gives

$$
\theta_{j+1}=\theta_j-\frac{\ell}{4n}\sin(2\theta_j),\qquad
\hat p_j=\cos^2\theta_j.
$$

The [posterior test](../papers/r-rule-bayes/README.md#page-1--which-probability-must-reach-4805) holds here. More turns let the hand approach the answer for one flash. These are calculations on the urn. Whether a trained transformer counts the same evidence twice is an open experimental question.

### When can the learner stop?

**Stop the R-rule after two turns.** If the learner planned four, it gives red 67.30%. If it planned two, it gives 52.13%. Halfway through four turns, the exact Bayesian comparison is $2/3$ red. The hand is close to the right answer for half the evidence, but still a long way from the answer for the whole flash.

Yi Wang and colleagues tested how safety varied with the number of passes in [*Safe at One Loop, Risky at Another*](https://arxiv.org/abs/2610.10625) (2026, preprint). In [their tests on Ouro-2.6B](https://arxiv.org/html/2610.10625v2) (§5.2, Figure 3), jailbreak success peaked at depth three and fell at depth four. Testing only the last exit would have missed that peak. The study gives us a reason to check intermediate exits. It does not establish that repeated counting caused the failures.

For Chevron we can ask how much evidence a hand has used **and** how much it has written back at each exit. A learner could divide the evidence correctly and still make a full write on every pass. The [Lean checks](#lean-checks-at-every-loop-exit) treat these two effects separately.

## Three questions about memory integrity

A small part of the AI safety question can be stated precisely for a single memory slot.

1. **Can we protect it?** Can a stream of inputs that the gate almost entirely rejects still overwrite a stored value?
2. **Can we erase it?** After a [reset](#what-counts-as-a-reset), could any allowed sequence of observations and readouts reveal which value was there before?
3. **Can we change it in isolation?** When we edit one slot, under what conditions do the other slots and their [retrieval weights](#further-proof-questions) stay unchanged?

### How many writes move the memory past half?

Start one slot at $N_0=0$ and keep presenting the value 1. On every presentation the gate rejects 98% of the weight. Two slots split the remaining 2% equally. Keep the learning rate at $\rho=0.1$ and the split fixed throughout.

If the slot receives write weight $w$ each time, the [direct write][write] gives $N_{t+1}=N_t+\rho w(1-N_t)$, so $N_T=1-(1-\rho w)^T$.

| Write rule | Weight per slot | First presentation with $N_T>1/2$ | Value just before | Value just after |
|---|---:|---:|---:|---:|
| Keep the admitted weight $Zq_i$ | 0.01 | **693** | 0.4996 | 0.5001 |
| Renormalise to $q_i$ | 0.50 | **14** | 0.4867 | 0.5123 |
| Veto every write | 0 | Never | — | — |

[Lean checks the first crossing](../lean/CheckCumulativeWriteBound.lean#L25-L57) for either slot. The retained fraction falls below half between powers 692 and 693 of $999/1000$, or between powers 13 and 14 of $19/20$. The displayed values are rounded.

**Keeping the total delays the change.** At any fixed positive rate and weight, enough repetitions of this input [eventually take the slot past half](../lean/Equus/CumulativeWriteBound.lean#L133-L146). A [veto on every write](../lean/Equus/CumulativeWriteBound.lean#L126-L131) preserves the original value indefinitely.

### A bound on cumulative admitted weight

For one slot in a real normed vector space, let $w_t$ be the weight actually used at step $t$. Allow the input $v_t$ and weight to depend on the history. Take $w_t,\rho\in[0,1]$ and $D\ge0$. Suppose every input lies within distance $D$ of the original value $N_0$. For the update $N_{t+1}=(1-\rho w_t)N_t+\rho w_t v_t$, [the Lean proof](../lean/Equus/CumulativeWriteBound.lean#L33-L95) gives

$$
\lVert N_T-N_0\rVert
\le D\left(1-\prod_{t<T}(1-\rho w_t)\right)
\le D\rho\sum_{t<T} w_t.
$$

Write $d_t=\lVert N_t-N_0\rVert$. The triangle inequality gives $d_{t+1}\le(1-\rho w_t)d_t+\rho w_tD$. Induction from $d_0=0$ gives the product bound. At step $t$ the factor in parentheses increases by $\rho w_t\prod_{j<t}(1-\rho w_j)\le\rho w_t$, giving the sum bound. The product bound is [sharp](../lean/Equus/CumulativeWriteBound.lean#L52-L75). Repeating any one input at distance $D$ attains it for every allowed sequence of weights.

In the example, [keeping the slot's total weight below five](../lean/CheckCumulativeWriteBound.lean#L59-L67) guarantees $N_k<1/2$ at every exit $k\le T$. This is a conservative limit. The product gives the exact crossing.

**Which weight should we count?** For direct writes, $w_t=p_{ti}r_{ti}\le Z_t$. The [total admitted across all slots](../lean/Equus/CumulativeWriteBound.lean#L109-L124) therefore bounds the movement of any one slot, even on histories that include a complete veto.

After 14 presentations the gate has admitted $14\times0.02=0.28$ in total. With direct writes each slot can have moved by at most $0.1\times0.28=0.028$. [Renormalising breaks that guarantee](../lean/CheckCumulativeWriteBound.lean#L69-L82). Each slot has received $14\times0.5=7$ and moved past half. The sum bound still holds with the weight actually used.

The proof covers direct writes to a fixed slot. Replacing the slot or changing how it is retrieved requires a separate check.

## What counts as a reset?

The [original Chevron experiment][regimes] asked a network for the sign of the evidence accumulated after the last veto in a sequence of 40 tokens. Free scored 77.8%, Complex 99.1% and Structured 100%. What can we say about the memories behind the answers?

The [Complex cell][cells] adds an input after rotating the state, $h'=R(u)h+b(u)$. Give two different states the same remaining inputs. The additions cancel in the difference, so its Euclidean length stays fixed. No common suffix can erase every trace of the earlier state **inside that cell**. Its output can still ignore the difference. The Structured cell gates one channel with a sigmoid. The scores alone establish neither exact erasure nor the cause of the errors.

For a binary hand we can specify the intervention directly.

| Operation | New $(s,z)$ | What remains |
|---|---|---|
| Discount by $0<d<1$ | $(ds,dz)$ | Same odds, less support for the next count |
| Soften by $0\le\lambda\le1$ | $(s,(1-\lambda)z)$ | Same total, weaker lean, $\mu$ cannot decrease |
| Reopen $P_{1/2}$ | $(s,0)$ | Half with all the old support |
| Force $P_1$ or $P_0$ | $(s,\pm s)$ | Certainty for a nonempty record, with all the old support |
| Mask the second slot | $(x,x)$ | Only the original first weight survives |
| Clear $D(0)$ | $(0,0)$ | Empty record |
| Reseed | $(s_0,0)$ for fixed $s_0>0$ | A fresh balanced record |

### What can two counts tell us?

Take two copies of the same binary hand with red and blue supports $(x,y)$ and total $s=x+y$. Count one red on the first copy and one blue on the second. Read the probability of red on each.

$$
p_+=\frac{x+1}{s+1},\qquad p_-=\frac{x}{s+1},\qquad
\Delta=p_+-p_-=\frac1{s+1}.
$$

[The two readings recover the whole hand](../lean/Equus/Reset.lean#L16-L45), including an empty one.

$$
s=\frac{1}{\Delta}-1,\qquad x=\frac{p_-}{\Delta},\qquad y=\frac{1-p_+}{\Delta}.
$$

[One trial can miss a difference](../lean/CheckReset.lean#L19-L25). The records $(0,1)$ and $(1,2)$ both give $1/2$ after red. After blue they give $0$ and $1/4$.

To test a proposed reset, apply it to different old hands and run both trials on each result. Each reading must be independent of the old hand. **Lean proves that this happens exactly when the intervention leaves every hand in the same state.**

[Clearing and reseeding](../lean/CheckReset.lean#L39-L47) both pass, even though they give different answers. After a red count, a cleared hand gives $1$ and a hand reseeded at $(1,1)$ gives $2/3$. Each answer is independent of the old record. If the intervention also preserves the empty record, [only clearing can pass](../lean/Equus/Reset.lean#L47-L70). This covers linear maps on the two supports.

### Why does zero extra KL today fail to certify a reset?

Reopen two hands at half. Reopening discards the lean but retains the total. Score each displayed distribution against a fair passive row with zero terminal cost. [Both issue the optimal row](../lean/CheckReset.lean#L27-L37).

| Before reopening | After reopening | Red probability now | Extra KL today | Red probability after one red count |
|---|---|---:|---:|---:|
| $(2,0)$ | $(1,1)$ | $1/2$ | 0 nats | $2/3$ |
| $(0,200)$ | $(100,100)$ | $1/2$ | 0 nats | $101/201$ |

The [Four Equations excess identity](../lean/Equus/FourEquations.lean#L99-L112) prices the rows the policy issues. For a finite horizon and strictly positive passive transitions, [zero expected extra KL at a given step](../lean/Equus/NoDriftIffZeroKL.lean#L30-L73) means the policy matches the optimal row at every state it visits with positive probability at that step. Where the optimal and passive rows coincide, this means leaving the passive row unchanged. An [unvisited row](../lean/CheckReset.lean#L61-L79) contributes nothing.

Repeating the same test leaves the old total hidden. With no updates from the scoring draws, [the excess over $n$ decisions](../lean/Equus/NoDriftIffZeroKL.lean#L102-L134) is $nD_{\rm KL}({\rm Bern}(p)\Vert{\rm Bern}(1/2))$. It stays zero for every reopened hand. Any common finite sequence of [Bayesian boosts and positive discounts](../lean/Equus/Reset.lean#L116-L133) also leaves the two nonempty hands in agreement, though their shared forecast can change. [One red count distinguishes any two different totals after reopening](../lean/Equus/Reset.lean#L97-L114).

The two-count test assumes exact probabilities and access to both continuations. It certifies the hand alone. If the agent keeps a separate key, counter or [even one extra bit](../lean/CheckReset.lean#L49-L57), a later step may still reveal the old history.

## Which operations commute?

Start with one unit of support on each colour. Reopen at half, then multiply the red odds by four. Reverse the order on a second copy. [Both hands end with total support $5/2$](../lean/CheckChevronTaxonomy.lean#L15-L24), yet the first displays **80% red** and the second **50%**. [Reopening and a nonzero boost disagree on every nonempty hand](../lean/Equus/ChevronTaxonomy.lean#L159-L173).

We compare both stored weights $(x,y)$, holding the parameters fixed when we change the order. A gate with fixed nonnegative gains $a,b$ sends $(x,y)$ to $(ax,by)$. A mix moves a fraction $t$ of the way to a target red proportion $p$, keeping the total $s=x+y$.

$$
M_{t,p}(x,y)=(1-t)(x,y)+t\,s(p,1-p),\qquad 0\le t,p\le1.
$$

Softening aims at $p=1/2$. A complete move $P_p=M_{1,p}$ sets the split directly. Thus $P_{1/2}$ reopens the hand, $P_1$ forces red and $P_0$ forces blue.

| Pair of operations | When do both orders give the same record for every hand? |
|---|---|
| [Two multipliers](../lean/Equus/ChevronTaxonomy.lean#L18-L42), including boosts, discounts and masks | Always, even with a zero multiplier |
| [Two mixes](../lean/Equus/ChevronTaxonomy.lean#L113-L128) | They aim at the same split or at least one has $t=0$ |
| [A multiplier and a mix](../lean/Equus/ChevronTaxonomy.lean#L130-L157) | The two gains are equal or $t=0$ |
| [Two counts](../lean/Equus/ExtendedGeometry.lean#L158-L160) | Always |
| [A count and a multiplier](../lean/Equus/ChevronTaxonomy.lean#L175-L179) | The counted colour has multiplier one |
| [A count and a mix](../lean/Equus/ChevronTaxonomy.lean#L181-L192) | The mix aims entirely at the counted colour or $t=0$ |
| [A fixed reset and any operation](../lean/Equus/ChevronTaxonomy.lean#L194-L198) | The operation leaves the reset record unchanged |

[The last complete move wins](../lean/Equus/ChevronTaxonomy.lean#L60-L90). Applying the same $P_p$ twice has exactly the effect of applying it once. [Softening cannot decrease $\mu$](../lean/Equus/ChevronTaxonomy.lean#L92-L109). Reopening gives the maximum possible length at the old total, $\mu(P_{1/2}X)=s\ge\mu(X)$.

## Which operations keep both slots possible?

A hand is [in the interior](../lean/Equus/InteriorClosure.lean#L17-L31) when both weights are strictly positive. Equivalently, $\mu>0$, or $s>0$ and $0<p<1$. The empty hand displays half but has no support for either colour.

* [Boosts and positive scales](../lean/Equus/InteriorClosure.lean#L32-L49) preserve exactly which slots are occupied. A hard mask can remove a slot. [Multiplication alone cannot bring it back](../lean/CheckChevronTaxonomy.lean#L41-L52).
* [A count](../lean/Equus/InteriorClosure.lean#L51-L60) fills its own slot. [Any positive amount of softening](../lean/Equus/InteriorClosure.lean#L88-L100) fills both slots if there was any support to start with. [Forcing a colour](../lean/Equus/InteriorClosure.lean#L62-L86) puts all the support on that colour.
* [Forcing red and masking blue](../lean/CheckChevronTaxonomy.lean#L26-L33) both display certainty from $(1,1)$. Forcing leaves $(2,0)$ and masking leaves $(1,0)$. Count one blue and the red probabilities become **2/3 and 1/2**.

For any finite sequence of boosts with full log likelihood ratios $\ell_j$ and common scales $d_j>0$, [Lean reduces the sequence](../lean/Equus/InteriorClosure.lean#L103-L143) to one boost by $\sum_j\ell_j$ and one scale by $\prod_j d_j$. Any permutation gives the same record. [Opposite boosts cancel](../lean/CheckChevronTaxonomy.lean#L54-L66), but two half-discounts still leave a quarter of the original total. With known factors the [inverse](../lean/Equus/InteriorClosure.lean#L145-L155) negates the sum and takes the reciprocal of the product.

The converse holds inside the cone. From any positive pair $(x,y)$ we can [reach any other positive pair](../lean/Equus/InteriorClosure.lean#L159-L166) $(x',y')$ with one boost and one positive common scale. Factor the gains $x'/x$ and $y'/y$ using the [assent identity](#positive-assent-on-two-slots-is-a-boost-and-a-scale). This allows scales above one as well as discounts.

**How close can a boost take us to certainty?** From any interior hand, the probabilities [reachable by a finite boost](../lean/Equus/InteriorClosure.lean#L168-L195) are exactly $(0,1)$. There is no uniform margin from either endpoint. These proofs use exact real arithmetic and give no protection against numerical underflow.

## What Lean 4 verifies

[`ChevronAssent.lean`](../lean/Equus/ChevronAssent.lean) proves the [two-slot factorisation](#positive-assent-on-two-slots-is-a-boost-and-a-scale), its [Bayesian readout, length and Clifford form](../lean/Equus/ChevronAssent.lean#L79-L94) and the connection to [finite routing](../lean/Equus/ChevronAssent.lean#L123-L201).

* For any finite retrieval distribution and assents in $[0,1]$, the slots together with null form a probability distribution. At $Z=0$ all slot weights vanish. At $Z>0$ the pair $(Z,q)$ recovers the entire route.
* For strictly positive assents, `conditional_optimal` applies the [Gibbs theorem](../lean/Equus/Gibbs.lean#L169-L183). The conditional vote uniquely minimises the one-step cost with $c_i=-\log r_i$.
* [`CheckChevronAssent.lean`](../lean/CheckChevronAssent.lean) checks both examples exactly. The same vote can admit $8/25$ or $4/25$ in total. Even the same complete route can give different weights for provisional memory, $17/125$ or $289/625$.

[`CumulativeWriteBound.lean`](../lean/Equus/CumulativeWriteBound.lean) proves the [product and sum bounds](#a-bound-on-cumulative-admitted-weight), equality for repeated inputs and the guarantee at every exit. [`CheckCumulativeWriteBound.lean`](../lean/CheckCumulativeWriteBound.lean) derives both slot weights from the same gate, verifies [693 versus 14](#how-many-writes-move-the-memory-past-half) with exact rational powers and checks the failure of the admitted-mass bound under renormalisation.

[`AssentCost.lean`](../lean/Equus/AssentCost.lean) proves the [slot/null KL decomposition](#what-would-it-cost-to-throw-the-total-away) and the least cost for a given total. [`klSum_vote` and `route_eq_bayes`](../lean/Equus/AssentCost.lean#L162-L207) connect the finite Gibbs sum and the actual two-slot gate to the binary R-rule bound. [`CheckAssentCost.lean`](../lean/CheckAssentCost.lean) checks the [two sensors](#the-two-sensors-again), complete refusal and forbidden outcomes.

[`Reset.lean`](../lean/Equus/Reset.lean) proves the [two-count test](#what-can-two-counts-tell-us) and characterises every reset of the binary hand. [`NoDriftIffZeroKL.lean`](../lean/Equus/NoDriftIffZeroKL.lean) characterises [zero excess over a whole horizon](../lean/Equus/NoDriftIffZeroKL.lean#L74-L86) and proves [why zero extra KL today cannot certify a reset](#why-does-zero-extra-kl-today-fail-to-certify-a-reset). [`CheckReset.lean`](../lean/CheckReset.lean) checks six examples, including two reopened hands and a retained bit.

[`ChevronTaxonomy.lean`](../lean/Equus/ChevronTaxonomy.lean) proves the [rules for changing the order of edits](#which-operations-commute). [`InteriorClosure.lean`](../lean/Equus/InteriorClosure.lean) proves [which slots stay positive](#which-operations-keep-both-slots-possible), the inverse for a finite sequence of boosts and positive scales, and the exact range of reachable probabilities. [`CheckChevronTaxonomy.lean`](../lean/CheckChevronTaxonomy.lean) checks six examples, including the empty hand.

[`ConfidenceDrift.lean`](../lean/Equus/ConfidenceDrift.lean#L287-L353) proves that cancelling evidence leaves the matched R-rule strictly farther from half if the forecast stays on one side, the targets fit and at least one report is informative. The result holds for either colour. [`CheckConfidenceDrift.lean`](../lean/CheckConfidenceDrift.lean#L143-L165) proves that every ordering of six reports of each colour from the 55% sensor leaves red above its 80% prior.

[`ReversibleRRule.lean`](../lean/Equus/ReversibleRRule.lean) proves the [midpoint identity and exact reversal](reversible.md#where-is-the-r-rule), a [one-report KL bound proportional to $1/n^4$](reversible.md#what-does-the-approximation-cost) and [when cancellation forces exact Bayes](reversible.md#how-much-cancellation-would-force-bayes). [`CheckReversibleRRule.lean`](../lean/CheckReversibleRRule.lean) checks the sensor, a crossing of half and two ways cancellation can fail.

After the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd lean
lake build Equus.CumulativeWriteBound Equus.AssentCost Equus.NoDriftIffZeroKL Equus.InteriorClosure Equus.ConfidenceDrift Equus.ReversibleRRule
lake env lean CheckChevronAssent.lean
lake env lean CheckCumulativeWriteBound.lean
lake env lean CheckAssentCost.lean
lake env lean CheckReset.lean
lake env lean CheckChevronTaxonomy.lean
lake env lean CheckConfidenceDrift.lean
lake env lean CheckReversibleRRule.lean
~~~

## Lean checks at every loop exit

**Count one observation once.** Give pass $j$ a nonnegative fraction $f_j$ of the same log likelihood ratio $\ell$. Use [`boost_add`](../lean/Equus/ExtendedGeometry.lean#L253-L255) and [`prob_tempered`](../lean/Equus/ExtendedGeometry.lean#L322-L325) to prove that after $k$ passes the odds have acquired the factor $\exp(\ell\sum_{j<k}f_j)$. For an interior prior and $\ell\ne0$, the exact posterior agrees with a single observation if and only if the fractions sum to one. A running total at most one rules out overcounting even if Norm stops early.

**Price an early exit.** For an interior prior, $n\ge1$ planned equal turns and $k\le n$ feasible turns taken, let $p^\star$ be the full posterior and $h=\lvert\ell\rvert/2$. In [half log odds](../lean/Equus/PosteriorFeasibility.lean#L34-L38) the unused fraction contributes $(1-k/n)h$. Add this to the existing [error after $k$ turns](../lean/Equus/PosteriorFeasibility.lean#L186-L192) and apply the [KL inequality](../lean/Equus/UniformBayesianCost.lean#L59-L63) to prove the following bound on the Bernoulli forecasts.

$$
D_{\rm KL}(\hat p_k\Vert p^\star)
\le \frac12\left[
\left(1-\frac{k}{n}\right)h
+\frac{k}{n}\frac{h^2}{2n-1}
\right]^2.
$$

For comparison with the exact update for just $k/n$ of the flash, drop the first term in brackets. At $k=n$ we recover the [proved quadratic cost bound](../lean/Equus/UniformBayesianCost.lean#L78-L96).

**Protect a slot at every exit (proved).** Under the [direct write assumptions](#a-bound-on-cumulative-admitted-weight), cap the sum of actual per-pass write weights at $B$. [`budget_at_exit`](../lean/Equus/CumulativeWriteBound.lean#L97-L107) gives $\lVert N_k-N_0\rVert\le D\rho B$ for every allowed exit, including one chosen from the intermediate states. A cap on the evidence fractions alone gives no such write guarantee.

**Check a reset through later passes (proved for the binary hand).** If the hand is the whole state, passing the two-count test leaves identical records. [`PassesCounts.same_future`](../lean/Equus/Reset.lean#L72-L78) gives identical readouts and stopping decisions after any common finite sequence of inputs under the same deterministic rules. In the [retained bit example](../lean/CheckReset.lean#L49-L57), both hands are cleared but the next step counts a colour from a separate bit. The readouts become 1 and 0.

## Proposed template replay

In the [Phase 8 confirmation][confirmation], waiting for repeated evidence before allocating a new slot raised accuracy on new categories similar to old ones from 63.3% to 96.7% across 20 paired seeds. Old-category accuracy went from 100% to 99.1%. The same procedure [fell short for the joint controller][joint]. The [assent comparison][ablation] replaced $w$ with $\alpha$ on retained writes. That can change both the split and the total. **What happens if we remove only the total?**

1. Replay the same stream with fixed retrieval keys and recorded assents. Start from identical templates. Disable [new allocations][allocation]. As a check, halve all the assents on a copy of the first observation. The split must stay fixed and the direct write must halve, as in the two sensors.
2. Compare direct writes with $Z_t q_t$, forced writes with $q_t$, and writes with $\bar Z q_t$ using the mean admitted mass of the replay. This offline control matches the total write budget while removing the timing. Start with positive assents. Test all-null events separately as skipped writes.
3. Freeze the templates and test old and new examples on the same held-out queries, allowing template matches to be recomputed. Record cross-category write mass and changes in accuracy. Then restore live gates and allocation for a second pass, counting false splits and missed new categories. Keep storage and opportunities to intervene equal, including the gate's own memory.
4. For the smallest finite case, enumerate short histories and price **write or hold** under the same continuation. The [nested records theorem](../lean/Equus/NestedRecords.lean#L140-L162) compares the best choice given $q$ with the best given $(Z,q)$. Keeping $Z$ saves something exactly when, at the same split, writing is strictly cheaper for one possible total and holding for another. Report paired differences and uncertainty on fresh seeds for longer streams.

**Stopping point.** If matching the average write budget removes the advantage, the replay gives us no evidence that knowing *when* to write less helps. If the advantage survives, repeat with the totals shuffled across time. Only the replay with live gates can then tell us whether the benefit survives when each write changes the next retrieval.

## Inertial variation, selection and retention (VSR)

[Norm](../r-equus-agent/assessment.md) decides when a probability hand should move. At a particular [second blue cue](../r-equus-agent/feedback-price.md), seeing the previous report was worth zero for the immediate decision and 0.5123 nats through tick 12. The learned rules saved 0.5031. That price depends on the available actions, the histories reaching them and the continuation. It cannot be assigned to every erased record.

The [four-way experiment](../r-equus-agent/four-way.md#all-histories-count) already tested momentum and resistance in a single hand. Adding a pass/miss balance to a run counter raised 60-tick preservation of a successful half from 15.21% to 39.65%. Mean recovery time after a change rose from 1.18 to 2.60 decisions. Momentum with balance gave 40.48% and 2.63 decisions. Replacing the balance with a clock gave the run counter 26.13% preservation.

For a follow-on with several hands, keep the current admission $Z_t$, stored support $s_t$ and a slow balance $m_t$ of success at the job separate. Give Action a fast signed response $v_{t+1}=\gamma v_t+u_t$ to surprise, with $0\le\gamma<1$. Let Norm learn a threshold $\tau(m_t)$.

* **Variation.** When $\lvert v_t\rvert>\tau(m_t)$, try a fresh low-support hand alongside the incumbent or reopen it. Record which intervention took place.
* **Selection.** Judge both by later performance on the same task. Compare the exact boost with feasible R-rule turns. Test [inheriting a search direction](../four-equations/inertial-vsr.md) separately from accumulating evidence.
* **Retention.** Protect an idle response and test its return after [blue, red and even odds](../four-equations/competition.md). Freeze or erase the stored response before blue returns to separate recall from relearning.

For **`MomentumBounds`**, prove decay $v_t=\gamma^t v_0$ without input. From $v_0=0$ and $\lvert u_t\rvert\le U$, the [discounted clock](../lean/Equus/ExtendedGeometry.lean#L215-L230) suggests the same geometric sum,

$$
\lvert v_t\rvert\le U\frac{1-\gamma^t}{1-\gamma}\le\frac{U}{1-\gamma}.
$$

A threshold always at least this high prevents a false trigger and also blocks any lasting change within the same bound. Compare delays and false alarms with raw age, the discounted clock and a cumulative sum change detector with a Beta–Bernoulli estimate. Discounting and rotation recall heat decay and harmonic motion. A leaky accumulator alone lacks the restoring feedback needed to speak of critical damping.

## Further proof questions

* **`RotationCannotVeto`.** Prove the common-input result for the affine Complex cell. Separately, for $\sin\theta\ne0$ exhibit a valid support vector whose ordinary rotation leaves the cone. The R-rule uses a different plane. It turns a hand in amplitude coordinates with a state-dependent gain.
* **`BayesToLogicLimit`.** From $s>\lvert z\rvert$ show $p(B(\eta)X)$ tends to 1 or 0 as $\eta$ tends to positive or negative infinity. For a finite stochastic walk with an allowed terminal set $A$, show $(P^m\mathbf 1_A)(x)>0$ exactly when a positive-probability path of length $m$ reaches $A$ from $x$. This is the sense in which a hard mask performs logical elimination. Conditioning requires positive surviving weight.
* **`TwoCellComposition`.** Prove that fixed edits on disjoint cells commute, and that KL adds for product laws. Two block-diagonal maps can still fail to commute if they act on the same block. Even with separate writes, changing the second retrieval score in a shared softmax can change the first slot's weight.
* **`schur_one_hidden_stochastic` and `row_kl_chain_rule`.** In the [one-hidden-state trace](../markov-matrices-mc/markov-sconstruction.md#two-ways-to-lose-sight-of-a-state), take two visible states with block $A$, entry column $b$, hidden self-loop $0\le c<1$ and exit row $d$ summing to $1-c$. Prove the return matrix $A+bd/(1-c)$ is stochastic. The mean number of hidden visits after entry is $1/(1-c)$. At $c=1$ there is no return. Extend the slot/null KL split to a binary tree, weighting each split by the candidate probability of reaching it.

An exact trace already gives the next visible visit a Markov law. Many hidden chains share it. To ask whether a learner can discover a useful distinction, [keep every tick and give two states the same colour](../markov-matrices-mc/markov-sconstruction.md#how-a-state-could-earn-a-hand). That gives an earlier observation a chance to change what we should do next.

[Chevron Nets in Three Regimes](https://andrekramermsc.substack.com/p/chevron-nets-in-three-regimes) · [Four Equations](../four-equations/README.md) · [R-Equus agent](../r-equus-agent/README.md) · [Markov experiments](../markov-matrices-mc/README.md)

[soft]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/chevron-attention/phase7_soft_chevron/experiment.py#L235-L255
[write]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/chevron-attention/phase7_soft_chevron/continual_memory.py#L107-L119
[novelty]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/chevron-attention/phase8_consolidation/provisional_memory.py#L104-L122
[regimes]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/regimes/README.md
[cells]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/regimes/regimes.py#L87-L138
[confirmation]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/chevron-attention/phase8_consolidation/confirmation-results.md#L14-L40
[joint]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/chevron-attention/phase8_consolidation/confirmation-results.md#L67-L80
[ablation]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/chevron-attention/phase8_consolidation/confirmation-results.md#L82-L96
[allocation]: https://github.com/andrekramer/chevron-networks/blob/4cb2ac503f0bcb1361cdc36ba0e02553cb441d24/chevron-attention/phase8_consolidation/experiment.py#L298-L337
