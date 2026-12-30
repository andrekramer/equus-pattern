# The Equus Pattern
**Exploring a pattern in agency and learning**

[The initial post](https://andrekramermsc.substack.com/p/the-equus-pattern-538)
[The Heat substack post](https://andrekramermsc.substack.com/p/from-heat-to-agency)

**Sense ($N$) → Lift ($2^N$) → Retain ($2N$) → Squeeze ($N$)**

A narrow encounter can open a large space of possibilities. What should a learner carry forward when it has to act? In this shorthand, $2^N$ evokes the space of possibilities. $2N$ suggests pairs, duals and opposites, potentially including competing values. Their literal dimensions depend on the task and the representation.

## What's here

* [The essay](equus-pattern-post.txt) explores the four strokes, the workspace and the memory carried between observations.
* [The Architect’s Toolkit](tools.txt) compares mathematical operators for expanding, holding and compressing state.
* [The Python prototype](equus-pattern.py) illustrates the loop using complex phase rotation, QR lifting and boundary projection.
* [Two pitch changes](two-pitch-changes.md) introduces the [Lean proofs of the memory bound](lean/README.md) and a [standalone pitch exercise](lean/FirstSteps.lean).
* [How Much Must an Agent Remember to Answer One Yes-or-No Question?](https://aixiv.online/abs/2612.11050) is a one-page paper on aiXiv that states and proves the memory bound. [PDF](papers/agent-memory/agent-memory.pdf) · [Lean proofs](lean/Equus/Dimension.lean)
* [When Must a Neuron Learn Opposites?](https://aixiv.online/abs/2612.11053) shows when a neuron needs opposite weight signs and why a perfect score on a finite test can hide the worst possible loss on a pair of inputs. [PDF](papers/neuron-opposites/neuron-opposites.pdf) · [Lean proofs](lean/Equus/PositiveWeights.lean)

## Experiments and open questions

* [Four Beats](four-beats.md) asks how a listener learns when to come in.
  * [Was that a false alarm?](four-beats/false-alarm.md) After 32 more phrases, both copies of the listener favoured the right rhythm in 255 of 256 pairs and 253 of 256 on a repeat with fresh seeds.
  * [When does responsiveness become a liability?](four-beats/readiness.md) Over 24 tests, acting straight away broke even when 22.2% of surprises lasted, or 24.7% on a repeat. Remembering the costs of the last 48 choices beat both fixed strategies as the odds shifted from 5% to 65% and back to 5%. In the reverse sequence, always acting straight away won.
  * [How far back should the listener look?](four-beats/memory-span.md) When the chance of a lasting change first rose from 5% to 65%, the listener favoured a shorter history, then looked further back as conditions settled. When 65% returned, it briefly favoured its entire history. The last 144 choices predicted costs best, while always using the last 48 led to the fewest mistakes overall.
  * [Which history helps the listener choose?](four-beats/decision-credit.md) After repeated practice, scoring decisions usually led the listener to use the last 48 choices. Scoring forecasts always led it to use 144. Judging decisions saved about 0.8 mistakes per 1,000 unseen beats. When the listener had only the last 48 outcomes to judge by during play, scoring forecasts worked better.
* [Four Equations](four-equations/README.md) asks how much it costs a learner to be slow to change its mind.
  * [What should a learner leave alone?](four-equations/assessment.md) The equivalence proofs trace excess cost to individual decisions. The experiments ask when a learner should keep an unused response in reserve.
  * [What does it cost to forget one bit?](four-equations/forgetting-one-bit.md) When a fair cue swaps the odds, forgetting it costs at least $-\log(2g(p))$ nats, where $g(p)=\sqrt{p(1-p)}$ is the R-rule gain. [Lean proof](lean/Equus/ForgettingBit.lean)
  * [R-rule geometry](four-equations/bayesian-evidence.md#what-geometry-gives-us) shows that the same gain measures how fast the forecast changes per unit of Fisher–Rao distance. [Lean proof](lean/Equus/RRuleGeometry.lean)
  * [What evidence should turn the hand?](four-equations/bayesian-evidence.md) A signal of minus half the log likelihood ratio makes the R-rule agree with Bayes to first order whenever the target angle can encode it. [Lean proof](lean/Equus/BayesianEvidence.lean)
  * [How fast do smaller turns approach Bayes?](four-equations/bayesian-evidence.md#how-fast-do-smaller-turns-approach-bayes) Splitting one observation across $n$ equal turns gives an error bound proportional to $1/n$ when every target fits. [Lean proof](lean/Equus/BayesianConvergence.lean)
  * [Can two red hands find and keep a blue one?](four-equations/discovery.md) With two trials per tick, the reserve learned to favour blue within 12 ticks in 94.25% of cases. After 12 ticks of red, 87.37% of protected reserves favoured blue, compared with 1.71% of unprotected reserves.
  * [Can both hands learn their roles?](four-equations/roles.md) Both hands started at even odds. After 12 ticks of blue and 12 of red, 98.81% of pairs favoured opposite colours. With learning frozen, 94.72% of pairs favoured the right colour at the end of both a blue and a red continuation.
  * [What happens when three responses compete for two places?](four-equations/competition.md) Of the pairs that stored both colours after blue then red, 93.26% still held both after 12 more ticks of red. After 12 ticks of even odds, only 0.21% did. The active hand usually gave up its colour.
  * [What does one transition cost?](four-equations/gibbs.md) For any finite set of outcomes, the Gibbs variational identity gives the excess cost as the KL divergence from the chosen distribution to the optimal one. With negative log likelihood as the terminal cost, the optimum is the Bayesian posterior. [Lean proof](lean/Equus/Gibbs.lean)
  * [What does changing the first draw cost?](four-equations/two-draw-urn.md) The flash tells us only about the second ball. The optimal policy leaves the first draw at 80% red and makes the second fair. Making the first draw fair too costs an extra $\log(5/4)\approx 0.2231$ nats. [Lean proof](lean/Equus/TwoDrawUrn.lean)
  * [How much of the walk must the controller remember?](four-equations/finite-horizon.md) In this finite-state model, the current state and the number of steps left suffice to generate the optimal path distribution. For every finite horizon, matrix propagation, free energy, variational inference and KL control give the same value. [Lean proof](lean/Equus/FourEquations.lean)
  * [Which boost gives the optimal transition?](r-equus-agent/extended-geometry.md#the-four-equations-supply-a-boost) On two states, multiply the passive odds by the ratio of the two backward weights. This gives the Doob transition and attains the minimum cost at every finite horizon for strictly positive passive transitions. [Lean proof](lean/Equus/BoostControl.lean)
  * [What does the price curve tell us about prediction loss?](four-equations/shared-bit.md#the-connection-to-the-r-rule) In the shared-bit example, the price curvature is twelve times the squared R-rule gain. The gap above the tangent is three times the excess log loss, measured by KL divergence from the true distribution to the forecast. [Lean proof](lean/Equus/PriceCurvature.lean)
* [R-Equus agent](r-equus-agent/README.md) asks when a learner should change the way it learns.
  * [When should a hand reopen?](r-equus-agent/one-hand.md) We gave every learner the same first blue cue from a 99% red start. The gate reopened the R-rule hand after three blues in a row. At equal false-alarm risk, sustained recovery took 2.75 decisions on average against 2.97 for the fastest mixture of fixed rules. A lasting change cost the gate 12.77 nats against 11.30 for the cheapest mixture.
  * [Can Norm leave a good half alone?](r-equus-agent/one-hand.md#can-norm-leave-a-good-half-alone) When even odds were right, the same gate left the hand at half for all 12 decisions in only 466 of 4,096 fair sequences (11.38%).
  * [Can Norm learn when to reopen?](r-equus-agent/learn-norm.md) With one noisy pass or miss after each decision, all 64 winning rules required fewer cues after a miss. They kept a correct half for all 12 decisions in 70.32% of runs, compared with 43.15% for rules using the colours alone. When blue was needed, the average wait for sustained recovery fell from 4.52 decisions to 3.51.
  * [Three blues in both worlds](r-equus-agent/learn-norm.md#three-blues-in-both-worlds) Given the same three blue cues, Norm left half in 9.68% of cases when half was right and 59.38% when blue was needed. On this test, 63 of 64 winners achieved the [largest gap possible with two reports](r-equus-agent/learn-norm.md#how-much-could-two-reports-tell-us).
  * [What does it cost Norm to forget one report?](r-equus-agent/feedback-price.md) The hand starts at half and sees two blues. If only the second decision counts, reopening is cheaper either way. Through decision 12, holding after a pass and reopening after a miss saves 0.5123 nats on average over the best choice without the report. The 64 learned rules saved 0.5031 nats. [Lean proof](lean/Equus/GatePrice.lean)
  * [What does the extra dimension remember?](r-equus-agent/extended-geometry.md) Two hands can give red even odds with different amounts of support $s$. Counting one more red moves the less experienced hand further. A [Bayesian boost](lean/Equus/CliffordBoost.lean) gives both the same posterior and preserves each hand’s invariant length $\mu=2s\,g(p)$. [Lean proof](lean/Equus/ExtendedGeometry.lean)

