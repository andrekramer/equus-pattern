# Can a population find the turns?

This is a numerical experiment on the [four-beat duet](../four-beats.md). Each episode starts from rest. Four real gestures arrive, then four silent beats. The team emits a signed reply on each silent beat. It gets no intervening information about the partner or its own success. This is the fixed-order part of the WIP. The learner knows the bar boundaries, rotation family, equal input and output weights and entry convention. Only the turns and retention factors are unknown.

## Two separate training signals

* **Payoff.** A positive cue is a nod. The partner leaves a gap on the corresponding reply beat. Enter if the common output is negative, otherwise wait. Entering scores +1 in a gap and −1 over the partner. Waiting scores zero. Selection sees only total payoff over the batch. This is equivalent to ranking by the number of correct choices on a shared batch. The [unit-reference belief](../four-beats.md#why-the-listener-needs-a-reference) exceeds half exactly when the reply is negative.
* **Echo.** Instead give one scalar score equal to minus the mean squared error against the sign-reversed phrase. This supplies information about magnitude that the first score lacks. It still supplies no angles.

## What evolves

One team of $n$ rotors carries $2n$ real state values. At each beat update each complex state by $z_j \gets \rho_j e^{i\theta_j} z_j + x$ and read the mean real part. Start with independent uniform turns over the full circle and independent retentions from zero to one. Keep the two-rotor construction and also try eight rotors. The members only interact through the common score. Both sizes have fixed membership.

1. Evaluate 24 teams on the same 32 fresh phrases in each of 96 generations. Retain the best six teams and their velocities unchanged, re-evaluating them alongside their offspring. Break ties in favour of earlier slots.
2. Assign 16 offspring cyclically to the six parents in rank order. Start with independent standard normal velocity components. For each offspring let $v' = \beta v + \sqrt{1-\beta^2}\,\epsilon$ with fresh standard normal noise and $\beta=0.7$. Add this velocity times a step size to the parent. The initial scales are 0.6 radians and 0.2 retention units. Multiply both by a common factor decreasing geometrically from 1 to 0.001 over 95 updates. Wrap angles and clip retention to the unit interval.
3. Introduce two fresh random teams each generation. Select the final leader by the last training batch alone. The retained search velocity operates across generations. The rotation and retention within a phrase are a separate form of persistence.

The budget per arm and seed is 3,072 shared training phrases, 2,304 team evaluations or 73,728 candidate-phrase scores including re-evaluations. The simulator plays the four basis phrases once per candidate and combines the responses linearly to score the batch. This is equivalent to advancing each candidate over every phrase. The learner never receives the response matrix. The number of evaluations is matched. Arithmetic costs vary by architecture.

## Comparisons

* **Plain VSR** sets $\beta=0$, retaining selection, parents, new arrivals and the mutation schedule. **Random search** retains the top six and samples all 18 challengers afresh. Each starts with the same initial pool as its inertial counterpart.
* **Solo selection** ranks the two members separately by their own output and averages the two winning replies at test time. It uses the same number of rotor evaluations and two separate scores per team.
* **One rotor** also describes identical copies with tied parameters. **Eight rotors** have four times as many state values as two.
* A **four-tap delay line** shifts on every beat and learns the four coefficients for the previous four inputs. A **linear recurrent model** learns a full four-by-four matrix with input and output on the first coordinate. Both have four state values. Their coefficients start uniform in $[-1,1]$, are clipped there and use an initial step size of 0.2. Both use inertial selection.
* At evaluation only, exchange the two tendencies at the bar line (cyclically shift for larger teams), erase them, or freeze the state for all reply beats. These interventions keep the positions fixed at the bar line. The exchange test uses the actual signed rotation coordinates, before any folding for reporting.

## Evaluation

Development seeds 0–3 were used to check the implementation and motivated introducing fresh teams to counter early loss of diversity. Freeze the settings above for seeds 1000–1063. Each seed uses separate random streams for examples, mutations and evaluation. The training sign patterns have an even number of winks. Evaluation uses all eight unseen odd patterns with 256 independent strength draws each. All strengths are uniform in $(0,1]$. Neither a test pattern nor its global sign reversal is in training. Also check all 16 unit-strength patterns as a separate diagnostic that includes training patterns.

* **Choice pass** requires at least 99% correct on 8,192 held-out beats and all 64 unit-strength decisions correct.
* **Echo pass** requires at most 0.01 absolute error on every reply beat throughout the box $[-1,1]^4$. For row input $x$ and response $xM$, the error is $x(M+I)$. Its worst absolute coordinate is the largest absolute column sum of $M+I$, attained by choosing the signs to match that column. Computation uses floating point.
* Evaluate saved leaders at generations 1, 8, 24, 48 and 96 after learning. Generation one already selects among 24 random teams. Report all seeds, including failures. Fold angles to unsigned degrees and sort only for inspection. Changing any one turn's sign conjugates that rotor and leaves the ordinary real reply unchanged.

The hidden order change, learned coupling between rotors and continuous play without resets are separate questions.
