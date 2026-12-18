# Two listeners and no conductor

This [four beats](../four-beats.md) experiment tests whether two separate learners can predict each other while producing the observations they learn from. We fixed the following plan after pilots on seeds 0–23, before running seeds 60000–60511. In the pilots we tried conditioning on one note or both notes, with and without occasional exploratory replies. Short, perfectly predictable loops were common. We chose the simpler one-note rule and count continued motion separately.

## The two loops

Each player starts with an independent random note from four symbols and an independent population of 24 rules. A rule maps each of the four possible notes to a reply. Four angles are decoded into four equal sectors of a circle, one angle per input. All 256 tables are possible, including a constant, an echo and permutations. No note, interval, sequence, speed or period is rewarded.

The main design assumes reciprocity. I use one table to predict your answer to my previous note and to answer your previous note. If our last notes were $a,b$, Alice plays $A(b)$ and predicts $A(a)$ for Bob. Bob plays $B(a)$ and predicts $B(b)$ for Alice. **The tables have separate parameters.** Both forecasts and both actions are made before either new note is revealed. Only the two played notes cross between players. Each player knows its own previous note.

After hearing the reply, each player ranks its own 24 rules by correct predictions over its last 32 completed exchanges, including the new one. This is local replay of actual replies. No player can ask how the other would respond to an unplayed note. Each retains six rules, varies 16 offspring and admits two fresh rules using [the existing VSR search](experiment.py). The velocity weight is 0.7 and the angular scale is 0.3 radians throughout. Original order resolves ties. The new leader acts on the next beat. No joint score enters either search.

## Conditions

Each pair plays for 192 beats. In the main condition only leaders play. In a second condition each player privately uses the last fresh candidate for its answer with probability 1/8 per beat during practice. The leader still predicts. Neither learner receives a marker for the other’s exploration. These independent random trials are an extra source of variation. They supply no tune. Remove them completely at evaluation.

Compare the following for both conditions, pairing initial notes and initial prediction tables across searches. The separate playing tables have independent initial draws.

* Inertial VSR, the same rule with velocity weight zero, and retention of six with 18 fresh challengers.
* Fixed initial tables without selection. For exploration use independent random replies on the same private schedule.
* A direct count of the most frequent reply per note over the same window. Retain the previous entry on a tie if possible, otherwise take the first maximal entry. Use the same starting table and exploratory replies as the fixed control.
* Inertial VSR with separate prediction and playing tables in each candidate. Both tables vary and survive together. Only the forecast is scored. This removes the assumption that the same entry is used in both roles. It gives no separate reward for changing the playing table.

## What counts as a consistent duet?

Record the two forecasts made before each exchange, including exploration. Compare first and last 32 beats and the frequency with which **both** forecasts are right. Then freeze both final leaders, disable all exploration and variation, and let them play on from the last actual notes.

1. **Primary test.** Both forecasts must be correct on every step of this continuation, including its transient. Require an eventual period of at least three distinct ordered pairs and at least two different notes from each player on the cycle. Report constant and two-step cycles separately. There are only 16 pair states, so tracing to the first repeat settles the whole future. The period cutoff excludes a simple alternation. It does not require a four-beat phrase.
2. **Changed notes.** Independently test both forecasts on all 16 possible previous pairs. This includes each possible one-note change from the final pair. Report how often both are correct and how many pairs get all 16 right. Count complete agreement with both playing tables nonconstant separately. A table with four inputs needs only four distinct observations to see every input, so this is a test of the current convention, not necessarily of unseen examples.
3. **Partner swap.** Repeat the 16 tests for all pairings of an Alice with a Bob from a different seed in the same condition. The comparison asks how much accuracy depends on the particular partner. No further fitting is allowed.

The main estimate is the fraction of 512 pairs meeting the primary test with inertial VSR and no exploratory notes. Compare with no momentum and fixed tables. Use paired bootstrap intervals for rate differences with 10,000 resamples of whole seeds. The other comparisons are descriptive. The main question concerns prediction and sustained activity in a supplied family of reply rules. Neither a model of a self nor a shared external world is assumed to follow from success.
