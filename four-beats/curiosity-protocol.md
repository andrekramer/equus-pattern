# Does a gap in a listener’s experience come to matter?

We chose this design before training or inspecting the test seeds. It follows the [exploration experiment](explore.md). The previous rule rewarded each note equally. Here the only reward, for each player separately, is **one point per correct advance prediction of the partner’s actual note**. Every beat counts once. There is no credit for novelty, discovering notes, table agreement, exploration or avoiding a particular error.

## Two versions of the same duet

Start two [reciprocal listeners](reciprocal-protocol.md) at random. Let them practise for 96 beats. On each beat both forecast and sing before hearing each other. They update their separate 24-member inertial VSR populations from the last 32 completed exchanges. Then fix the two leading tables, switch off exploration and have them perform for another 96 beats from wherever they got to. They can hear and respond to each new note, but cannot revise their tables during performance. Practice and performance count equally because both have 96 beats.

* In **reliable** performances each player sings the intended note.
* In **slipping** performances, independently for each player and beat, the intended note sometimes sounds one step higher around the four-note circle (3 wraps to 0). The probability is 10%. This rule knows nothing of the history. It never selects a missing note on purpose. A slip can cost a point immediately. The sounded note then becomes a prompt, so failing to anticipate its answer can cost further points. There are no slips in practice.

Both conditions have the same 192 scored beats, starting populations, random proposals and opponent assignments. The performance disturbance is an experimental assumption. It gives missed contingencies a chance to matter. The listener receives no cue about future slips. The slip probability is not an exploration rate.

## What is learned?

Both players have their own search over decision rules, as in the [preceding study](explore-protocol.md). This time they can compare the note their leader would sing with the one a fresh candidate would sing, so they can direct a question. No partner response is visible. Each rule gets a bias, the two prompt frequencies among its own last 32 completed exchanges (counts divided by 32), a flag for its previous prediction being wrong, a flag for the leader repeating the current note, and the fraction of the last 32 turns on which the player changed the proposed note. Empty history contributes zeros. A positive weighted sum chooses the alternative if it differs. No feature tells them the number of missing notes. We supply familiarity as information. Whether it matters, and in which direction, is learned.

Make eight independent searches per condition, using the same seeds in both. Fit seeds are 110000 through 117000 in steps of 1000. Use the following 224 seeds for practice and selection within each fit. Each side starts with 24 independent Gaussian rules, keeps six, varies 16 with velocity inheritance 0.7 and step 0.3, and admits two fresh rules. Run 16 rounds with 12 new duets each. Shuffle the opponent assignments for each duet. Score each rule by its own 192 predictions. Select each side’s winner separately on 32 more duets with shuffled opponents. Keep every fit. No test table enters this selection.

## Checks on new starts

Freeze the outer rules. Use the same 512 new seeds, 120000–120511, for every fit. Start fresh inner populations. Evaluate every resulting duet on both reliable and slipping performances using paired exogenous draws. Include never deviating from the leader, the old one-in-eight random request and two comparisons for each trained condition.

* Shuffle each player’s actual number of changes independently over practice. At these times play a uniformly different note, using the last fresh proposal if different and a separate random alternative otherwise. This control has retrospective knowledge of the budget.
* Exchange only the two frequency inputs to the trained decision on the same state. Score how this changes the choice when exactly one offered note has no completed prompt in the 32-beat window. Also run a full duet with these inputs exchanged to test effects on later scores.

The primary behavioural measure is how often a player departs from a familiar default for a locally untried alternative, conditional on that opportunity. Compare slipping and reliable training and the same choices with the frequency readings exchanged. Also count how often the opposite offer is accepted and how often the selected note was missing from the entire practice history. Report opportunities as well as decisions. The first opening and still unanswered notes count as observations only after the partner has answered them.

The primary consequence is the mean individual accuracy across the entire 192 beats with slips, relative to never exploring and to matched random changes. Report practice and performance separately, the cross-check without slips, and agreement on all 16 hypothetical starts after practice. Agreement is diagnostic only. Check constant replies and nonconstant agreement separately. Use paired differences and resample the eight fit pairs as well as the common test starts for descriptive 95% intervals.

## Did they use what they heard?

Replay each recorded practice transcript to the same VSR listeners. Hide replies to departures from a familiar leader note for a locally untried one. If the change is on practice beat 35, the corresponding reply arrives on 36. The final practice choice has no answer during practice. Preserve the time slots, candidate draws and all other observations. As a control hide the same number of replies at random within each 16-beat block for each player. Use each reconstructed table only to predict the original performance transcript. It cannot change the notes. This separates the value of those observations for forecasting from the effect of steering a partner into a different tune.

Call the evidence for instrumental information seeking stronger if the learners seek gaps selectively, benefit on later live predictions, and use the answers to those questions. A positive result would still depend on the representation, practice opportunity and consequences we provided.

## Follow-up after the first results

The 96-beat performance gain largely offset the cost in practice and did not clearly beat equal numbers of random changes. To test whether the length of the consequences matters, repeat the same fits with **384 performance beats** and retain 96 practice beats. Keep one point per correct prediction, both training conditions, the same fit seeds, all feature choices, controls and selection parameters. Use fresh evaluation seeds 130000–130511. Compare the longer-trained rules with the original rules on the same new starts at both horizons. The new horizon was chosen after the first experiment. It was not part of the initial design.
