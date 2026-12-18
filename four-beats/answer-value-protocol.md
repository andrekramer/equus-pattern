# What will an answer be worth?

Design recorded before the new runs. Continue the [disagreement experiment](disagreement.md). A player’s question is a note it sings instead of its usual reply. Its answer arrives on the next beat. Keep the 16 previously learned blind pairs of timing rules, the two private 24-table inertial VSR populations, 32 completed exchanges of memory, 96 practice beats, then 384 performance beats with frozen leaders and independent 10% slips one step up. Neither timing nor question choice sees a familiarity count. A player earns one point per correct forecast, including practice.

## Let the listener look back

Use 1,024 new training starts (210000–211023) with each timing pair. Each player chooses uniformly among the three possible departures when the timing rule calls for a change and the fresh proposal differs. One timing pair never changes. Keep all pairs. For each change on beats 1–95, the only training example is the **actual** question. The last change cannot provide an observed answer during practice if it falls on beat 96.

After the duet, replay the questioner’s learning with only that answer missing. Keep its time slot, all other notes, candidate draws and performance transcript fixed. Compare three quantities.

* **Benefit** is the number of correct performance forecasts with the answer minus the number without. It can be negative.
* **Movement** is the number of performance forecasts that change either way.
* **Relief** is disagreement about that note just after updating without the answer minus disagreement after updating with it. Use the same 22 voters as before. This measures an immediate effect of the answer on tension.

The recording holds behaviour fixed to isolate what the answer did to forecasts. It gives no alternative world to the live player. Computing these differences requires private memory and replay, which we supply explicitly.

Fit separate regularised linear predictors for Alice and Bob, pooling each side’s training experience across the 16 timing rules. Use only information available before choosing. Include disagreement among 22 voters and among six retained tables, dissent from the leader, structure of the player’s own reply table, the candidate’s relation to current notes and to the proposed note around the circle, previous error and recent rate of change. Allow interactions with disagreement. No partner table, future answer, slip probability, beat index or note frequencies. Standardise the nonconstant features and penalise squared coefficients by 1% of sample size. Freeze these six predictors for all further work.

## Can they use it?

Two different tests matter. First **direct** each player to pick the alternative with greatest predicted benefit. Compare with the greatest predicted movement or relief, highest current disagreement and a uniform alternative. This asks what the learned estimates make possible. We supply the preference in these comparisons.

Second, give a new inertial VSR population access to the benefit estimate. Let it learn a signed strength for preferring higher or lower estimated benefit, depending on previous miss, repetition, recent changes, disagreement on the usual note and spread of values. Add independent standard Gumbel noise to the three utilities. Zero strength gives a uniform alternative. Each side is selected only on its own total correct forecasts across the 480 beats. No extra reward for benefit, relief, movement, disagreement or exploration. Use 16 matched fits (220000–235000 by 1000, then 224 training starts each), one per frozen timing pair. Compare the selected rules with the same rules given randomly reassigned estimates on each change, and with uniform choice.

## Held-out test

Use fresh starts 240000–240511 throughout. Compare live 480-beat scores, performance alone, number of changes and the unscored all-16 check. Inspect the direction of preference learned. Timing rules are fixed, though when they fire can change as a duet develops.

On the uniform test duets, take **every** actual change through beat 95 and try both other departures from that same state. The partner’s simultaneous action stays fixed. Both players then continue with their usual timing and uniform alternatives, with paired random draws. For each of the three paths hide that answer on its own recorded transcript. The primary test of prediction is whether the alternative ranked highest for benefit provides more benefit than a uniform choice (mean of all three). Compare real movement, relief and whole-duet score too. Check the same contrasts for the learned preference and the other directed rules. Report prediction error against a constant trained on the same private data. Selecting the best outcome in hindsight is never a live rule.

Resample the 16 fit pairs and 512 common starts as crossed units 10,000 times, keeping both sides and all decisions together. Report descriptive 95% intervals conditional on the fixed value predictors. Weight individual forks equally and whole duets equally within each live comparison. Distinguish learning the value of an answer from a preference for useful answers arising under forecast reward alone. These tests concern which question to ask when a departure is possible.

## Follow-up after the first results

In the first panel, directing the players towards estimated benefit worked better than uniform choice for obtaining useful answers in isolation. Predicted movement did about as well. To check the source of that signal, use new training starts 250000–251023 and new test starts 260000–260511. Keep the same 16 timing pairs and repeat only the one-question comparison on uniform histories. This is a check of the ability to rank answers. It does not give the player another chance to evolve a preference.

Refit the full predictor and two smaller predictors on the same private records. The first keeps all cues except the three measures of population disagreement and every interaction with disagreement. The second keeps only the three disagreement measures and their products with disagreement among 22 voters. All include a constant. Compare realised benefit when picking by these estimates, by predicted movement, by predicted relief and by disagreement alone. Keep the same scoring, tie breaking and paired intervals. Also check how often the answers help, hurt or leave the later score unchanged.
