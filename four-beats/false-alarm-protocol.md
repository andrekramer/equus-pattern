# A false alarm or a lasting return?

This follow-up to [learned retention](retention.md) fixes its comparisons before the fresh runs. An exploratory replay of the old 96 seeds motivated the intervention and the equal mixture. We will test the four [frozen rules](retention-rules.json) without adjusting them.

## What the listener hears

A orders the cues 1 2 3 4 and B orders them 3 4 1 2. Give each population 96 batches of A and 96 of B. Give it one unexpected batch of A. Make two copies **after** this feedback.

* **Lasting** continues in A for 24 batches.
* **Brief** resumes B for 24 batches. The single A batch was the false alarm.
* **Steady** replaces even the surprise with B and stays in B. This comparison uses the ordinary learned rule.

Every batch contains 32 phrases. A team gets a single total payoff. Neither the future order nor a signal announcing a change goes to the learner. The pulse really changes the scoring rule for one batch. We are testing persistence of a change, not sensory noise.

## One intervention

Run both futures under each of two selections at the surprise. **Learned** follows the fitted rule. **Hold** forces the old incumbent to lead for one further batch, keeping the five highest-scoring other active teams as the remaining parents. Score everyone just as usual, update records, and apply the usual retention rule relative to the selected leader. Even if no inactive team would win, apply the hold. On the next feedback resume normal selection. This intervention also changes parentage and can change later retention. Its timing is supplied by the experimenter.

Both arms keep the [24 places, six parents, two immigrants and inherited motion](retention-protocol.md). Give no extra archive or persistent state to either arm. Count active team evaluations, occupied inactive places and promotions. The offline observer may copy states and score leaders on both orders. None of that enters training.

## How quickly do the replies tell the futures apart?

At lag 0 the listener has heard the surprising A and has had **no** feedback from the continuation. At lag 1 it has heard one further batch, the first evidence that differs. At each lag 0–23 score the incumbent **before** the next training batch. Reuse one held-out panel of 2,048 phrases (8,192 decisions) per seed for every method, order and lag. These are the eight odd-parity sign patterns excluded from training, with fresh strengths. Reusing a panel makes comparisons paired. Decisions and panels are not independent replicates.

1. **Recognising the order.** Score each incumbent against both A and B. Call it A-like if more decisions match A than B, and conversely for B. A tie favours neither. Count a pair as distinguished only if the lasting copy is A-like **and** the brief copy is B-like at the same lag. Report the fraction by lag and the first lag of three successive successes per pair. This is a test of behaviour. The learner emits no explicit change diagnosis.
2. **Playing well.** Report accuracy in each future and the first lag of three consecutive panels at or above 90% correct in each, following the [order-change study](switch.md). In both timing measures report failures to reach the criterion within 24 panels. A streak can start no later than lag 21. Report the earliest lag by which at least half of all pairs or runs have started such a streak, including failures in the denominator.
3. **Cost.** The primary contrast is the reduction in total errors with learned selection, computed as hold errors minus learned errors over 24 panels (196,608 decisions per future), weighting the two futures equally. Split it by future, lag 0 and lags 1–23. Report the brief versus steady deficit as context. Count steady promotions over the same 24 selections, beginning with the batch replacing the surprise.

At lag 0 both futures must have the same leader, scores under both orders and promotion decision within a method. On every held-out phrase the two orders disagree on exactly two beats. A rule blind to an independent fair choice of future can get at most three of four right on average. Check this ceiling per pair. Later feedback can break the symmetry.

## Pairing and stopping

Use 64 unused seeds **270000–270063**. The planning note's proposed range started at 91000, a seed already used in [another fit](repeat_explore.py). The new range avoids that overlap. Use the original separate random streams for phrases, evaluation, population draws and mutation scales. Match the external draws across the four fits, methods and futures within each seed. Differences in parentage or vacant slots can change how draws are used.

For confidence intervals average the four fixed fits within seed, then resample 64 paired seeds with replacement 20,000 times using RNG seed 1123. Report descriptive 95% percentile intervals conditional on these fits. Show the individual fit contrasts. Timing, component comparisons and the steady control are secondary.

If the primary interval includes zero, stop after the main run. Otherwise repeat once with **72 A then 120 B** instead of 96 each, seeds **280000–280063**, all else fixed. Report both schedules separately regardless of the sign. Do no further tuning.
