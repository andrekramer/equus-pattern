# Building a Markov model from duals

*Next experiment for [R-Equus](../r-equus-agent/README.md). The three-state scores below are analytical benchmarks. We have yet to test the learner.*

**Would you keep a distinction that gets you no closer to the right answer?**

In [Monty Hall](../r-equus-agent/monty-hall.md) we gave Norm four questions. It learnt when to keep the mark of the first door. We supplied the very idea of comparing marks. Can Norm now make a new question out of what it has seen?

Start with the [three-state world](#three-states-two-colours), giving the learner just a stream of colours and one hand forecasting red next. Knowing today's colour buys nothing on its own. Now ask **how did I get to this blue?** Depending on the answer, the chance of red next is either 90% or 10%.

The [first test](#how-a-state-could-earn-a-hand) is whether Norm can build that distinction and leave red alone. The experimenter knows the three rows of the matrix. The learner sees neither the state names nor the transition probabilities. Once the forecasts are frozen, [change the goal](#change-the-goal-and-keep-the-world-the-same) without changing a single observation.

## Where the matrix fits in the Equus loop

The [four strokes](../enriched-four-strokes.md#one-possible-update) suggest one way to build up to a space of possibilities.

$$
\underbrace{N}_{\text{Sense}}
\longrightarrow \underbrace{M}_{\text{Lift}}
\longrightarrow \underbrace{2N}_{\text{Retain}}
\longrightarrow \underbrace{N}_{\text{Squeeze}}.
$$

**The growing Markov model could furnish the larger $M$ space.** At Lift, several possible descriptions of the present can each suggest where the learner might go next. A transition matrix $Q$ organises those possibilities. We can start with a few distinctions and add rows and branches as they earn their keep.

**We can fill in the matrix in parallel.** Different candidates can test different divisions of the same history. Independent rows can accumulate counts from separate trajectories, and the hands on an observed branch can calculate their turns from the same snapshot. Combine contributions to a shared row before committing the update. On a single stream we still have to respect the order of successive turns. One observation supplies evidence only for the transitions it bears on.

A **trace could give us a collapse of the $M$ space to $2N$ or $N$**. For example, keep a weight for each of $2N$ visible states, grouped into $N$ pairs, then read out one difference per pair. Where the task permits it, take a trace directly onto $N$ visible states and read out their weights. We would have to test what each collapse preserves for the next choice.

For instance, a pair of red and blue weights can give one prediction. Test that prediction against the next colour, then feed the error back into the next turn. Check separately whether discarding the pair loses the [support behind the prediction](../r-equus-agent/extended-geometry.md). The same 50% forecast could reflect a tie after two observations or after two hundred.

Here $M$ counts workspace coordinates. A trace onto $s$ states gives an $s\times s$ transition matrix. The $s$ weights describe activity on those states. Count any matrix entries, paired tendencies, rules and records that survive the step against retained memory. Pairing the weights and reading out differences are choices we make in the loop. The trace theorem alone fixes neither the widths nor the readout.

## Two ways to lose sight of a state

In [*Traces of Consciousness*](https://www.preprints.org/manuscript/202410.1305), Hoffman, Prakash and Chattopadhyay consider what an observer sees on successive visits to a subset $S$ of states. [Recursive Trace Logic](https://traceinstitute.org/research/) goes on to ask how the observer's state space can itself change. Our narrower question is which rows Norm should create or retain. Splitting a row by its history and taking a trace are different operations. We treat the distinctions as records a learner can use. Whether they are experiences is a metaphysical question outside this test.

Nicolas Brodu asks which histories we can treat alike once we know the goal. In [*Reconstruction of Epsilon-Machines in Predictive Frameworks and Decisional States*](https://arxiv.org/abs/0902.0600) (2011, §3.2), histories belong to the same *causal state* when they give the same probability distribution over the outcomes we want to predict. They belong to the same *decisional state* when they offer the same set of optimal choices and the same maximum expected payoff.

For the Equus loop these questions meet at Retain. Given what the learner can see, which distinctions should it keep when storage is limited and the goal can change?

**Skipping visits.** Put the visible states first in a fixed finite Markov chain. The transition matrix at successive visits to $S$ is

$$
Q=\begin{pmatrix}A & B\\ D & C\end{pmatrix},
\qquad Q_S=A+B(I-C)^{-1}D.
$$

The second term sums the ways of leaving $S$ and returning through hidden states. In matrix terms, $I-Q_S$ is the Schur complement of $I-C$ in $I-Q$. The formula assumes a return with probability one from every hidden state in the block. A closed hidden class makes $I-C$ singular. Check return paths again after pruning. Many larger chains can have the same trace.

**The exact trace is itself Markovian.** Once we know the current visible state, earlier visits cannot improve the true next-visit probabilities. That makes a trace a useful control.

**Merging observations.** Now keep every tick, but give two underlying states the same colour. Their chances of producing red next may differ. Remembering the previous colour can tell us which blue we are seeing. This is the experiment in which a new distinction can help.

## Three states, two colours

Let $R$ be red, $U$ blue just after red and $V$ blue just after blue. Use the following fixed chain. Only the experimenter sees the state names.

| Current state | Next $R$ | Next $U$ | Next $V$ | What the learner sees now |
|---|---:|---:|---:|---|
| $R$ | 0.5 | 0.5 | 0 | Red |
| $U$ | 0.9 | 0 | 0.1 | Blue |
| $V$ | 0.1 | 0 | 0.9 | Blue |

The stationary weights are $(1/2,1/4,1/4)$. With just the current colour to go on, both rows give even odds. If instead we skip visits to $V$ and distinguish $R$ from $U$, an excursion from $U$ reaches $R$ before revisiting $U$ with probability one.

$$
P_{\text{next colour given current colour}}
=\begin{pmatrix}1/2&1/2\\1/2&1/2\end{pmatrix},
\qquad
Q_{\{R,U\}}=\begin{pmatrix}1/2&1/2\\1&0\end{pmatrix}.
$$

These answer different questions on different clocks. The colour table looks like a fair coin. The sequence gives us a way to test that impression.

| History available now | Chance of red next | Best guess |
|---|---:|---|
| Red, whatever came before | 50% | Either |
| Red then blue | 90% | Red |
| Blue then blue | 10% | Blue |

In stationarity, a listener that sees only the present colour can guess correctly **50%** of the time at best. Keeping the extra distinction on blue raises that ceiling to **70%** overall. For a listener forecasting the true conditional probabilities, the saving in expected log loss per observation is

$$
\tfrac12\left(0.9\log(1.8)+0.1\log(0.2)\right)
\approx 0.1840\ \text{nats}.
$$

The extra hand earns its place on blue. Splitting red by the same comparison gains nothing. This gives us a fourth meaning of [a hand at half](what-deserves-a-hand.md#what-does-half-mean). It may average over two quite different answers.

## How a state could earn a hand

Give Norm one way to propose a split. **Take a history that already has a hand and look back one colour further.** Start with the empty history, which matches everything. The first trial separates histories ending in red from those ending in blue. Extending the blue history produces red–blue and blue–blue. Extending red instead produces red–red and blue–red. Only the learner's observations can tell it which trial to keep.

These history endings form a small [variable-length context tree](https://onlinelibrary.wiley.com/doi/10.1111/rssb.12511). We supply the colour alphabet, the order of events and the operation for extending a history. The learner constructs the rows. Discovering a new sensory feature would be a further step.

### The first distinction earns nothing on its own

Here are the stationary scores for **fixed forecasts using the true conditional probabilities**. Each row scores the next colour on every tick. Squared error is for the red indicator.

| Histories with their own hand | Hands | Best accuracy | Mean squared error |
|---|---:|---:|---:|
| All histories together | 1 | 50% | 0.25 |
| Red, blue | 2 | 50% | 0.25 |
| Red–red, blue–red, blue | 3 | 50% | 0.25 |
| Red, red–blue, blue–blue | 3 | 70% | 0.17 |

On blue the squared error falls from $0.25$ to $0.9\times0.1=0.09$. Blue occurs half the time, so the saving is $0.08$ per tick. A rule that requires a strict improvement in the true score **at every extension** stops at the first row. This obstruction depends on how we let the learner build a history. A learner allowed to compare two-symbol histories directly can skip the unprofitable step.

### Give a new question time to prove itself

A hand lingering at half or settling stubbornly elsewhere can prompt a review. A fresh hand needs observations. A successful half needs protection. A bias shared equally by both routes calls for correcting the existing hand. **What would justify a split?**

Subtract the pooled forecast of half from the next outcome (one for red, zero for blue). The mean error is $+0.4$ after red–blue and $-0.4$ after blue–blue. On red the mean error is zero on both routes. A hand can be right on average while missing in opposite directions on the two routes into it.

Give Norm room for three retained hands. Compare two rules on the same streams.

| Rule | What happens if the first split fails to improve the score? |
|---|---|
| Immediate selection | Remove it. The learner returns to one hand. |
| Provisional retention | Give it one further trial. Keep both changes together only if the resulting tree earns its place. |

1. **Propose.** During practice, tally the next colour by the route into each trial row. Require a minimum number of visits on each route, set in advance. Among eligible rows, extend the one with the largest absolute difference in mean errors against a common forecast. If none qualifies, keep the shorter histories. Allow just one extension beyond the current colour. Swap the colour names on paired runs to check that the proposal follows the evidence.
2. **Fit.** On fresh observations fit the pooled hand, the two colour hands and the proposed three-hand tree. Start each new R-rule hand at half. Turn towards red on red and blue on blue, updating only the hand that made the prediction in each tree. Also run a frequency estimate for each context. Charge the route tallies, trial hands and discarded work to the search.
3. **Select.** Freeze the estimates. Use the same trials for both rules. On a separate stream, immediate selection admits the third hand only if the two colour rows beat pooling by a preset margin. Provisional retention may judge the third hand even if that test fails. This isolates the retention rule at a shared search cost. Choose the smallest eligible tree within the margin of the lowest mean squared error. Pooling is always available.
4. **Test.** Freeze the tree and forecasts on an independent stream. Read the retained context, predict, then reveal the next colour and advance the context. Discard the trial records. Score how often Norm proposed the right split, how often it kept it and how well it forecast afterwards.

Use frequencies for the primary comparison. Repeat selection with [raw and rescaled readings](../r-equus-agent/monty-hall.md#a-good-question-can-lose-its-hand) of the same R-rule angles. Also test those readings on the tree the frequencies chose. The route tallies already contain information about the longer histories. The test is whether Norm converts that evidence into a useful permanent row under a budget.

There is a separate danger when a hand [turns to stone](../four-equations/escape.md#what-changed). At exactly zero or one the original gain vanishes. Give a firm answer while keeping a movable estimate, or let Norm reopen the same question at half after contrary evidence. A reset restores movement. A split gives two histories different answers.

### From three hands to one matrix

With the useful split in place, red always leads to $R$. Blue from $R$ leads to $U$, and blue from either blue state leads to $V$. Each hand supplies a red probability and its complement supplies the other branch. Over successive observations the learner can fill the three rows of $Q$ from its own histories. The mapping from histories to rows matters as much as the numbers in them.

Creating a state divides the histories that select a row. A second use of duals is to divide the possible destinations **within** a row. A full binary tree for $K$ destinations has $K-1$ hands, each with $p=\cos^2\theta$ and gain $g(p)=\sqrt{p(1-p)}$. Learning along one branch limits the work per observation. A full tree in every row still takes $K(K-1)$ hands. Sparsity has to come from restricting, sharing or pruning branches.

The [continuous Bayesian update](what-deserves-a-hand.md#how-could-a-learner-manage-its-hands) $\dot p=g(p)^2\ell$ has the two-type replicator form for a fixed log likelihood ratio $\ell$. It adjusts the weights of alternatives already present. Norm has the separate job of trying a new distinction and deciding whether to keep it.

For true and forecast rows $P$ and $F$ on the same tree, let $P(v)$ be the probability of reaching split $v$ and $q_v,s_v$ the respective conditional probabilities of going left. With forecast support wherever $P$ is positive, the KL chain rule gives

$$
D_{\rm KL}(P\Vert F)
=\sum_{v:\,P(v)>0}P(v)\,
D_{\rm KL}\!\left(\mathrm{Bern}(q_v)\Vert\mathrm{Bern}(s_v)\right).
$$

This prices prediction errors within a row. The [finite control result](../four-equations/finite-horizon.md#where-an-approximation-pays) assumes strictly positive passive transitions. Our chain has zeros and the learner observes it without steering it. Keep forecast loss in nats, reward in points and resource counts separate.

### What survives a single split or collapse?

**Proposed Lean 4 lemma.** Can Norm open one cell into two without changing the price of the original choice? And if the two children later acquire different prices, what must Norm keep when it folds them back together?

Start with one destination $i$ in a finite transition row $p$. **`splitAt`** replaces $p_i$ by $p_i\lambda$ and $p_i(1-\lambda)$, leaving the other entries alone. One new hand can supply $\lambda=\cos^2\theta$. **`collapseAt`** adds the two entries. Both moves preserve total mass. Splitting then collapsing recovers the row exactly. Going the other way requires remembering the proportion whenever the parent has positive mass.

**Free energy.** Hold all other costs fixed, give the children real costs $c_L,c_R$ in nats and take $0<\lambda<1$. In the [one-step Gibbs problem](../four-equations/gibbs.md) the children contribute $p_i m$ to the partition sum, where

$$
m=\lambda e^{-c_L}+(1-\lambda)e^{-c_R},\qquad
c_i=-\log m,\qquad
r=\frac{\lambda e^{-c_L}}{m}.
$$

For $p_i>0$, this is the **unique parent cost** preserving the partition sum and hence the free energy $-\log Z$. Copying the original cost to both children works automatically. The optimal left share given arrival at the parent is $r$. This is exactly the [Chevron boost](../r-connections/README.md#positive-assent-on-two-slots-is-a-boost-and-a-scale) with log likelihood ratio $c_R-c_L$.

The [two flash sensors](../lean/CheckChevronAssent.lean#L13-L38) make a useful check. With $\lambda=4/5$, both give $r=1/2$. Yet $m$ is $8/25$ in one case and $4/25$ in the other. Remembering only the even odds would lose a difference of $\log 2$ nats in the parent cost.

**The tight bound.** Let $q$ be a candidate row supported on $p$. Split $q_i$ with any left share $u\in[0,1]$ to obtain $q'$. Write $J$ for expected cost plus KL to the corresponding passive row. With the parent cost above, aim to prove

$$
J_{\rm fine}(q')-J_{\rm coarse}(q)
=q_i\,D_{\rm KL}\!\left(\mathrm{Bern}(u)\Vert\mathrm{Bern}(r)\right)\ge0.
$$

Collapse removes exactly this charge. Equality holds precisely when $q_i=0$ or $u=r$. For identical child costs, $r=\lambda$ and this gives one term of the tree identity above. Repeated splits then add one charge per branch, weighted by the chance of reaching it.

For Lean, represent the untouched destinations by `I`. Use `Option I` with `none` as the parent and `I ⊕ Bool` after the split. Cancel the untouched terms and apply [`Gibbs.gibbs_finite`](../lean/Equus/Gibbs.lean#L122-L142) to the two children. Check zero parent mass separately. This is the first stopping point.

**Detailed balance needs a whole matrix.** As a follow-up, split the same destination in every row with the same fraction, then give both children copies of the resulting parent row. Splitting the stationary weights in the same proportions preserves detailed balance if the old chain had it. This is a special case of [Wolfer and Watanabe’s memoryless Markov embeddings, Lemmas 4.5 and 4.7](https://arxiv.org/pdf/2203.04575#page=24). [Green’s reversible-jump MCMC](https://doi.org/10.1093/biomet/82.4.711) concerns a separate balance condition on moves between models.

Our [two blue states](#three-states-two-colours) deliberately have different outgoing rows. The stationary flow from $V$ to $R$ is $1/40$ and the reverse flow is zero. Merging the blues conserves mass but hides the 90% and 10% forecasts. This is where a learner can benefit from remembering its history. [Skipping visits in a trace](#two-ways-to-lose-sight-of-a-state) changes the question again.

## Change the goal and keep the world the same

Replay exactly the same colour sequence. Let the learner **call red** or **wait**. A correct call earns one point, a wrong one loses $c$ points and waiting pays zero. Always reveal the next colour, even after waiting. Neither the choice nor the price changes the chain.

If the chance of red is $p$, calling earns $p-c(1-p)$ on average. It pays when $p>c/(1+c)$.

| Cost of a wrong call | Threshold | Best action with the distinction | Gain over using only the current colour |
|---|---:|---|---:|
| 3 points | 75% | Call only after red then blue | 0.15 points per tick |
| 19 points | 95% | Always wait | 0 points per tick |

At the lower price the favourable blue occurs a quarter of the time and a call there earns 0.6 points on average. At the higher price even that call loses one point on average. **Changing the price leaves the predictive gain of 0.1840 nats intact. It removes the immediate benefit of acting on the distinction.**

### Which histories lead to the same decision?

Applying Brodu’s definition to our chain gives three different ways to group the very same histories.

| Requirement | Distinct classes for the immediate task | How the histories group |
|---|---:|---|
| Exact next-colour probabilities | 3 | $R$, $U$ and $V$ give 50%, 90% and 10% chances of red respectively |
| Optimal decision with a three-point penalty | 2 | Wait in $R$ and $V$ for zero points. Call red in $U$ for 0.6 points on average |
| Optimal decision with a nineteen-point penalty | 1 | Wait in all three for zero points |

Suppose the penalty is three points and I have just decided to wait. Does it matter whether I was in $R$ or $V$? Give me blue next. From $R$ I arrive at $U$ and should call red. From $V$ I stay in $V$ and should wait.

**Two histories can be equivalent for the present decision and still need to be told apart on the next tick.** Squeeze can give the same answer in both cases. What must Retain carry forward so that the next blue gets the right response?

### When is a hand worth keeping?

First vary only the price with the same frozen forecasts. Then let Norm decide which distinctions to keep under a storage budget. Run the price from 3 to 19 and back to 3. Include runs in which it stays at 19. Tell the learner the current price and withhold the future schedule. Can it stop acting on the distinction while protecting it for a possible return? When would it pay to give up the hand?

Keeping an unused hand for free would make that last question too easy. In a separate comparison, charge a fixed rent per tick for the extra hand, even while idle. A rent between zero and 0.15 points makes the distinction worth keeping at the lower price for a learner with accurate forecasts. At the higher price, keeping it must earn its cost through later use. Report the rent and the reward separately.

Compare a gate judged by forecast error with one judged by the [consequences of its choices](../four-beats/decision-credit.md). Check the raw R-rule hand against running frequencies and the [alternative reading of the same hand](what-deserves-a-hand.md#the-right-decision-for-the-wrong-odds). For example, at the interior point of zero expected turn, true odds of $9:1$ become $81:1$ on the raw hand. At price 19 that reading would call on red–blue and lose one point per call on average. The rescaled hand would wait. These are reference readings. At a fixed learning rate the hand keeps moving.

## One matrix at two timescales

Use [Action and Norm](../r-equus-agent/two-timescales.md#three-things-to-keep-apart) on the same table. In the width $2N$, $N$ counts channels. In the agent, A and N stand for Action and Norm.

* **Action supplies movement.** At each tick it reads the current row and, during learning, turns its hand once the next colour arrives. If attention is scarce, spend extra trials on rows where a better choice could save the most points. Even an expensive mistake supplies evidence only for the transition observed.
* **Norm supplies resistance.** Its “mass” is the support a hand has accumulated. On a slower pass it reviews every row, including idle ones. Past success can raise the evidence needed to disturb a row. Discount that support when the job changes. Compare protecting, reopening, splitting and merging under the same memory budget. Count the support and the reviews. Calling Norm a policy for changing the model does not require a second transition matrix.

A later comparison could use [inertial variation, selection and retention (VSR)](../four-equations/inertial-vsr.md) to try several edits to the matrix in parallel. For instance, let candidates vary the margin for keeping a split. In one population a child inherits part of the parent's last change in margin. In the other it inherits the margin alone. Match mutation sizes, fresh proposals, storage and evaluations. Each candidate proposes a change to the same matrix. Only the winning edit persists. Inertia here belongs to the search. A hand's resistance to reopening belongs to its own history. Test these separately, including what happens when the old goal returns.

## What would persuade us?

1. **Check the benchmark.** For example, the stationary probabilities of red–blue–red and red–blue–blue are $9/40$ and $1/40$. Enumerate all eight triples. A first Lean target is to apply [nested records](../r-equus-agent/nested-records.md#nested-records) to the empty record, the current colour and the last two colours. Under a unit loss for a wrong guess the two successive savings are $0$ and $1/5$. For calling red they are $0$ and $3/20$ at price 3, both zero at price 19. These are claims about available information. Learning to construct the record is the experimental question.
2. **Run the bounded test.** Set the streams, seeds, margin, turn rate and trial allowance before running. Use independent stationary streams for proposals, fitting, selection and testing, paired across learners. Allow two colours of history for trials. Count the history bits, row labels, temporary estimates and evaluations as well as the retained hands. Use the earlier proposal with two supplied colour rows as a control. Include a random choice of row to extend, a predictor with all four pairs and the exact three-state predictor. Report extra memory and privileged information separately. Check for needless splits on independent fair and biased draws, and for any gain from older history on the [exact trace](#two-ways-to-lose-sight-of-a-state).
3. **Stop and inspect.** Does a provisional split recover the useful three rows more often than immediate selection, improve fresh forecasts and avoid spurious rows on the controls? Inspect apparent successes of the immediate rule too. Sampling noise can let a neutral first split through. If the learner fails, replay with the correct rows supplied to locate the failure before adding search machinery.
4. **Then change the price.** Use the same frozen forecasts first. Measure points, active and protected hands, false splits and recovery time. At the return to 3, [freeze learning or erase the reserve](../four-equations/discovery.md#what-survived-the-red-interval) in paired copies. In a separate test, insert a long spell of genuinely fair colours as in the [three-response experiment](../four-equations/competition.md). For a rarely needed precaution, report missed responses on the rare occasions as well as average cost.

Leave inherited search motion, competing gates and larger trees for later. The [third paper](../papers/r-rule-bayes/README.md) gives a limit on matching Bayesian evidence by smaller steps. It assumes the question and likelihoods are already available. Here the learner must first construct a useful question. Keep [clipping versus dividing the signal](what-deserves-a-hand.md#when-the-requested-turn-is-out-of-reach) as a separate question about a hand we already have. The binary-tree KL identity and the finite hidden-block return condition remain possible Lean follow-ups.

The experiment concerns a useful model a learner can construct. It makes no claim about a unique underlying world, physical work, quantum mechanics or consciousness.
