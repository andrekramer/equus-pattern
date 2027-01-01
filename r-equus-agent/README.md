# R-Equus agent

**Can a learner discover when to change the way it learns in order to preserve what it is trying to achieve?**

The [starting idea](r-equus-loop-agent.txt) is that intelligence solves problems by other means and agency achieves goals by other means. In the [first experiment](one-hand.md) we supplied the goal and a rule for deciding when to change how the learner pursues it.

## Where to pick this up

**Can Norm make a new distinction before it knows what the distinction is worth?** In [Monty Hall](monty-hall.md) we supplied four possible comparisons. In the [next experiment](../markov-matrices-mc/README.md) we supply a stream of colours and one way to extend a history. Norm starts with one hand. Can it build the three useful rows of a Markov model?

There is a catch. In the proposed chain, today's colour alone gives a 50% chance of red next. Keeping that apparently useless distinction lets the learner ask how it arrived at blue. The answer changes that chance to 90% or 10%. Compare a rule that demands an immediate gain with one that lets a new question survive one more trial. These are [predictions to test](../markov-matrices-mc/markov-sconstruction.md#what-would-persuade-us).

## What we learnt from one hand

[When is half the right answer?](assessment.md) The single-hand Norm assessment compares what memory could save with what the learner actually saved. It takes the same question to Monty Hall. What would it cost to forget the first door touched?

The [Four Equations assessment](../four-equations/assessment.md) gives us a way to measure the cost of a decision. The [first gate](one-hand.md#can-norm-leave-a-good-half-alone) kept a correct half undisturbed for 12 decisions only **11.38%** of the time. [Learning when to reopen](learn-norm.md) raised that to **43.15%** using the colours alone and **70.32%** when Norm could also remember the last result.

The [three-response experiment](../four-equations/competition.md) gives us a puzzle. The same red probability $p=1/2$ could mean three things.

* **Fresh.** We've just opened a question and have little evidence.
* **Deadlocked.** We've been trying for some time and still miss the goal.
* **Successful.** The job calls for even odds and we're delivering them.

What is the least history of actions and outcomes that would let us tell these apart?

## What deserves a hand?

There is a fourth possibility. One hand may be averaging over two situations that call for different actions. If we try two choices equally often, one can win a third of the time and the other two thirds while the hand settles at 50%.

[When does the first door deserve a hand?](monty-hall.md) In the [two-host test](monty-hall-protocol.md), Norm selected the first mark in all 64 runs when the host had to reveal a goat. It kept one pooled forecast in all 64 runs when the host opened an unchosen door at random and happened to reveal a goat. [Lean proves](../lean/Equus/MontyHall.lean) that remembering the first touch is worth one extra win in six rounds in the first game and nothing in the second.

With the first mark available, the R-rule ranked the doors correctly in every informed-host run. Judging the comparison by its raw forecasts kept it in only 27 runs. [Reading the same angles on a different scale](monty-hall.md#a-good-question-can-lose-its-hand) kept it in 63 and raised wins from 56.91% to 66.30%. The [original proposal](../markov-matrices-mc/what-deserves-a-hand.md) also asks whose choice it was. The two-host test stops short of that question.

## Plan of attack

1. **Establish the benchmark.** The [finite control proof](../four-equations/finite-horizon.md) gives the optimal cost and measures what a candidate policy pays above it.
2. **Build the smallest Action and Norm loop.** Action (A) updates a binary hand on each cue using the [R-rule gain](../four-equations/bayesian-evidence.md#what-geometry-gives-us) $g(p)=\sqrt{p(1-p)}$. Norm (N) reviews progress less often. It can leave learning alone, protect a response against drift, commit to a settled answer or reopen a question at even odds. Start with explicit rules so we can trace each decision.
3. **Test whether Norm earns its keep.** Compare the gate with a flat R-rule learner, a softened gain and a running average. Give each the same observations and memory allowance. Count the gate's history and charge for its interventions. Once we understand the hand-written rule, try [variation, selection and retention](../four-equations/README.md#can-vsr-select-its-own-rules) to learn when to intervene.
4. **Distribute the decision.** Compare one gate with a few gates that cooperate or compete under the same total budget. Can they reopen just the failing part of a response while preserving what still works?

## First experiment

[When should a hand reopen?](one-hand.md) We gave two copies of the [same learner](../four-equations/escape.md) one blue surprise. In one world red continued. In the other blue lasted. Norm held the hand still until three contrary cues in a row, then reopened it at half. This let Action recover even from exact certainty.

* From 99% red, at **1.714% false alarms** given the first blue, the gate took **2.75 decisions** to reach sustained recovery. The fastest mixture of fixed rules took 2.97. The cheapest mixture on a switch spent **11.30 nats** against the gate’s **12.77**.
* In a [second comparison](one-hand.md#what-if-steady-mistakes-are-expensive) we held the cost of mistakes while red continued equal. The gate then recovered sooner and paid less on a switch.
* The [protocol](one-hand-protocol.md) gave Norm a short memory of objections. The next experiment let it learn how many objections to require.

## Can Norm learn when to reopen?

[Give Norm one noisy pass or miss after each decision.](learn-norm.md) In all 64 searches the winning rule required fewer cues after a miss. When the hand needed to leave half and favour blue, sustained recovery took **3.51 decisions** on average, against **4.52** for rules trained on the colours alone.

* [Three blues in both worlds](learn-norm.md#three-blues-in-both-worlds) made the hand leave half in **9.68%** of cases when half was right and **59.38%** when blue was needed. Replacing the reports with random bits erased that difference.
* The [selection experiment](learn-norm-protocol.md) supplied the performance measure. The learner discovered how to use it across generations. Can it learn which consequences deserve attention in the first place?

## What does forgetting one report cost?

[Two blues and one report](feedback-price.md) give Norm a choice. If we score just the second decision, reopening is cheaper after either a pass or a miss. Count the consequences through tick 12 and it pays to hold after a pass and reopen after a miss. Here forgetting the report costs **0.5123 nats** on average. The 64 learned rules saved **0.5031 nats**.

[Lean proves](../lean/Equus/GatePrice.lean) when erasing a report is costly and connects the sum of the hand’s charges to the [Four Equations](feedback-price.md#where-the-four-equations-enter).

## Can a hand grow more confident at half?

[From Clifford algebra to adaptive gating](two-timescales.md) follows the same 64 winners for longer. They kept a correct half throughout 12 decisions in **70.32%** of runs and throughout 60 in **14.50%**. Could remembering earlier successes help them hold steady without slowing recovery when the job changes?

In the [four-way experiment](four-way.md), the retrained gate held half for all 60 fair decisions in **15.21%** of runs. A clock raised that to **26.13%** and a balance of earlier passes and misses to **39.65%**. When blue took over, the balance lengthened the mean wait for sustained recovery from **1.18 to 2.60 decisions**. The slowdown persisted on histories where both gates had kept half.

[Can Norm learn when to discount its own confidence?](discount.md) When three quarters of practice runs changed jobs, 49 of 64 gates with one learned limit cleared old positive credit on every report. With steady jobs only 2 did. Separate limits after a pass and a miss gave no clear advantage over one learned limit. Quicker recovery came at the expense of holding a successful half.

[Can the same Norm change its mind twice?](lifetime.md) Comparing the last 48 jobs, Norm kept less credit when changes became frequent and more when they subsided. Both movements occurred within **48.11%** of lives, against **31.29%** when we shuffled the same jobs. The timing saved 0.043 nats per job over placing the same choices at random, but the learner still spent 0.120 more than its best fixed cap.

[Which discount deserves credit?](lifetime-credit.md) The caps made different decisions in **28.16%** of jobs. Sharing each report among caps still following the same path helped Norm adjust in both directions in **61.38%** of fresh lives, up from **49.26%** for the previous learner on the same jobs. It saved 0.049 nats per job but still paid 0.072 more than its best fixed cap.

[Lean proves](lifetime-credit.md#what-lean-proves) that the expected difference in credit scores equals the difference in complete miss totals. Norm needs only the path it followed. Under shared credit, another cap can represent an untried one if it follows the same path throughout.

[Can Norm learn when to doubt its own judgement?](adaptive-confidence.md) In long spells of steady or frequent change, Norm saved **0.0352 nats per job** against the best fixed cap for each hand. Practice taught it which cap suited its recent miss rate. Learning when to trust the last 12 jobs over the last 48 accounted for 0.0016 of that saving compared with always using 12. Shuffling the jobs or using the balanced change law reversed the advantage over the best fixed cap.

[What the extra dimension remembers](extended-geometry.md) gives the Lean proofs. Discounting old support leaves the hand at the same probability and gives the next count more influence. A Bayesian boost preserves the invariant length. For two states the [Four Equations](extended-geometry.md#the-four-equations-supply-a-boost) tell us exactly which boost attains the optimal cost at each step.

## What is an earlier report worth?

[The nested records proof](nested-records.md) keeps the latest report in view. Earlier feedback is worth remembering exactly when two richer records look the same to the old gate but make opposite actions strictly cheaper on average. Once Norm knows its age, the discounted total adds nothing. After two holds, one comparison on the exact balance recovers the earlier report.

## From differences to a space of states

[Building a Markov model from duals](../markov-matrices-mc/markov-sconstruction.md) connects the [four strokes of the Equus loop](../enriched-four-strokes.md#one-possible-update) with a growing matrix. [Action and Norm](../markov-matrices-mc/markov-sconstruction.md#one-matrix-at-two-timescales) can work at different speeds on the same rows. A later comparison could test whether inheriting the direction of a successful change helps Norm search.

In the proposed [three-state experiment](../markov-matrices-mc/markov-sconstruction.md#three-states-two-colours), blue after red and blue after blue look identical. Should the learner give them separate hands? [Change the goal and keep the world the same](../markov-matrices-mc/markov-sconstruction.md#change-the-goal-and-keep-the-world-the-same) to see whether it acts on that distinction, protects it for later or lets it go.

## When is it worth acting to find out?

Give [Alice the option to nod](../four-beats.md#what-if-alice-can-nod-back). Waiting tells her nothing about Bob's first gesture. A nod reveals it. In the [one-decision problem](../four-equations/forgetting-one-bit.md#back-to-four-beats) with equally likely gestures, [Lean verifies](../lean/Equus/FourBeatsCost.lean) that the missing bit costs $\tfrac12\log 2$ nats.

Now charge Alice for nodding. If the reply arrives before she chooses and the target stays fixed, the break-even price is about **0.347 nats**. Vary the price on either side of that threshold. Can the agent learn when to ask?
