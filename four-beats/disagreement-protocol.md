# Could my own population tell me what to ask?

Design set before the fits. Follow the [longer missing-note experiment](curiosity-protocol.md). For 96 practice beats each player predicts the other's next reply, sings, then selects and varies its own 24 reply tables on the last 32 completed exchanges. Freeze the two leaders for 384 further beats without exploration. Every correct individual forecast earns one point, including practice. During performance only, each instrument independently sounds one note higher modulo four with probability 0.10. Both players hear the actual note. There is no score for agreement, coverage, disagreement or trying a new note.

## What can a listener sense?

Keep the leader's proposal and the last fresh table's alternative. Before either player commits, for each possible note q ask the listener's own tables what the partner would sing in reply to q. Use the fraction of unordered pairs of tables that predict different replies. Omit the two random immigrants from the vote, including the one making the offer. At opening the 22 voters are random too. Thereafter they are six survivors and sixteen descendants. Treat them as related hypotheses, not independent samples.

Each player learns its own threshold on a linear combination of a bias, disagreement for the usual and alternative notes, a previous miss flag, a flag for repeating the current note with the usual reply and the recent fraction of actual changes. No note frequencies, seen flags, prompt lists, beat index, partner state or future results enter that decision. The ordinary internal VSR scoring of tables still uses completed exchanges. We supply the comparison and which disagreement to measure. The sign, strength and use of either reading are free.

## Matched searches

Use 16 new paired fit seeds 150000 through 165000 in steps of 1000. Use the next 224 starts per fit and the previous independent inertial searches with paired draws and opponent permutations. Keep each player's own winner from each fit. Train four conditions from scratch.

* **Own** uses the two readings above.
* **Scrambled** first randomly reassigns the four real readings to the four pitches privately on every beat. This preserves variation and population-wide information while breaking which pitch the disagreement belongs to.
* **Blind** replaces both readings with zero. The other cues remain.
* **Reliable** uses true disagreement but trains with no slips.

On 512 common new starts (170000–170511), play each pair with its training signals, with and without performance slips. The primary measure is accuracy across all 480 beats with slips. Compare own with scrambled and blind. Also keep practice and performance separately, changes per player, agreement for all 16 hypothetical starting pairs after practice and the same check excluding constant tables. Neither check enters selection.

Compare with never changing and the original one-in-eight request. For each own fit also exchange the two readings at test, randomise the alternative on precisely the same change beats, and randomise both timing and alternative preserving each player's total changes. These last two controls use retrospective schedules. For each departure compare the disagreement on the chosen note with the mean over all three possible departures from the same leader. Check this also on changes where all three alternatives had equal prior exposure, measured only by the auditor. Compute the change of decisions on the same offers with the two readings interchanged.

## Was this a useful question?

For **every actual departure** of the own rules through beat 95, fork that private decision. In turn substitute each of the two other departures and the usual reply. Hold the partner's simultaneous action fixed. Thereafter both sides are free to learn and respond normally with paired exogenous draws. Compare the questioner's total correct predictions on the actual path with the mean for the two other departures, and separately with staying. This tests one decision, including how it changes the partner and the subsequent duet. The final practice beat has no answer during practice.

For the actual and both alternative questions also replay the resulting practice, masking only the reply to this one question on the following beat for the questioner. Use that reconstructed leader to predict the branch's own recorded performance. Compare the loss of correct predictions from withholding the chosen answer with that from withholding the other two answers. This tests the use of information separately from steering the duet. The future transcript stays fixed within each such comparison.

Average fork contrasts over decisions. Report how many decisions came from each fit. Use descriptive 95% intervals from 10,000 paired resamples of the 16 searches and the 512 shared starts, preserving both players and all decisions together. Distinguish a preference for disagreement, gains from directing changes and useful answers. A positive result would be conditional on the available signal, search and incentive to avoid future errors.

## Follow-up chosen after the first results

The first searches showed no pooled preference for more disputed departures. On the forks, retrospectively picking the largest disagreement (sharing ties) had no clear advantage over the mean of the three questions. A single fresh offer can confound the willingness to experiment with which question to ask.

Keep each of the 16 **blind** pairs' rules for when to depart, including the requirement that the fresh offer differs from the usual note. Some sides may rarely or never depart. On a departure, allow comparison of all three other notes. For a disagreement fraction d, score each by

`d × (w0 + w1 × d + w2 × previous miss + w3 × usual repeats + w4 × usual disagreement + w5 × recent change fraction)`.

Choose the highest score, sharing ties randomly. This permits high, low and intermediate preferences. The six weights are learned privately by the same inertial VSR search and the same single reward. There is no count input. Use fresh seeds 180000 through 195000 in steps of 1000, paired in order with the blind fits, then 200000–200511 for tests. The trained rule for when to change is fixed, though the actual times can change as the melody changes.

The main follow-up comparison is against the **same** trained rules with the three alternative readings randomly permuted on each beat. This makes the selected alternative uniform in distribution while preserving the available set of disagreement levels. Also test reversing the ranking and the original blind rule with its fresh proposal. Compare combined accuracy, agreement on all 16 starts, mean changes, and the disagreement of the selected question against all three possible alternatives, including the equal exposure check. This extra search and the opportunity to compare three departures were introduced after the first results.
