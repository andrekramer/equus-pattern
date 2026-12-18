# Learning when to try a fresh reply

This follows [the two listeners](reciprocal.md). The design below separates learning a decision rule across practice duets from using that rule in a fresh duet. We chose the comparisons before fitting the rules or running the new test seeds.

## What can each player use?

Keep the two independent 24-member inertial VSR populations, simultaneous replies, 32-exchange memories and 192 practice beats of the [original protocol](reciprocal-protocol.md). The leader still makes the forecast. Instead of a supplied probability, each player learns weights for a yes or no decision. If a weighted sum is positive, the last fresh candidate sings. Otherwise the leader sings. No one sees what the fresh candidate would play before deciding. Sometimes it sings the same note. Count both requests and actual changes.

Each rule gets a constant and five private features, in order.

1. The fraction of the four possible notes missing from my last 32 completed prompts.
2. The number of those prompts equal to my leader’s proposed note, divided by 32.
3. Whether my last prediction was wrong.
4. Whether the leader would repeat my current note.
5. The number of fresh replies I requested in the last 32 beats, divided by 32.

A completed prompt is one of my notes for which I have already heard the partner’s next reply. The history starts empty. The error flag starts at zero. There is no beat number, target rate, limit on requests, cue about the partner’s decisions or reward for a particular time. The rule can choose to explore always or never.

## Learning two different rules

Alice and Bob have separate outer populations of 24 decision rules. In a practice round each rule plays against a randomly assigned rule from the other population, with a new permutation for each of 12 duets. All matches within a permutation have the same starting notes, inner populations and random proposal streams on the respective sides. The two players have distinct streams. Only the actual sung notes pass between them. Each rule earns its own player’s prediction score. There is no selection on the pair’s agreement.

Try two incentives separately.

* **Live accuracy.** My proportion of correct advance forecasts over the entire duet.
* **Equal weight per note.** For each of my four possible prompts, take the fraction of replies I predicted correctly when I played it. An untried prompt gets zero. Average those four fractions. This gives a reason to try different notes, without prescribing when or how often. It uses only experienced exchanges.

Make four independent fits per incentive, paired across incentives. Initial coefficients are independent standard normals. Run 16 rounds. Between rounds each side retains six, varies 16 using inherited velocity weight 0.7 and step 0.3, and draws two fresh rules. Re-rank each final population on 32 additional practice duets against shuffled members of the other final population. Freeze each side’s own winner independently. Keep the first unselected rule on each side as a control. Fits start at seeds 70000, 71000, 72000 and 73000 with fresh practice seeds in the following 224 places. Development checks use small single-digit seeds.

## Test on new duets

Use paired seeds 80000–80511. Reset all inner populations, notes and memories on each new seed. Test each pair of learned rules and the unselected pair. Also use the following controls.

* Never request a fresh reply and the previous independent one-in-eight decisions. Include fixed one-in-sixteen and one-in-four for context.
* **Same counts, random times.** Independently shuffle each player's learned request mask on the same seed. This fixes the exact number of requests by each side. The number of changed notes can differ. The shuffle has retrospective knowledge of the counts, so it is an experimental control.
* **Another duet’s timing.** Take the two masks together from a different seed in the same fit, swapping adjacent seed pairs. This preserves the distribution of times and coincidence between the two schedules while breaking their link to this practice history.

After beat 192 turn off both exploration and learning. The main outcome is the fraction of pairs predicting each other correctly from **all 16** possible previous note pairs. With reciprocal tables this means that the two final tables agree on every input. Never use this test for training or choosing weights. Contrast each learned incentive with the old one-in-eight rule and with its same-count shuffle. Report results for every fit. Average the four fits within each seed before calculating paired differences. Use 10,000 bootstrap draws and descriptive 95% percentile intervals conditional on these fits. Resample adjacent pairs of seeds for the timing transplant.

Also record both forecasts correct during practice, coverage of all four prompts on each side, accuracy over the 16 pairs, full agreement with nonconstant replies, a perfectly predicted continuation from the actual ending, and cycles of at least three beats with both voices changing. See whether agreement survives a change of partner. A perfectly predictable, repeated note does not establish broad agreement or continuing movement.
