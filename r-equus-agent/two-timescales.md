# From Clifford algebra to adaptive gating

**Can a learner grow more confident that even odds is the right answer without moving its hand away from half?**

Imagine two hands at $p=1/2$. One opened a moment ago. The other has served us well all morning. Give them the same run of blue cues and the same last report. Should both hands take the same amount of persuading?

This is a question about what survives from one decision to the next in the [Equus loop](../enriched-four-strokes.md#one-possible-update). We can ask it with [one hand](one-hand.md), before moving on to [Monty Hall](../markov-matrices-mc/what-deserves-a-hand.md) or [building a space of states](../markov-matrices-mc/markov-sconstruction.md).

## What the present gate forgets

In the [Norm experiment](learn-norm.md), Action turned the hand and Norm decided when to let it turn. Every one of the 64 winning rules required fewer objections after a miss than after a pass. At half, the rules with feedback kept a correct answer throughout 12 decisions **70.32%** of the time. Rules using the colours alone managed **43.15%**. When blue was needed, feedback also cut the mean wait for sustained recovery from 4.52 decisions to 3.51.

The thresholds evolved across generations. Within a run they stayed fixed. Norm carried a signed count of recent objections and the last pass or miss. Once those agree, the two hands in our example have identical records. A hundred earlier successes can make no further difference.

What happens if we keep the job fair for longer? Start the same 64 winners at half with empty histories. Count a departure the first time the hand leaves half, even if it later returns.

| Decisions at even odds | Chance of staying at half throughout |
|---:|---:|
| 12 | 70.32% |
| 24 | 46.74% |
| 60 | 14.50% |
| 120 | 2.35% |

These are expectations under the [existing feedback model](learn-norm-protocol.md#one-new-observation-after-acting), averaged over the frozen winners. They measure survival to the first departure. They say little by themselves about the cost of a departure or how long it lasts. Even a small continuing risk accumulates. The question is whether a longer memory could reduce that risk **without making a real change too expensive to recognise**.

### What one report was worth

We [priced the last report](feedback-price.md) by giving the hand two blue cues. It started at half and held on the first blue. If we scored only the second decision, reopening was cheaper after either a pass or a miss. Forgetting the report cost **nothing**. When we followed the consequences through decision 12, it paid to hold after a pass and reopen after a miss. Forgetting cost **0.5123 nats** on average. The 64 learned rules saved **0.5031 nats** by using the report.

Now take two hands that have each held half ten times. Both just passed. One passed the previous nine times too. The other missed all nine. **Would remembering the earlier reports change which action is cheaper?**

## Three things to keep apart

| Quantity | Question | What could change it? |
|---|---|---|
| Hand position $p$ | What probability of red am I using? | A turn by Action |
| Fast, signed evidence $z$ | Which way are recent cues pushing? | Supporting or opposing cues and decay |
| Slow record $m$ | How well has this response served the goal? | Passes and misses while using it |

Call $z$ **momentum** and a resistance to reopening based on $m$ **mass**. These are proposed roles for memory. The resistance can change while the hand stays still. The [R-rule gain](../four-equations/bayesian-evidence.md#what-geometry-gives-us) $g(p)=\sqrt{p(1-p)}$ is already fixed once we know $p$.

A Beta prior with parameters $\alpha,\beta$ gives a simple example of [what an extra dimension can remember](#what-the-extra-dimension-remembers). Keep the total support $s=\alpha+\beta$ alongside the mean $p=\alpha/s$. Both $(1,1)$ and $(100,100)$ give half. Count one more red and the first moves to $2/3$, the second to $101/201$. The extra coordinate tells us how readily the mean will move.

For Norm the observations are noisy reports on its own decisions. Both hands in the example above have had ten chances to prove themselves. Counting the chances alone would leave them indistinguishable.

That leaves three possibilities to test at half.

* **Fresh.** Little evidence has accumulated in either direction. There is little experience of the consequences.
* **Successful.** The job calls for even odds and the reports have generally been good. A short run of blue can still occur by chance.
* **Stuck or changing.** The reports have deteriorated. Consistent blue cues may suggest a direction. Alternating red and blue can cancel in a signed sum even when the hand is failing repeatedly.

A quiet signed sum can therefore mean balance or cancellation. A miss tells us that the decision may be failing. It gives no direction of its own. If the full observable histories have the same distribution in two jobs, a longer record alone cannot distinguish them.

## A connection with Nassar and colleagues

Matthew R. Nassar, Robert C. Wilson, Benjamin Heasly and Joshua I. Gold studied how much weight to give a surprising observation in [*An Approximately Bayesian Delta-Rule Model Explains the Dynamics of Belief Updating in a Changing Environment*](https://pmc.ncbi.nlm.nih.gov/articles/PMC2945906/) (2010, [equations 5–7e](https://pmc.ncbi.nlm.nih.gov/articles/mid/NIHMS236537/)). Their subjects estimated a mean that could change abruptly amid noisy observations.

Write $\Omega_t$ for the estimated probability that the process has just changed and $\widehat r_t$ for the estimated length of the preceding stable run. Their reduced model gives the new prediction error weight

$$
\alpha_t=\Omega_t+\frac{1-\Omega_t}{1+\widehat r_t}.
$$

If a change looks unlikely, a long run can make one more observation count for very little. If a change looks almost certain, even a long run need offer little resistance.

That is a useful precedent for separating recent evidence of change from accumulated experience. There is a difference worth testing. Their run length estimates how long a source has been stable. Our proposed $m$ records how well a **response** has worked. A source could stay stable while our response fails it. Compare a gate that counts time at half with one that remembers the consequences of staying there. Give them the same storage allowance.

## The four-way experiment

*The [protocol](four-way-protocol.md) and [results](four-way.md) follow the proposal below. Earlier feedback protected a successful half for longer and slowed recovery when blue took over.*

Keep the [same hand and feedback](learn-norm-protocol.md). At each tick read one cue, decide whether to hold, release or take an ordinary turn, and issue the red probability $k$. Only then receive the noisy pass or miss. The goal $q$, the change time and the cost of unchosen actions stay hidden. When a protected hand is released, start at half and use the triggering cue once.

Vary two things independently. How does Action remember direction? How does Norm remember success?

| Gate | Fast evidence | Resistance to reopening |
|---|---|---|
| Existing learned Norm | Consecutive objections | Learned thresholds using the last report |
| Add damped momentum | Recent signed cues with decay | Same kind of thresholds |
| Add accumulated resistance | Consecutive objections | Thresholds also depend on the history of success |
| Use both | Recent signed cues with decay | Thresholds also depend on the history of success |

### A clock or a record of success?

Try two records of the [same geometric form](#what-the-extra-dimension-remembers). The fast record $X_A$ counts red and blue cues with decay. Its signed balance gives the momentum $z$. The slow record $X_N$ counts passes and misses earned while holding the same response. These records help Norm decide when to let Action take an R-rule turn.

Suppose we discount old support by $0<\lambda_N<1$ before counting each new report. Write $s_N$ for the sum of the two discounted counts and $m$ for passes minus misses. With $y=+1$ for a pass and $y=-1$ for a miss, the updates before rounding are

$$
s_N'=\lambda_N s_N+1,\qquad m'=\lambda_N m+y.
$$

Start both at zero. After $t$ holds, $s_N=1+\lambda_N+\cdots+\lambda_N^{t-1}$ for $t\geq1$, whatever the reports said. **The total alone is a clock.** The balance $m$ can distinguish two hands of the same age. Give the clock and the balance the same number of bits and let each influence the threshold. Count both against the budget if a gate keeps both.

### One small implementation to try

* **Momentum.** Give red and blue opposite signs $x_t=+1,-1$. Accumulate $z_t=\rho z_{t-1}+x_t$ while protected, rounding and bounding the stored value at a declared precision. Compare the strength in the current cue’s direction with the threshold. Require an objection to the protected colour, or either direction at half. Use enough resolution for a contrary reading to weaken a tendency without always erasing it in one tick. Clear it on release.
* **Resistance.** Use the balance $m$ above. When both records are present, choose $0<\rho<\lambda_N<1$ so that evidence of direction fades faster than the record of success. Round and bound the score, allowing repeated misses to take it below zero. Let selection vary how the score affects the threshold. Clear the old response’s credit on release.
* **Budget.** For example, give every gate one angle and at most eight bits of changing memory. Four can carry the signed run or momentum, one the last report and three the slow score. The original gate uses only five. Also let the simpler gates spend spare bits on a finer or longer record so we can tell what the extra memory bought. Count fixed settings, updates, holds, releases and resets separately. Keep the number of candidate trials and training histories equal.
* **Learning.** Use the same variation, selection and retention procedure for all four families. Retrain the baseline on the same practice runs and retain the old winners as a reference. Select on realised misses. Freeze the learned settings for fresh tests while the internal records continue to change. Fix the decay choices, rounding, score updates, prices and training mixture in a protocol before selection.

### One surprise after a long quiet spell

1. Start at half. Keep the job fair for 0, 12, 24, 60 or 120 decisions. Hide the duration. Include runs that stay fair throughout.
2. Copy each learner, including its last report, momentum and accumulated support. Give the copies the same first blue. In one the job stays fair. In the other blue now lasts. Score the next 12 decisions. On the first, both copies have only the previous job’s feedback, if any.
3. Score every history, including early departures. Separately examine the pairs that were still at half throughout the quiet spell. Report the fraction reaching that comparison for each gate. Otherwise a gate that lost most of its good hands could look excellent on the few it kept.
4. Replay matched histories ending with the same hand, cue streak and last report. Keep the cues fixed and vary earlier successes and failures. Include alternating cues with repeated misses. Compare with a fresh half and with the elapsed-time control. Check what changes when we clear just $m$ or just $z$ at the fork.

Repeat near certainty and at certainty. A later test can bring back a rare hazard after a long safe interval. Keeping a response in reserve would require accounting for the [extra storage](../four-equations/discovery.md). Start with the single hand.

### What would forgetting earlier reports cost?

The two copies inherit identical reports at the end of the quiet spell. Those reports cannot tell us which copy will face a change. To test what the earlier reports tell us about the **present job**, also use the [original mixture of jobs](learn-norm-protocol.md#one-new-observation-after-acting). The hand starts at half and the hidden job may already require fair odds, red or blue.

For each frozen rule, match histories that have held half throughout and now share the same age, cue sequence including the current cue, and last report. Within each group let $i$ index the possible values of the slow balance. Try holding and reopening at each value. Call their expected costs $H_i$ and $R_i$. Resume the same frozen rule from each resulting state, with future reports drawn for the decisions actually taken. Measure the immediate cost and the cumulative cost through decision 12 separately.

If we hide $i$ **for this choice alone**, the best the gate can do is take the cheaper common action for the group. Even randomising between the two cannot improve on that. The price of hiding the balance is

$$
V=\min(\mathbb E H,\mathbb E R)-\mathbb E\min(H,R).
$$

Weight each value by its conditional probability in the group. The [nested records proof](nested-records.md#nested-records) gives an exact test and shows how to combine the prices across groups. **Forgetting costs something precisely when holding is strictly cheaper for one possible balance and reopening is strictly cheaper for another.** Ties and unreachable balances cannot create a cost on their own. The [Four Equations connection](feedback-price.md#where-the-four-equations-enter) lets us price each continuation by summing its row KL charges.

Report $V$ alongside the learned gate’s saving over the best common action. That saving can be negative if the gate uses the record poorly. Calculate both within each group before averaging by how often it occurs. The quiet-spell test asks what happens when we clear the score at the fork and let it build up again.

### What would count as progress?

Measure false releases, time spent away from a correct half, sustained recovery and cumulative [excess cost](one-hand.md#what-counts-as-recovering) $D_{\rm KL}(k\Vert q)$, with the decision first. Report the quiet spell and the next 12 decisions separately. Show the earlier 0.01 nat charge per hold or release alongside the uncharged totals.

Compare recovery and switch cost at matched false-alarm risk, then at matched steady cost. The [first experiment](one-hand.md#what-if-steady-mistakes-are-expensive) showed why the rankings can differ. Keep the original and softened R-rules, slower fixed turns and a running average as references. A Bayesian comparison needs an explicit model for changes, cues and reports. Identify any information supplied only to that reference.

**The slow record earns its place if the gate can protect a good half for longer and still reopen it promptly when the job changes.** Compare each addition with and without the other. If one alone does as well as both, keep the simpler rule. If a clock does as well as a history of consequences, we have evidence for the value of age alone. Too little decay might keep a superseded direction alive. Too much might leave the gate chasing individual cues. Whether an intermediate setting minimises control cost is an experimental question.

## Where the geometry enters

### Agreement, turn and gain

For vectors $u,v$ the [Clifford product](../tools.txt) splits into a scalar and a bivector.

$$
uv=u\cdot v+u\wedge v,\qquad
u\cdot v=\tfrac12(uv+vu),\qquad
u\wedge v=\tfrac12(uv-vu).
$$

In Euclidean space $(uv)(vu)=|u|^2|v|^2=(u\cdot v)^2+|u\wedge v|^2$. Perpendicular vectors anticommute, so the cross terms vanish in $(u+v)^2$. Put a unit hand $u$ at angle $\theta$ from red and a unit target $v$ at angle $a$ in the plane $I=e_1e_2$. Then

$$
uv=\cos(a-\theta)+I\sin(a-\theta),\qquad
p=\cos^2\theta,\qquad
\delta=\eta\,g(p)\sin(a-\theta).
$$

The R-rule uses the signed coefficient of the wedge. The rotor applying that particular turn is $R=\exp(-I\delta/2)$, with $u'=Ru\widetilde R$. **If $a=\theta=\pi/4$, the wedge is zero while the gain is maximal.** Alignment with a target can occur at any position. At certainty, conversely, a nonzero wedge can request a turn the original gain prevents.

The [first-order Bayesian result](../four-equations/bayesian-evidence.md#matching-one-small-update) requires a particular choice of target. For an interior hand and log likelihood ratio $\ell=\log(L_R/L_B)$, matching requires $\sin(a-\theta)=-\ell/2$. A first-quadrant target can supply that signal exactly when $-2\sqrt p\leq\ell\leq2\sqrt{1-p}$. An arbitrary colour cue has no such guarantee.

### If Action and Norm both move

If unit summaries $\hat a,\hat n$ come from changing models, their mutual angle $\phi$ can change because either summary moved. For a nonzero wedge the normalised bivector selects their instantaneous plane. We must say which frame we keep across observations. Two possible readings give different gates.

| Reading of the angle | Probability | Gain |
|---|---|---|
| Full angle | $p_{\rm rel}=\cos^2\phi$ | $\tfrac12\lvert\sin 2\phi\rvert$ |
| Half angle | $p_{\rm rel}=(1+\cos\phi)/2$ | $\tfrac12\lvert\sin\phi\rvert$ |

The first identifies opposite directions. The second puts orthogonality at half. Neither reading automatically equals the probability of red in the one-hand test.

For operators whose sums and products are defined, the commutator and anticommutator likewise split a product. Their parts need not have the grades of a product of two vectors. Fixed planar rotations commute. State-dependent updates can already depend on order in two dimensions. Rotations in different planes can also fail to commute, as $e_{12}e_{23}=e_{13}$ and $e_{23}e_{12}=-e_{13}$ illustrate for the plane generators.

Zeroing the antisymmetric part is no general test of optimality. Parallel gradients can describe a constrained maximum or minimum. Two commuting observables can favour different choices. Even a stable task may call for a permanent half. The useful question for agency is which differences to act on and which to retain.

### Binary Bayes in hyperbolic coordinates

For $0<p<1$, write $h$ for the **current half log odds** and $\ell$ for the **new log likelihood ratio**. Then

$$
h=\tfrac12\log\frac p{1-p},\quad v=2p-1=\tanh h,\quad
\gamma=\cosh h=\frac{1}{2g(p)}.
$$

Bayes adds $\ell/2$ to $h$. In bias coordinates, with $w=\tanh(\ell/2)$, that is $v'=(v+w)/(1+vw)$. This is the addition law for collinear boosts in units with $c=1$. In $\mathrm{Cl}(1,1)$ the plane generator $B=\gamma_1\gamma_0$ has $B^2=1$, giving $\exp(hB)=\cosh h+B\sinh h$. Finite evidence cannot take an interior prior to an endpoint. Finite positive likelihoods also leave an exact endpoint fixed.

The [cost of forgetting one bit](../four-equations/forgetting-one-bit.md#one-decision) for two equally likely complementary targets is therefore

$$
-\log(2g(p))=\log\cosh h=\log\gamma.
$$

At $p=0.8$ this gives [the familiar $\log(5/4)$](../four-equations/shared-bit.md#starting-at-even-odds), about 0.2231 nats. Along $h(t)=h(0)+t\ell/2$ we have $d\theta/dt=-g(p)\ell/2$ and $dv/dt=2g(p)^2\ell$. The first-order R-rule turn follows the angular derivative when the requested signal fits.

In one-dimensional relativistic motion, $dv/d\tau=(1-v^2)F/m_{\rm phys}$ for proper time $\tau$ and proper force $F=m_{\rm phys}\,dh/d\tau$. The common factor $1-v^2=4g(p)^2$ explains the analogy. The probability identity supplies no independent mass. **Adding a record of experience to Norm is a design choice that the four-way test can reject.**

### What the extra dimension remembers

In $\mathrm{Cl}(1,1)$ take $\gamma_0^2=1$, $\gamma_1^2=-1$ and $\gamma_0\gamma_1=-\gamma_1\gamma_0$. Give red and blue nonnegative support $\alpha,\beta$. With $s=\alpha+\beta>0$ and $p=\alpha/s$, keep both coordinates of

$$
X=\alpha k_+ + \beta k_-=s\gamma_0+sv\gamma_1,\qquad
k_\pm=\gamma_0\pm\gamma_1,\qquad v=2p-1.
$$

An empty record has $X=0$. Its ratio is undefined, so starting the hand at half is a convention. For a nonempty record,

$$
X^2=s^2(1-v^2)=4\alpha\beta,\qquad \mu=\sqrt{X^2}=2s\,g(p).
$$

The geometric analogue of rest mass is the **invariant length $\mu$**. It equals the **total support $s$** at half. A hundred reds alone give $s=100$ and $\mu=0$, since $k_+^2=k_-^2=0$. One of each gives $X=2\gamma_0$ and $\mu=2$. Which quantity matters depends on how we update the record.

* **Count a cue.** Add $k_+$ for red or $k_-$ for blue. With $x=1$ for red and $x=0$ for blue, the change in the mean is $(x-p)/(s+1)$. A larger $s$ makes the same observation count for less.
* **Discount old support.** Replacing $X$ by $\lambda X$ with $0<\lambda<1$ keeps $p$ fixed and gives the next cue more influence. Starting empty and discounting before each addition, red then blue gives $\lambda k_+ + k_-$. Blue then red gives $\lambda k_- + k_+$. Plain counting loses the order.
* **Apply a likelihood ratio.** Since $Bk_\pm=\pm k_\pm$, the boost $X'=e^{(\ell/2)B}X$ multiplies $\alpha$ by $e^{\ell/2}$ and $\beta$ by $e^{-\ell/2}$. This gives the exact Bayes factor $e^\ell$ on the odds. The boost preserves $\mu$ while $s$ can change. Equal prior odds and the same likelihood ratio give equal posterior odds at any scale.

In the [proposed gate](#a-clock-or-a-record-of-success) these coordinates give $X_A=s_A\gamma_0+z\gamma_1$ for the cues and $X_N=s_N\gamma_0+m\gamma_1$ for the reports, before rounding. Once $s_N>0$, the discounted fraction of passes is $(1+m/s_N)/2$. The hand can still issue even odds for red and blue while that fraction changes.

For an interior hand the [one-bit price](../four-equations/forgetting-one-bit.md#one-decision) above is $\log(s/\mu)$. Scaling both counts leaves that price unchanged. The [price of forgetting feedback](#what-would-forgetting-earlier-reports-cost) asks a different question. At the very same hand position, does the extra record change which action serves the goal?

[Lean now verifies the extended geometry](extended-geometry.md), including the clock identity and the action of the matrix exponential. The [binary control result](extended-geometry.md#the-four-equations-supply-a-boost) identifies the optimal boost when we know the passive dynamics and terminal cost. The experiment asks what Norm can discover from the reports it actually receives.

## Related ideas and limits

* The [spacetime algebra formulation of Maxwell’s equations](https://languagelog.ldc.upenn.edu/myl/llog/GullLasenbyDoran.pdf#page=16) combines the field equations as $\nabla F=J$ in suitable units. A vector times a bivector has vector and trivector parts. The commutator now picks out the vector part. A potential follows locally from the homogeneous equations, with gauge freedom. Pauli and Dirac matrices provide other representations of Clifford relations.
* For a Hermitian matrix $X=(tI+x\sigma_1+y\sigma_2+z\sigma_3)/2$, $\det(2X)=t^2-x^2-y^2-z^2$. The map $X\mapsto MXM^\dagger$ for $M\in\mathrm{SL}(2,\mathbb C)$ preserves this determinant. [Normalising the trace](https://arxiv.org/abs/quant-ph/0011111) is a further step. Our real binary hand has one angle. The analogy supplies neither a full qubit nor a physical theory of memory.
* Cache replacement, circuit breakers, complementary learning systems and change detection all suggest ways to separate short-lived evidence from a durable response. For a learning system with temporary context and persistent parameters, the practical question is which experiences should change what survives. These comparisons suggest further tests. They establish no equivalence of mechanisms or safety guarantees.

## Reproduce the longer fair runs

From the repository root, use the [saved rules](learn-norm-rules.csv) and [existing calculation](learn_norm.py). The warm-up returns the probability of having stayed at half. The extra tick only starts the continuation and is excluded from that probability.

~~~sh
cd r-equus-agent
python3 -B - <<'PY'
from statistics import mean
from evaluate_norm import populations
from learn_norm import evaluate

rules = populations()["feedback_winner"].values()
for t in (12, 24, 60, 120):
    survival = mean(evaluate(g, .5, .5, ticks=1, warm=t)[0] for g in rules)
    print(t, f"{survival:.2%}")
PY
~~~

[Back to R-Equus](README.md)
