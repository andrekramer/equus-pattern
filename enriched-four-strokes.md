# The enriched four strokes

*Work in progress · 18 December 2026*

**Sense → Lift → Retain → Squeeze**

A nod means come in. A wink means wait. Give me the cue a bar early and I have to keep something of it until my turn. Now change the order of the four beats. The rule I learnt yesterday starts losing me points. Should I throw it away?

In the [original Equus essay](equus-pattern-post.txt) I asked what a learner could carry from one encounter to the next. [Four beats and two turns](four-beats.md) left me with a second question. **Can the learner discover which ways of responding are worth carrying through a spell when they are losing?**

There are two kinds of memory here. A listener can remember a gesture. A population can remember a way of listening.

## The four strokes, provisionally

1. **Sense.** Compare what arrived with what you expected. Notice when a way of responding that used to work begins to fail.
2. **Lift.** Let several transformations interpret the encounter. They may agree about what to do now and differ about what to do next.
3. **Retain.** Carry forward the states and tendencies that may matter later. Keep some alternatives available even when they lose. The rules for keeping them and bringing them back can themselves be learned.
4. **Squeeze.** Make one prediction or take one action. The other possibilities can survive the choice. What you do may change what you encounter next.

## One possible update

In the original example a single tracker kept a position, a running direction of correction and an estimate of the size of recent corrections. Here a tracker like that could be one member of a population. Deciding which trackers get another turn becomes part of the update.

My shorthand for the widths of the four strokes is now

$$
N \longrightarrow M \longrightarrow D \longrightarrow N.
$$

I have used the same number of channels in and out for convenience. The temporary workspace has $M$ real coordinates, so a complex number takes two places. With one real coordinate for each subset of $N$ features we would have $M=2^N$.

The record that has to survive has $D$ real coordinates. If it consists entirely of $K$ pairs of position and tendency then $D=2K$. Taking $K=N$ gives the familiar $2N$. We have to count any other state we carry too.

### Sense

Suppose a listener receives a reading $x_t$ and a payoff $r_t$ for its previous choice. Two differences it might use are

$$
e_t=x_t-\hat{x}_t,\qquad \Delta r_t=r_t-r_{t-1}.
$$

The first asks how far the reading missed the forecast. The second asks whether we are doing better or worse. A fall in payoff alone cannot tell us whether an old arrangement has returned.

### Lift

Give the listener a population $\mathcal P_t$ of $P$ candidates. For candidate $i$ keep parameters $\theta_{i,t}$, a direction of variation $v_{i,t}$, a working state $s_{i,t}$ and a record $h_{i,t}$. The record might include its best and latest payoffs and whether it is sitting out.

$$
\begin{aligned}
\mathcal P_t &= \big((\theta_{i,t},v_{i,t},s_{i,t},h_{i,t})\big)_{i=1}^{P},\\
z_{i,t} &= \Phi_{\theta_{i,t}}(s_{i,t},x_t,e_t),\qquad i\in I_t .
\end{aligned}
$$

Here $I_t$ indexes the active candidates. Gather their proposals into a temporary workspace $Z_t$. A proposal might contain a new state and a forecast. A candidate sitting out can survive without making a proposal.

### Retain

One possible way to vary a parent is to give its offspring some of the parent's direction of change and a random contribution $\xi$.

$$
v'=\beta v+\sigma\xi,\qquad \theta'=\theta+\eta v'.
$$

Here $v$ is the velocity of the search over transformations. A rotating pair inside $s$ can still carry a gesture through the silence when $\beta=0$. These are two different places to put inertia.

Write the population update as

$$
\mathcal P_{t+1}=\mathcal R_\omega
(\mathcal P_t,Z_t,r_t,\Delta r_t,\xi_t).
$$

The rule has to decide who stays, who varies and who leads next. In a population with a fixed number of places, keeping an inactive candidate costs an opportunity to try something new.

The parameter $\omega$ gives us a second timescale of learning. Across practice duets we can vary the rule itself and score each version by what its chosen leaders earn on subsequent batches. Then freeze $\omega$ and try it on fresh populations. The rule stays fixed while the membership changes.

### Squeeze

A leader can speak for the population. Another possible forecast is a weighted mean,

$$
\hat{x}_{t+1}=\sum_i w_{i,t+1} f_{\theta_{i,t+1}}(s_{i,t+1}),
\qquad w_{i,t+1}\geq 0,\qquad \sum_i w_{i,t+1}=1.
$$

Giving one member all the weight selects its forecast. A rule $a_t=\pi(\mathcal P_{t+1})$ can turn the population’s judgement into an action, such as entering or waiting. The partner may respond differently to each. We keep the forecast and the current payoff for the next comparison.

These equations describe one candidate mechanism. The memory budget includes the surviving parameters, velocities, records and any saved feedback as well as the working states. A fixed rule also has an implementation cost. Counting the output channels alone tells us little about either cost.

## What did the population learn?

In the [retention experiment](four-beats/retention.md) we asked the population to make two decisions. Which teams should it keep? When should it recall one? We also supplied nine adjustable weights and the information they could use. Four independent searches learnt rules that favoured keeping a formerly successful team when it lost its place and responded differently from the new leader. A sudden fall in the leader’s payoff could bring a resting team back.

After the original order of the beats returned without warning, the population had one batch of feedback before the next choice of leader.

| Method | Correct on fresh choices after that batch |
|---|---:|
| Inertial variation, selection and retention (VSR) | 68.12% |
| Six previous winners kept separately | 89.78% |
| Learned retention and recall within 24 places | 93.51% |
| Same idle places and recall times, occupants chosen by lottery | 47.68% |

Of the 353 teams recalled to lead, 207 had never led before. The lottery suggests that *who* survived mattered. Over the first 24 selections the learned rule and the fixed archive performed about equally well. The learned rule cost some accuracy on the first encounter with the changed order. We have tested only two recurring orders.

That is evidence for a candidate learning mechanism in this task. It leaves open how much we owe to search momentum, which forms of representation are worth keeping and whether the rule transfers to unfamiliar changes.

## How much of today will tomorrow need?

Here is a narrower question we can answer exactly. Stop learning. Let a state evolve through silence under a known linear rule. The only thing we hear is a linear reading of that state.

$$
s_{k+1}=F s_k,\qquad y_k=C s_k,\qquad
s_0\in\mathbb R^n,\quad F\in\mathbb R^{n\times n},\quad C\in\mathbb R^{c\times n}.
$$

Take a positive horizon $H$. Give me the **whole** initial state to examine once. I can save a continuous record of it in $m$ real coordinates. After I have saved it, you choose a beat $0\leq k<H$ and one of the $c$ output channels. I must give the sign of that reading from the record, the beat and the channel. Either answer is allowed at zero. The decoder can be arbitrary. I must succeed for every real initial state.

Since $y_k=CF^k s_0$, each possible question selects one row of the [finite-horizon observability matrix](https://ee263.stanford.edu/archive/263lectures_slides.pdf#page=242).

$$
\mathcal O_H =
\begin{pmatrix}
C\\
CF\\
CF^2\\
\vdots\\
CF^{H-1}
\end{pmatrix}.
$$

**The minimum number of continuous real coordinates for this record is**

$$
\boxed{D_{\min}=\operatorname{rank}(\mathcal O_H).}
$$

The usual observability question asks whether the readings determine the initial state. Here we start with the state and ask how much we can forget while preserving every allowed decision.

For sufficiency, keep the scores of a basis of independent rows. Every requested score is a linear combination of those scores. Necessity is the [Equus memory theorem](lean/README.md#the-theorem) applied to this particular list of questions. Even if we only owe one sign, and the continuous encoder is nonlinear, fewer coordinates cannot handle every possible later choice.

### A quarter turn

Take one pair $(q,p)$, turn it by a quarter turn on each beat and read only the first coordinate.

$$
F=\begin{pmatrix}0&-1\\1&0\end{pmatrix},\qquad
C=\begin{pmatrix}1&0\end{pmatrix},\qquad
\mathcal O_2=\begin{pmatrix}1&0\\0&-1\end{pmatrix}.
$$

Today I hear $q$. Tomorrow I hear $-p$. If you only ever ask about today, one real coordinate suffices. If you can ask about either beat, I need two. A third beat gives me $-q$ and a fourth gives me $p$. Neither adds a new independent question.

What if I only hear today’s reading when I make the record? The states $(0,1)$ and $(0,-1)$ sound identical now. Tomorrow they require opposite answers. No amount of storage can supply the missing observation.

In general, today’s reading alone suffices exactly when every difference hidden today stays hidden throughout the horizon,

$$
Cd=0 \quad\Longrightarrow\quad CF^k d=0
\quad\text{for every }0\leq k<H.
$$

If this fails, $d$ and $-d$ give the same reading today and strictly opposite signs on some later channel. If it holds, every pair with the same reading today has the same readings throughout the horizon.

### What Lean checks

The [proof](lean/Equus/Observability.lean) starts with a recurrence and a decoder that receives a beat and a channel separately.

| Theorem in `Equus.Observability` | What it establishes |
|---|---|
| `matrix_reading` | The corresponding row of the stacked matrix evaluates to the reading obtained by stepping the recurrence. |
| `memory` | An exact continuous record of size $m$ exists if and only if $\operatorname{rank}(\mathcal O_H)\leq m$. |
| `rank_mono` | Allowing more beats cannot reduce the minimum. |
| `current_reading_iff` | The condition above is necessary and sufficient for a decoder given only the current reading. |
| `one_beat`, `two_or_more` | The quarter-turn example costs one coordinate for the present and two for any horizon of at least two beats. |

After the [Lean setup](lean/README.md#check-the-general-memory-theorem), run `lake build Equus` from the `lean` directory.

This gives *Retain* a precise job in the linear example. Two states can share a record if their difference lies in $\ker\mathcal O_H$. For the quarter turn, throwing away the tendency is safe for one beat and loses a possible answer as soon as we include the next.

The proof measures the record needed for a known family of sign questions. It gives no bound on the cost of discovering $F$ or $C$, learning a retention policy or running a population. That brings us back to the duet.

**If the listener has to decide what to keep before it knows how the duet will change, which differences can it afford to forget?**

## What can a finite observer afford to forget?

### Dimensions, bits and population slots

Take the same quarter turn. This time I can add one unit to the position after the turn. You see the whole pair $(q,p)$ once and must save a single record before I tell you which question to answer.

$$
y_0=q,\qquad y_1=-p+u,\qquad u\in\{0,1\}.
$$

I can ask for the sign of the position now, or for its sign after the turn. If I ask about the turn I tell you $u$. You get no further reading. As before, either answer will do at zero.

Try $p=1/2$ and $p=3/2$ with the same positive $q$. Both positions start positive and go negative on the passive turn. A nudge sends the first to $1/2$ and the second to $-1/2$. A record of the two passive signs has already lost the difference.

| Questions the record must cover | Minimum continuous real coordinates | Minimum distinct records in a finite code | Minimum fixed-length bits |
|---|---:|---:|---:|
| Now | 1 | 2 | 1 |
| Now or after the passive turn | 2 | 4 | 2 |
| Now or after the turn with either choice of $u$ | 2 | 6 | 3 |

**Dimensions.** Require the saved real coordinates to vary continuously with the initial pair. Keeping $(q,p)$ answers every question. Even with the nudge available I can still ask the two old questions. The earlier lower bound therefore still applies. This argument works even though the unit offset makes the new score affine.

**Bits.** Now allow any encoder into a fixed-length binary word, including one that jumps at a threshold. There are two strict signs of $q$. For each, try $p<0$, $0<p<1$ and $p>1$. The pairs of later signs, with $u=0$ first and $u=1$ second, are $(+,+)$, $(-,+)$ and $(-,-)$. All six combinations must be distinguished. Six records also suffice. Keep the sign of $q$ and count how many of the thresholds $0,1$ lie strictly below $p$. A later sign is negative if the chosen threshold was counted and positive otherwise. This assigns a permitted answer at a tie. Two bits give us four records and three give us eight.

**Population slots.** In the duet, a slot holds a candidate that might play again. We have to say how its parameters, velocity, working state and scores are represented before we can put a price in bits on that slot. The 24 places in the experiment describe a limit on membership. They tell us neither the minimum number of places needed nor the memory cost of the whole learner.

The [Lean proof](lean/Equus/InterventionMemory.lean) checks the table in `Equus.InterventionMemory.quarter_turn`. In the proof, $k$ counts the allowed offsets. The rows use $k=0$ (present only), $k=1$ (offset zero) and $k=2$ (offset zero or one). Run `lake build Equus` from `lean` to check both encoding models.

Here **the option to intervene costs one more bit and no more continuous dimensions**. Timing matters. If I withhold the value of $u$ even when you answer, $p=1/2$ forces opposite replies from the same initial state. Even perfect memory cannot tell you which intervention I chose. The same file checks this case in `hidden_offset`.

## A plan for 2027

**Can a finite observer learn what it can afford to forget before it knows what it will need to remember?**

[Müller](https://link.springer.com/article/10.1007/s10701-026-00913-1) asks what I should expect to experience next. His bit model keeps adding to the history. He also asks what might survive in a model that allows forgetting, provided the observer retains enough evidence for the world it has come to expect. I would like to try a small version of that question. Can the listener keep a regularity of its history, discard the history itself and still recognise when the regularity returns?

**25 December 2026 · A first look at Emad Mostaque**

I’ve started reading [*Intelligent Epistemology*](https://github.com/emad-ii/tfp/blob/main/manuscript/Intelligent%20Epistemology.pdf) and [*The First Principle*](https://tfp.ii.inc/books/the-first-principle-2026-12-10.pdf#page=115). I haven’t read either in full. I’m putting Mostaque alongside Müller here to record a question for Equus.

What caught my attention in §3 of the paper is that a whole family of possibilities can be a complete answer. I may have to act on one of them while the evidence still leaves the others open. In chapter 18 of the book Mostaque also asks where the hypotheses worth testing come from. His account of how to weigh them leaves that step open.

Suppose I think I’m watching one fixed light. [Two lights flashing in turn](#what-would-it-cost-to-notice-the-other-light) could keep exactly the same rhythm. I could predict every flash correctly and still be wrong about how many lights there are. If all I keep is the timing, how would I tell whether I never saw a change of bearing or saw one and forgot it?

**Can a finite observer learn to preserve the conditions under which its own beliefs could be overturned?**

Could a population using inertial VSR learn when to spend a bit remembering that a flash came from the other direction, even though that bit buys it nothing on the next timing prediction?

Mostaque’s discussion of reliability (§16) makes me wonder whether memory could help me judge how much to trust a new reading and how much to trust my own forecast. Could the same inertia keep me refining *early or late* long after it would pay to ask *left or right*?

**Can a finite observer learn when to refine an existing difference and when to make a new one?**

### 1. What does it cost to keep two possibilities open?

Start with two known linear regimes on the same state space. Suppose the observer can examine the whole initial state and the decoder will be told which regime governed the interval. Write $O_A$ and $O_B$ for their finite-horizon observability matrices. If we already keep the scores $O_A s_0$, how many extra continuous coordinates must we save while we still have $s_0$?

$$
\Delta D =
\operatorname{rank}\begin{pmatrix}O_A\\O_B\end{pmatrix}
-\operatorname{rank}(O_A).
$$

This follows from the existing [supplement theorem](lean/Equus/ChangingQuestions.lean) (`canSupplement_iff`). If every row of $O_B$ is a linear combination of rows of $O_A$, the extra cost is zero. The intervention example shows why I would still check the bit count.

Next, allow a switch during the interval. The order can matter. A turn under $A$ followed by one under $B$ gives $F_B F_A s_0$. Use [switched linear systems theory](https://www.sciencedirect.com/science/article/pii/S0005109816303259) to write down the questions for the permitted sequences. Check the resulting memory bound in Lean when the decoder knows the sequence. Then hide the sequence and let the observer make measurements or act. Use [observation and forgetting](lean/Equus/Observation.lean) to ask whether a missed distinction was ever available to keep.

#### What would it cost to notice the other light?

In [The Cost of a Difference](The-Cost-of-a-Difference.md) I can be wrong about when the next flash is due. I can also be wrong about how many lights I am watching. I would try these separately.

**A missing flash.** At one place in a learnt rhythm let $p$ be my forecast of a flash. Score it against what arrives *before* I turn the hand. Give the observer an isolated missed flash, then on separate trials a lasting change of rhythm. How quickly does it recover from each? What does a readiness to revise cost on clear nights?

The essay suggests a variation on the R-rule. In the [tensor geometry paper](https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) the price of sharing a binary label at three sites is half their triangle’s perimeter. On the essay’s unit baseline, fixing the extra price at $\epsilon>0$ gives an ellipse with foci at the two ends. Its horizontal and vertical semiaxes are $a=1/2+\epsilon$ and $b=\sqrt{\epsilon(1+\epsilon)}$. I would scale the allowed height $y_{\max}(p)$ to match the original gain at $p=1/2$. The ellipse then gives

$$
\tilde p=\frac{p+\epsilon}{1+2\epsilon},\qquad
g_\epsilon(p)=\frac{y_{\max}(p)}{2b}
=\frac12\sqrt{1-\frac{(p-1/2)^2}{a^2}}
=\sqrt{\tilde p(1-\tilde p)}.
$$

We can check the allowance directly. For $0\leq p\leq1$, at height $y_{\max}(p)$ the distances to the two ends are $\epsilon+\tilde p$ and $\epsilon+1-\tilde p$. Their sum is $1+2\epsilon$, so the extra half-perimeter is exactly $\epsilon$. Go any higher and both distances increase. This works all the way to the ends of the baseline.

**Can I revise a certainty?** Suppose I am certain the light will flash. It stays dark. With the original R-rule, $g_0(1)=0$ and my hand never moves. The same difficulty arises if I am certain of darkness and the light flashes.

The proposed scaling keeps $g_\epsilon(1/2)=1/2$. At the two ends it gives

$$
g_\epsilon(0)=g_\epsilon(1)
=\frac{\sqrt{\epsilon(1+\epsilon)}}{1+2\epsilon}>0.
$$

I draw $p$ towards half **only when computing the gain**. I still compare the incoming impression $\alpha$ with the expectation $\theta$ that made the forecast $p=\cos^2\theta$. One turn gives

$$
\theta'=\theta+\eta\,g_\epsilon(p)\sin(\alpha-\theta),
\qquad p'=\cos^2\theta'.
$$

Start at $\theta=0$ or $\pi/2$. For $\epsilon>0$ and $0<\eta\leq1$, any different impression $\alpha\in[0,\pi/2]$ takes the forecast **strictly inside the interval** in one turn, $0<p'<1$. If the impression agrees, the hand stays still. I can be certain when I make the forecast and still be able to revise it when the next observation arrives.

The [Lean proof](lean/Equus/GeometricAllowance.lean) starts from the extra half-perimeter in the essay. In `Equus.GeometricAllowance`, `affordable_iff` checks the exact budget, `normalized_height` and `geometric_update` connect it to the turn, and `original_stuck`, `agreement` and `revises_certainty` check what happens at certainty. Run `lake build Equus` from `lean` to check the proofs.

Using this geometric allowance to set the gain is a modelling choice. The proof gives no conversion between geometric price, stored bits and prediction errors. Whether the change improves forecasts is a separate question.

Compare $g_\epsilon$ with the original $g_0(p)=\sqrt{p(1-p)}$ and a simpler floor $\max\{g_0(p),g_\epsilon(0)\}$ at the same learning rate. Start some trials exactly certain and others nearly certain. Compare squared forecast errors through the change and over the whole run. Does the shape of the curve help beyond letting a stuck hand move?

**A second light.** On each trial choose with equal probability between two histories with identical flash times and at least two flashes. In one every flash comes from the left. In the other the flashes alternate left and right, starting on the left. Once the lights go out I sometimes ask whether the bearing changed. A perfect clock cannot answer. Compare an observer given only times, one that saw the bearings and discarded them, and one that kept a single flag for a flash on the right.

Before the first flash, let the observer pay $c$ points to keep the flag for that trial, with $0<c<1/2$. Otherwise only timing survives. Ask the question independently with probability $f$ and charge one point for a wrong answer. Without the flag the best guess is wrong half the time when asked. With it the answer is certain. The expected saving after paying for the bit is $f/2-c$. **Can inertial VSR learn when that bit earns its keep?** Vary $f$ across the break-even point $f=2c$ without announcing the change. Compare the learner’s total cost with always keeping the flag and always discarding it. We supply the flag and the possible question. Discovering that bearing is worth attending to in the first place would be a further experiment.

#### Can two learners be equally certain yet retain different ways of being persuaded otherwise?

Reading [Pusey, Barrett and Rudolph](https://arxiv.org/abs/1111.3328) left me with two questions. What does an observer need to keep to predict the experiments I let it perform? What distinctions must survive in the system it is trying to predict? Here I can try both questions on the two classical rotors in [Four Beats](four-beats.md#where-the-r-rule-enters).

**What the gain leaves out.** Let $a,b$ be the two complex scores, with $T=|a|^2+|b|^2>0$. I keep the first share $p$ and the oriented difference $z$ together.

$$
p=\frac{|a|^2}{T},\qquad
z=\frac{a\overline b}{T}=\sqrt{p(1-p)}\,e^{i\phi}.
$$

Here $\phi$ is the argument of $a\overline b$ when the product is nonzero. The original R-rule uses $\lambda=\eta|z|$. Call the second reading $d=|a-b|^2/(2T)$. With the two turns of the duet, equal positive retention and no new gesture, we get

$$
d_t=\tfrac12-\operatorname{Re}z_t,\qquad
d_{t+1}=\tfrac12-\operatorname{Im}z_t.
$$

For example, take $a=2$ and $b=i$ or $-i$. In both cases $p=0.8$, $|z|=0.4$ and $d_t=0.5$. The next readings are $0.9$ and $0.1$. The sign of the tension, $-\operatorname{Im}z$, mattered one beat later.

**What happens at certainty?** The pair $(p,z)$ fits into a matrix whose determinant is easy to check.

$$
M(p,z)=\begin{pmatrix}p&z\\ \overline z&1-p\end{pmatrix},
\qquad \det M=p(1-p)-|z|^2.
$$

Since $|z|^2=p(1-p)$, the determinant is zero for every relative phase. At $p=0$ or $1$, $z$ vanishes. No orientation survives in it.

Could I put the modified gain $g_\epsilon(p)$ in place of $|z|$ and keep the same diagonal? For $\epsilon>0$ the determinant becomes

$$
\det M\bigl(p,g_\epsilon(p)e^{i\phi}\bigr)
=-\frac{\epsilon(1+\epsilon)(2p-1)^2}{(1+2\epsilon)^2}.
$$

It is zero at $p=1/2$ and strictly negative everywhere else in $[0,1]$. A positive semidefinite matrix cannot have a negative determinant. That gives me a reason to use $g_\epsilon$ to set the size of a revision while leaving $z$ to describe the present distinction.

**Where could a difference survive?** Start two copies of the duet from rest with retention $\rho=1/\sqrt2$. Play opposite phrases. Both end with $p=1$ and $z=0$. Now give each the same gesture $+1/2$.

| Phrase | Scores $(a,b)$ before the gesture | Scores after it | New $p$ |
|---|---|---|---:|
| $(-1,-1/2,0,1/4)$ | $((1-i)/2,0)$ | $(1,1/2)$ | $4/5$ |
| $(1,1/2,0,-1/4)$ | $((-1+i)/2,0)$ | $(0,1/2)$ | $0$ |

The first rotor kept a sign that the matrix discarded. The incoming gesture gave that sign a reference. If I had saved only the matrix I would have had to give the same prediction in both cases.

The [Lean proof](lean/Equus/OrientedDifference.lean) checks the determinant, the failed substitution and the two readings in silence. The theorem `equally_certain` follows both phrases through the existing Four Beats update. Both copies use the same fixed rotor rule. The difference comes from the states they retained. The scalar R-rule above, given the same expectation, impression and parameters, would make the same turn in both cases.

The question for 2027 is whether a population can learn to keep such a difference. Give two learners the same storage budget. Train one to predict only during silence and the other sometimes to predict the effect of a fresh gesture. Test both on new pairs of histories with identical $(p,z)$. Can either predict which history will lead to the larger revision when the same gesture arrives? This is a question about learning. I make no claim about quantum mechanics.

### 2. Does learned retention help with unfamiliar changes?

The four [retention rules](four-beats/retention-rules.json) learnt on two orders of the beats, A and B. Keep their weights frozen. Test a third order, a return to a familiar one and a separate task with gradual drift. How quickly does each population recover? How much does it lose by making room for old candidates when the change is new?

Compare learned retention with ordinary inertial VSR, the fixed archive, a small Bayesian mixture of predictors and a version that gives shorter descriptions more prior weight. Specify the finite model list and the code used for those descriptions. Count stored bits at a stated precision, including parameters, velocities, dormant candidates, records and learned rule weights. Report slots, fixed implementation costs, training effort and computation per step separately. Give each method the same observations and the same storage budget in bits. Report the original six-winner archive separately if its extra places take it over budget.

Measure the first choice after feedback, cumulative errors over the first 24 choices and performance over the whole run on fresh trials. The duet gave us a reason to keep these measures separate. The learned rules averaged 3.72 percentage points more than the archive after one batch on the return to A, but only 0.08 points on average over the first 24 selections. We also paid for it in accuracy on the first encounter with B.

Move on to the [pendulum](#one-observer-and-a-physical-environment), first watching it and then allowing the observer to push it. For the active trials match the starting conditions, disturbances and cost of acting. Each observer can then bring about a different stream of readings.

### 3. What could we report?

Aim for a short open paper, the Lean checks and a reproducible benchmark small enough to run on a laptop. Compare with [predictive rate-distortion](https://arxiv.org/abs/1412.2859) when we allow errors. Report where a simple archive does as well, where the cost of retaining alternatives outweighs the benefit and which results survive a change of task.

[Müller’s Algorithmic Idealism](https://mpmueller.net/aid/), [QBism](https://arxiv.org/abs/1311.5253) and [relational quantum mechanics](https://arxiv.org/abs/quant-ph/9609002) offer different questions about prediction, action and the observer. Our experiments concern a candidate learning mechanism in classical simulations. They cannot decide between interpretations of quantum mechanics.

Once we understand one observer, let two observers act on the same pendulum. What can each predict from its own record when the other can also give it a push? For layers and nested loops I would also compare the information available to a loop with the observer windows and policies proposed in [Recursive Trace Logic](https://traceinstitute.org/research/). Whether the two descriptions pick out the same distinctions is an open question.

## Future experiments with layers and nested loops

### One observer and a physical environment

Go back to the pendulum in the [original essay](equus-pattern-post.txt). Start with a single Equus loop watching a simulated pendulum. On each tick the observer sees the position of the bob, checks its last forecast and predicts the next position. We give it neither the velocity nor the length of the pendulum.

This is our base case. The forecast from **Squeeze** comes back into **Sense** on the next tick. The pendulum swings independently of the forecast. The observer’s loop closes even when the other side of the encounter has nothing to learn.

Let the bob pass through the middle going left on one occasion and right on another. Give the observer the same reading at the crossing, first with its memory intact and then with it cleared. Can it tell which way the bob will go? In the theorem we gave the encoder the whole initial state. Here the observer has to pick up the missing tendency from successive glimpses.

### What passes between layers?

Let the **Squeeze** of one layer supply the **Sense** of the next. The first could estimate the motion from successive positions. The second could use those estimates to predict where the bob will be several ticks ahead. Try passing position alone, then position and estimated tendency. Finally, let the population learn which two numbers to pass.

The second layer may have a memory of its own. If it receives every position it might recover the tendency for itself. What happens if we sample a steady swing every half period, starting at the middle? Now every position it receives is zero. Could the first layer, still watching every tick, pass on what the second would otherwise miss?

### What makes a loop nested?

Now let a slower loop observe the fast tracker. Every few ticks it receives a summary of the tracker’s recent errors and the disagreement among its candidates. It keeps its own record, predicts whether the tracker will recover and can ask it to recall a resting candidate. The consequences of that choice come back to the slower loop in the next batch of errors.

In the [retention experiment](four-beats/retention.md) a rule learnt across practice duets could already bring a resting team back when the leader stumbled. What would we gain by giving the rule its own memory of how earlier interventions turned out? Could inertial VSR learn when to intervene and when to leave the tracker alone?

Use the small-angle model. Change the length of the pendulum without warning, then change it back. On other trials give it a single push. Both can spoil a forecast. In this model the push leaves the period alone and the change of length alters it.

Give all three arrangements the same stream of positions and the same total allowance for memory and computation. Compare their errors at the same forecast horizon on fresh trials after each disturbance and on the return to the old length. Let the outer loop watch with its influence on the tracker disconnected. Then give it the same number of interventions as in the original run, at shuffled times. Does it matter *when* it steps in?

Finally, let the observer give the bob a small push of its own. One of its choices can now change what it will see next. We can try that step before replacing the pendulum with another learner.

**Can an observer learn when the world has changed enough to change how it learns?**

## Two ideas from the Hypercube of Opposites

I would like to bring two ideas from the earlier hypercube work into the 2027 experiments. How can a learner try a change without losing a reply it can already rely on? How can it keep a reply alive when each of the processes carrying it would fade away on its own?

### Can a useful mutation get a hearing?

One use for the larger workspace $M$ is redundancy. I can make several copies of a transformation and allow them to vary independently. Let three copies forecast whether the light will flash. Two still give the old answer. A small change in the third makes it disagree. If the majority speaks for the observer, a mistake by the third copy does no harm to this reply.

But suppose the third copy is the only one to get it right. **The same vote that protects me from a mistake can hide a discovery.**

Keep each forecast until the observation arrives. Score each copy against what actually happened, including the one I overruled. Could inertial VSR select a useful mutation and let it spread while the other copies carry on doing their job? Count any forecasts, scores and changed transformations carried into the next tick against the memory budget $D$.

A majority can be wrong too. Try independent errors in several copies, then give them all the same error. Compare majority voting alone, voting with selection on the individual forecasts, and spending the same space on different transformations from the start. Count the previously correct replies we lose and the time it takes a better reply to reach the output after the rhythm changes.

### Can two fading signals keep each other alive?

Take the active impression $A$ and the normative expectation $N$ from [The Cost of a Difference](The-Cost-of-a-Difference.md), an unpublished draft for 2027. Here $N$ means what I have learnt to expect. Suppose that in silence each signal loses a quarter of its value on every tick. For this first example I give them the same rate of decay. Now let each pass a quarter of its present value to the other.

$$
A_{t+1}=\tfrac34 A_t+\tfrac14 N_t,\qquad
N_{t+1}=\tfrac14 A_t+\tfrac34 N_t.
$$

Each process is dissipative in isolation. Once they reinforce each other, adding and subtracting the two equations gives

$$
A_{t+1}+N_{t+1}=A_t+N_t,\qquad
A_{t+1}-N_{t+1}=\tfrac12(A_t-N_t).
$$

Let the two signals run for $n$ ticks without another observation. With both links cut, each becomes $(3/4)^n$ times its original value and tends to zero. With mutual reinforcement the two equations give

$$
A_n+N_n=A_0+N_0,\qquad
A_n-N_n=2^{-n}(A_0-N_0).
$$

Both signals approach the initial average $(A_0+N_0)/2$. If they started equal, both keep that value indefinitely. If they started with equal and opposite values, both tend to zero.

Suppose I expected a flash and saw darkness. Start the clock at that instant with $A_0=0$ and $N_0=1$. After four ticks of silence I have

$$
A_4=\frac{15}{32},\qquad N_4=\frac{17}{32},\qquad
|A_4-N_4|=\frac1{16}.
$$

Suppose I only register a difference of at least $1/10$. If I compare the signals after three ticks, the gap is $1/8$ and I still notice it. Wait one more tick and I miss it. In exact arithmetic an initial disagreement remains nonzero at every finite tick, yet eventually falls below any fixed positive threshold.

**A trace of my expectation can survive while the difference that challenged it fades.** The expectation itself has changed. In this example it tends to half.

The [Lean proof](lean/Equus/MutualReinforcement.lean) checks the isolated and coupled dynamics, their limits and the missed flash. In `Equus.MutualReinforcement`, `gap_nonzero` and `below_threshold` distinguish an exact difference from one the detector can still register. Run `lake build Equus` from `lean` to check the proofs.

I chose the coupling to balance the loss exactly. With equal links and three quarters retained on each side, `balance_iff` shows that only a quarter on each link preserves a nonzero sum.

Could a population learn how much reinforcement to keep? Try a faster impression and a slower expectation, disturb the coupling and cut each link in turn. Test whether the listener can still report a missing flash after a long silence and whether it can let go of an expectation that has ceased to be useful.

### What would this explain?

A loop might keep a distinction alive. Another might learn when to change the way the first one does it. Even if I build a model of a model, or include the observer in the account as in second-order cybernetics, I don’t think I have explained consciousness. I can describe how the observer comes to register a missing flash. Why there should be anything it feels like to miss one remains open.
