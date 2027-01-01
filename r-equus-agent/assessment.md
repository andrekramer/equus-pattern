# When is half the right answer?

*An assessment of the single-hand [R-Equus agent](README.md) experiments and proofs in [Equus](../README.md)*

Our learner gives red and blue equal chances. The sensor says blue, blue, blue. Should we move?

In one job we should give blue a 99% chance. In another we were doing perfectly well at half. Give two copies of the learner those same three cues and neither can tell from the colours which job it has. There is one more question each can ask.

**How did we do while we were waiting?**

With a noisy report after each decision, [Norm](learn-norm.md#three-blues-in-both-worlds) let the hand leave half by the third blue **59.38%** of the time when blue was needed and **9.68%** when half was right. Only two reports could have reached it in time. Replacing them with random bits erased the difference.

The [Four Equations assessment](../four-equations/assessment.md) ended by asking how to tell a fresh half from a deadlock or a success. Norm learnt to protect a successful half. That slowed recovery when the job changed. In the end, it learnt when to give its own record of success less weight. **Whether that paid depended on how long conditions lasted.**

## Who decides whether to move?

A *hand* gives one answer, the probability $k$ of red. *Action* turns it on a cue using the [R-rule](../four-equations/README.md#the-geometry-of-the-r-rule). Its gain $\sqrt{k(1-k)}$ is greatest at half and vanishes at certainty. So the hand is most ready to move where it might already be doing the job perfectly. At certainty it can be wrong forever.

*Norm* can hold the hand still or reopen it at half and let Action turn once on the current cue. Our [first Norm](one-hand.md) waited for three consecutive objections to a settled answer. We started every learner at 99% red and gave it one blue cue. We matched the risk of a false alarm at 1.714%, counting any decision favouring blue while red continued. When blue took over, Norm waited 2.75 decisions for a sustained blue majority. The fastest mixture of fixed rules we tested took 2.97. Yet Norm spent 12.77 nats against 11.30 for the cheapest mixture. Two decisions at 99% red when blue is right already cost 9.01 nats.

We charge $D_{\rm KL}(k\Vert q)$ nats for each decision, comparing the hand’s red probability with the hidden target $q$. In the [learning experiments](learn-norm-protocol.md#one-new-observation-after-acting) we gave Norm a pass or a miss on the answer it actually issued. We made the chance of a miss increase linearly with that cost. At half it was 5% if half was right and 36.55% if either colour should dominate. A miss gives no direction for the turn.

We let Norm learn how many like cues to require at half and how many contrary cues at a settled colour. Across 64 independent searches, every winning rule required fewer objections after a miss. On fresh fair jobs the winners kept half throughout twelve decisions **70.32%** of the time, against **43.15%** for rules trained on the colours alone. Selection favoured fewer misses across generations. The winning thresholds stayed fixed during a job.

## The same report has two prices

The hand held at half on the first blue. At the second blue we can hold again or reopen and give red about 17.5%. In the [replay](feedback-price.md#one-decision-we-can-change) we try both. From the third cue onwards let each copy resume the same learned rule, with the state it has reached and fresh reports on its own decisions.

| What we charge | Best after a pass | Best after a miss | Cost of erasing the first report |
|---|---|---|---:|
| Second decision alone | Reopen | Reopen | 0 |
| Second through twelfth | Hold | Reopen | 0.5123 nats |

Why wait after a pass? Three quarters of jobs starting at half really call for half. Even after two blues, the chance that half is right is 73.25% with a pass and just 20.01% with a miss. Reopening on a fair job lets later cues move a good hand about. The immediate disturbance costs 0.2291 nats. Its consequences through the twelfth decision cost an extra 3.1160 nats on average.

![At the second blue the first report becomes valuable for all 64 rules by a scoring horizon of eight decisions. The learned saving approaches the available saving by decision twelve.](feedback-price.svg)

The [finite calculation](feedback-price.md) finds the cheapest choice separately for each of the 64 rules before averaging. Through decision twelve, a learner without the report does best to hold at the second blue. The learned rules saved **0.5031** of the available **0.5123 nats**. These prices apply at this particular encounter. Even the zero depends on the actions available. Let Action issue [any probability](feedback-price.md#what-if-action-could-issue-any-probability) and the report is worth 0.03885 nats immediately.

### What we can prove

Let $H$ and $R$ be the expected costs of holding and reopening given the report, including the consequences we have agreed to count. [Lean 4 proves](../lean/Equus/GatePrice.lean) that the most the report can save is

$$
V=\min(\mathbb E H,\mathbb E R)-\mathbb E\min(H,R)
=\tfrac12\left(\mathbb E\lvert H-R\rvert-\lvert\mathbb E(H-R)\rvert\right).
$$

The [nested records theorem](nested-records.md#nested-records) lets us keep what we already know and ask what one more field adds. **The best achievable cost falls exactly when two possible readings of the richer record look the same in the shorter one and make opposite actions strictly cheaper.** For this choice a single bit saying which action wins would suffice. Finding that bit may take the whole history.

[The Four Equations](feedback-price.md#where-the-four-equations-enter) give the charge a second interpretation. Fix a target and the probabilities a hand issued on a replay. Imagine making independent scoring draws with those probabilities. The sum of the charges equals the KL divergence of that path law from the optimum and hence the excess control cost. These imaginary draws never reach the hand. The cues and reports that produced the replay have their own law.

## What should confidence remember?

Two records of red and blue counts, $(1,1)$ and $(100,100)$, both give half. Count another red and they move to $2/3$ and $101/201$. Give them instead the same likelihood ratio of two for red and **both move to $2/3$**.

The [extended geometry](extended-geometry.md) explains why. For supports $\alpha,\beta$ with positive total $s$ and red share $p$, the invariant length is $\mu=2\sqrt{\alpha\beta}=2s\sqrt{p(1-p)}$. Discounting both supports leaves $p$ alone and gives the next count more influence. A Bayesian boost multiplies the supports by reciprocal factors, preserving $\mu$. In the two-state [control proof](../lean/Equus/BoostControl.lean) the ratio of the two continuation weights supplies exactly the odds multiplier for the optimal transition.

The [two-timescales proposal](two-timescales.md) asks what happens if we count passes and misses while holding a response. Starting empty with one report per hold and a fixed discount, total support is just a clock. Compare *pass, pass* with *miss, pass*. Age and latest report agree. The balances differ. In the [four-way test](four-way-protocol.md), a three-bit counter added one for a pass and subtracted one for a miss after discounting and rounding the old balance. We tried two ways to remember cues, a consecutive run and a running score that gives recent cues more weight. Each gate also kept the latest report.

| [Four-way experiment](four-way.md) | Held half for 60 fair decisions | Wait if blue took over |
|---|---:|---:|
| Consecutive cues and latest report | 15.21% | 1.18 decisions |
| Same with balance | 39.65% | 2.60 decisions |
| Cue momentum and latest report | 20.56% | 1.63 decisions |
| Same with balance | 40.48% | 2.63 decisions |

A hand that had already wandered towards blue could look quick. On the 8,457 identical histories where both consecutive-cue gates had held half throughout, the extra wait remained. It rose from 3.24 to 4.54 decisions.

## Which decisions deserve credit?

We let Norm cap the earlier positive balance at 0, 1 or 2 after a hold, before counting the latest report. A lower cap discounts earlier success more heavily. In [steady practice](discount.md), 2 of 64 winners chose zero. When three quarters of the jobs changed target once, 49 chose zero. We found no clear advantage for separate caps after a pass and a miss.

Could the *same* Norm adjust as the world changed? We gave it three spells of 128 jobs each, quiet then changeable then quiet, or the reverse. In quiet spells each job kept its target. In changeable spells each had a 75% chance of one hidden swap. Norm chose a cap at the start of each twelve-decision job, before seeing the new hand. Nobody told it when the spells changed.

The [first lifetime learner](lifetime.md) compared misses over the last 48 jobs. Its discount moved both ways more often than on shuffled jobs. It still spent 0.120 nats per job more than the best fixed cap for each hand.

Look at [two misses on one job](lifetime-credit.md#two-misses-in-one-job). Norm chose cap 2. On the first decision all three caps would have held. How could that miss tell us whether 2 was a bad choice? On the sixth, cap 0 would have reopened. Caps 1 and 2 still agreed and shared the miss. We never saw what reopening would have earned.

Borrowing an idea from [Four Beats](../four-beats/decision-credit-protocol.md), Norm follows each alternative until its first different decision. Score a miss as 1 and a pass as 0. Subtract a baseline of $1/12$ and divide by the total probability of drawing any of the surviving caps. Each survivor gets that score. The others get zero. When everyone agrees the charge cancels in every comparison.

Fix the job, cues and random draws so that identical decisions on the same history give identical reports. Draw one cap for the whole job. If each path being compared has a positive chance of being followed, [Lean proves](lifetime-credit.md#what-lean-proves)

$$
\mathbb E[S_i-S_j]=M_i-M_j,
$$

where $S_i$ is cap $i$’s score from the one observed path and $M_i$ is the number of misses it would have received playing the whole job. Even an untried cap can be represented by another that agrees throughout. The proof averages over the cap draw. A single estimate can be very noisy. Averaging over the report draws as well makes the expected difference in misses proportional to the expected difference in KL costs, by the feedback rule we supplied.

On fresh lives the caps differed on at least one decision in only **28.16%** of jobs. Sharing credit saved 0.049 nats per job against the earlier learner on those same lives. The best fixed cap still cost 0.072 less.

## Did learning to doubt pay?

We changed the question. *When my recent jobs have gone this well, which cap usually works?* In [extra practice](adaptive-confidence-protocol.md) each hand tried caps at random and used shared credit to learn which cap to recommend for low, middle and high miss rates. In 52 of 64 hands a high rate called for a stronger discount than a low one.

Norm looked up the miss rate over the last 48 jobs and over the last 12 in the same table. When they disagreed, Norm initially backed the longer record. At the start of each life it set six scores to zero, one for each ordered pair of different readings. Each time that dispute arose, it added the short recommendation’s charge less the long one’s. A negative score favoured the shorter memory next time.

On [jobs 25 and 26 of one life](adaptive-confidence.md#the-first-change-of-mind), the long record recommended 0 both times and the short one recommended 1 both times. On job 25, cap 0 went its own way for seven decisions and earned one miss. That tipped the scores. Norm changed which advice it trusted. The world was still quiet.

| [Consecutive cues](adaptive-confidence.md#did-it-pay-over-a-life) on 8,192 fresh lives | Nats per job |
|---|---:|
| Separately trained fixed gate | 3.61493 |
| Best fixed cap per hand in hindsight | 3.61464 |
| Always back 48 jobs | 3.58354 |
| Always back 12 jobs | 3.58109 |
| Learn when to back 12 jobs | **3.57946** |

Most of the gain was already there with the practice table and a single window. The live rule saved **0.03518 nats per job** against the best fixed cap. Against always backing twelve jobs, with the same table and exploration, the additional saving was **0.00162**. The approximate 95% intervals were 0.02655 to 0.04381 and 0.00079 to 0.00246 respectively, using paired differences across 64 training seeds.

The saving came from quiet spells. Against the same fixed cap, Norm saved 0.09408 nats per quiet job and lost 0.02372 per changeable job. [Shuffle the same jobs](adaptive-confidence.md#when-did-the-result-travel) and the overall advantage reverses. It also reverses under the balanced 50% change law. Even in the main test, exploring at a constant 2% did slightly better than our plan to explore more during disputes.

## What this contributes

Two kinds of disagreement mattered. **Would two histories that look the same to the learner make opposite actions worthwhile?** That tells us what extra memory could earn. **Would two rules have acted differently on the history we actually saw?** That tells us when a report can help us choose between rules.

We can now put a number on the gap between the value of a record and the use Norm made of it. In each row we change one decision and count its consequences through decision twelve. Subtract the trained gate’s excess over the best informed choice from the available saving.

| Extra information at the decision | Available saving | Excess paid by the gate | Saving achieved |
|---|---:|---:|---:|
| [First report at the second blue](feedback-price.md) | 0.5123 | 0.0092 | **+0.5031** |
| [Balance at decision four](four-way.md#the-price-of-forgetting-the-balance) | 0.0120 | 0.0347 | **−0.0227** |

These are nats conditional on reaching each choice. In the second row the hand has held half so far. The best choice with the shorter record uses all four cues and the latest report. The trained gate compresses the cues to a run and uses a threshold. Hide the balance from that same threshold for just this decision and it spends a further 0.1263 nats. The balance helps this gate. A rule using the full cue sequence can still beat it without the balance.

One hand still took considerable bookkeeping. We supplied the goal, the feedback, the available actions and discounts, the two windows, the cutoffs for miss rates and the credit rule. The final costs include exploration and delays across all 384 jobs. They leave out 24,576 extra practice jobs per hand and the cost of storage. We asked the hand how often to choose red. Norm learnt when to reopen that question. Can it also learn which question to ask?

### How this builds on earlier work

* The [expected value of sample information](https://pmc.ncbi.nlm.nih.gov/articles/PMC7373630/) compares the best decisions available before and after seeing evidence. The two-action Lean proofs identify exactly which merged histories cost us something and let us compare that price with what a trained gate saved.
* [Nassar and colleagues](https://pubmed.ncbi.nlm.nih.gov/20844132/) studied how people adjust learning rates in a changing environment. Here we can hold the sensory surprise fixed and vary what the learner hears about the success of its own response.
* [Alon and colleagues](https://proceedings.mlr.press/v40/Alon15.pdf#page=6) weight an observed loss by the inverse probability of seeing it. In Norm the alternatives whose reports we can observe are determined afresh at each decision by agreement along the path so far.

## Follow-on questions

In the [proposed Monty Hall experiment](../markov-matrices-mc/what-deserves-a-hand.md#the-proposed-monty-hall-experiment), A and B are closed and the host has opened C to reveal a goat. If the first touch was A, point to B. If it was B, point to A. The display is identical. The two histories give opposite strict preferences.

Choose the first door uniformly. The host knows where the car is, always reveals a goat behind another door and breaks ties fairly. Shuffle the doors and hide the first choice. The best choice from the final display alone wins half the time. Remembering the first mark raises that to two thirds. Taking a loss to cost one and a win zero, the [nested records formula](nested-records.md#nested-records) predicts a saving of $1/2-1/3=1/6$. **Remembering the first touch is worth one extra win in six rounds on average.** Can Norm find the comparison among the marks and positions we give it, without a button labelled *switch*?

Let a host open an unchosen door at random and keep only goat reveals. The same comparison is available and its value falls to zero. Let somebody else make the first choice under the original rules and its value survives. That gives us a way to separate [which door was chosen from who chose it](../markov-matrices-mc/what-deserves-a-hand.md#whose-choice-was-it).

We should measure which comparison earns a hand, how accurate its forecasts are and how often it wins. With win and loss as the two extreme targets, the R-rule’s expected turn vanishes at [one fifth and four fifths](../markov-matrices-mc/what-deserves-a-hand.md#the-right-decision-for-the-wrong-odds) for true chances of one third and two thirds. Those forecasts would give the right choice with the wrong odds. How often would we throw away a good question because of the way we taught the hand to answer it?

## Reproducing the assessment

The [reviewed revision](https://github.com/andrekramer/equus-pattern/tree/e0f202ff590c4d896cc8a007d120412a767e1418) contains the proofs, protocols and results. With Python, NumPy and the [Lean setup](../lean/README.md#check-the-general-memory-theorem), run from the repository root

~~~sh
cd r-equus-agent
python3 -B -m unittest discover
python3 -B feedback_price.py | diff - feedback-price.csv
for study in four_way discount lifetime credit confidence
do
    python3 -B "compare_$study.py"
done
cd ../lean
lake build Equus
for check in GatePrice NestedRecords ExtendedGeometry DecisionCredit
do
    lake env lean "Check$check.lean"
done
~~~

The comparison scripts read the saved runs. The experiment notes give the commands to regenerate them, including the [final test on fresh lives](adaptive-confidence.md#reproduce).

[Back to R-Equus](README.md)
