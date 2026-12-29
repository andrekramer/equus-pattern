# Building a Markov model from duals

*Future work for [R-Equus](README.md), after the one-hand R-rule tests and [Monty Hall](what-deserves-a-hand.md). The numbers below are analytical benchmarks for a proposed experiment.*

**Can a learner discover what counts as a state of its world?**

In the first experiments a hand already has a question. We ask when to let it turn, protect it or reopen it. In Monty Hall the learner can try a few simple comparisons. Does this door bear the mark I touched earlier? Does it occupy the same position?

Now suppose I see blue. Does it matter how I got here? If it does, one blue may deserve two hands. If my goal changes, I might want to treat them as one again.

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

Here $M$ counts workspace coordinates. A trace onto $s$ states gives an $s\times s$ transition matrix. The $s$ weights describe activity on those states. Count any matrix entries, paired tendencies, rules and records that survive the step against retained memory. Pairing the weights and reading out differences are choices we make in the loop. The trace theorem alone fixes neither the widths nor the readout.

## Two ways to lose sight of a state

In [*Traces of Consciousness*](https://www.preprints.org/manuscript/202410.1305), Hoffman, Prakash and Chattopadhyay consider what an observer sees on successive visits to a subset $S$ of states. The [Trace Institute’s account of Recursive Trace Logic](https://traceinstitute.org/research/) also considers policies for changing the observer’s window.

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

Compare a gate judged by forecast error with one judged by the [consequences of its choices](../four-beats/decision-credit.md). Check the raw R-rule hand against running frequencies and the [alternative reading of the same hand](what-deserves-a-hand.md#the-right-decision-for-the-wrong-odds). Overconfidence can now push a forecast across the 95% threshold and cost points.

## How a state could earn a hand

Start with one hand per colour forecasting red next. Give the learner access to the previous colour at a stated memory cost. Let it try the same comparison on **either** colour. With room for one extra persistent hand, does it spend it on blue? We supply the candidate comparison. Discovering what else to compare is a later question.

With the split in place, the next colour tells us which row to use next. Red always leads to $R$. Blue from $R$ leads to $U$, and blue from either blue state leads to $V$. The three hands estimate the red probabilities. The complementary probabilities fill the other possible entry in each row. This is how three binary questions can build the working matrix above.

* **Variation.** Norm can try dividing a row when a feature of the past repeatedly predicts its errors. Start a fresh hand at half, where the R-rule gain is greatest. Even odds alone give no reason to split.
* **Selection.** Action updates the hands on the observed branch. Norm compares the pooled and divided rows on subsequent observations, with a margin fixed before the run. Score forecast quality and payoff separately.
* **Retention.** Protect, merge or reopen a distinction as its usefulness changes. A firm output can leave the underlying estimate free to move. Writing exact certainty into the hand makes the [original gain vanish](../four-equations/escape.md#what-changed). Assigning zero probability to an event that occurs gives infinite log loss.

Creating a state divides the histories that select a row. A second use of duals is to divide the possible destinations **within** a row. A full binary tree for $K$ destinations has $K-1$ hands, each with $p=\cos^2\theta$ and gain $g(p)=\sqrt{p(1-p)}$. Learning along one branch limits the work per observation. A full tree in every row still takes $K(K-1)$ hands. Sparsity has to come from restricting, sharing or pruning branches.

The [continuous Bayesian update](what-deserves-a-hand.md#how-could-a-learner-manage-its-hands) $\dot p=g(p)^2\ell$ has the two-type replicator form for a fixed log likelihood ratio $\ell$. It adjusts the weights of alternatives already present. Norm has the separate job of trying a new distinction and deciding whether to keep it.

For true and forecast rows $P$ and $F$ on the same tree, let $P(v)$ be the probability of reaching split $v$ and $q_v,s_v$ the respective conditional probabilities of going left. With forecast support wherever $P$ is positive, the KL chain rule gives

$$
D_{\rm KL}(P\Vert F)
=\sum_{v:\,P(v)>0}P(v)\,
D_{\rm KL}\!\left(\mathrm{Bern}(q_v)\Vert\mathrm{Bern}(s_v)\right).
$$

This prices prediction errors within a row. The [finite control result](../four-equations/finite-horizon.md#where-an-approximation-pays) weights decisions along a path under its own assumptions. Keep forecast loss in nats, reward in points and resource counts separate.

## What would persuade us?

1. **Start small.** Complete the [one-hand gate](README.md#first-experiment), the different meanings of half and the [Monty Hall comparison](what-deserves-a-hand.md#the-proposed-monty-hall-experiment) before building a space of states.
2. **Test the three-state chain.** Compare the growing learner with a fixed two-row R-rule learner, a predictor keyed to the last two observations and a [variable-length context tree](https://onlinelibrary.wiley.com/doi/10.1111/rssb.12511). Match observations, storage and intervention budgets. Count the work of testing discarded splits. Report the exact three-state predictor separately. Check forecasts and choices on fresh sequences with learning frozen. Look for unnecessary splits on red, on the exact trace and on independent fair colours.
3. **Change the price.** Measure points, active and protected hands, false splits and recovery time. At the return to 3, [freeze learning or erase the reserve](../four-equations/discovery.md#what-survived-the-red-interval) in paired copies. Check which response was available and which one was used. In a separate test, insert a long spell of genuinely fair colours as in the [three-response experiment](../four-equations/competition.md). For a rarely needed precaution, report missed responses on the rare occasions as well as average cost.
4. **Only then add complexity.** Test alternative tree shapes and unfamiliar changes. When a [Bayesian signal falls outside the available range](what-deserves-a-hand.md#when-the-requested-turn-is-out-of-reach) $-2\sqrt p\leq\ell\leq2\sqrt{1-p}$, compare clipping with subdividing the signal. Compare one gate with several under the same total budget. A slower loop could eventually treat stable groups of states as units of its own.

The growing model has to earn its cost against simpler estimators. Frequent splitting on noise, irreversible commitments or no gain at matched resources would count against it. Possible Lean follow-ups are the binary-tree KL identity and the finite hidden-block return condition.

The experiment concerns a useful model a learner can construct. It makes no claim about a unique underlying world, physical work, quantum mechanics or consciousness.
