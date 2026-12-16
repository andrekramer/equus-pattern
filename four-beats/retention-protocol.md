# Learning which transformations to retain

The [previous experiment](switch.md) gave the learner a reservoir of six past winners. Here only the comparison arm gets that reservoir. A team still consists of four turns, four retention factors and their mutation velocities. It starts from rest on each phrase.

## Information and costs

Each population has 24 places. After initialisation the original search keeps six active parents, tries 16 variations and admits two immigrants. In the new search an inactive team occupies a place that would otherwise go to a variation. The number can range from zero to 16. The six active parents are the ordinary breeding pool. A team need never have won to be retained. Inactive teams keep their parameters and velocities. Each team also has two scalar records, its highest and last payoff. A new variation starts its own record.

All active teams play the same batch of 32 phrases. The partner returns a single payoff per team as in the [original protocol](protocol.md), divided by the maximum 64. Inactive teams receive no trial and no score. The rules compare transformations using the cosine between their flattened four-by-four response matrices. Each matrix is the team's own reply to four basis phrases. This has a computation cost but uses no partner, held-out cue or target. The rules also cost nine shared coefficients. Neither the caller's history nor any saved evaluation trajectory is accessible to the rule.

## Two learned comparisons

Let $p$ be a team's peak payoff, $l$ its last one, and $s$ its similarity to a reference team. Let $d$ be the incumbent's previous payoff minus its new one.

1. For each previously inactive team, score $b_0+b_1d+b_2p+b_3l+b_4s$, with similarity measured against the incumbent. If the largest score is positive, promote that team directly to play next, with the top five active teams alongside it. Otherwise use the six active leaders. An inactive team's next payoff remains unknown when it is promoted.
2. For each team outside these parents, score $a_0+a_1(p-l)+a_2p+a_3s$, now relative to the newly chosen leader. Keep all positive scorers in the available offspring places, in descending score order if there are too many. Reconsider the existing inactive teams in the same competition. Discard the rest.

We supplied these features, linear comparisons and the opportunity cost of a place. In the pilot, narrow searches often kept nothing or repeatedly brought back a losing team. We widened the initial search and exposed changes in payoff and similarity. Both directions of each comparison are possible. None of the coefficients, trigger thresholds or numbers retained are fitted to the final tests.

## Training

Four independent searches start at seeds 12000, 13000, 14000 and 15000. A rule is evaluated on a fresh population for 180 batches. Start in A or B at random, then alternate at unannounced intervals drawn uniformly from 14 through 37 batches. A is 1 2 3 4 and B is 3 4 1 2. The objective is total realised payoff of the incumbent chosen **before** each batch. There is no reward for storing or recalling, no mark for detecting a switch and no score for a hypothetical action.

Each search begins with 192 random rules. Initial change coefficients are equally likely to be +1 or −1, with a random crossing point in [0,1] before other inputs are added. Other slopes are zero-mean normal with standard deviation 0.15. For 16 rounds the rules compete on five shared fresh lifetimes per round. After the first round use the same 24-member inertial VSR pattern, six parents, 16 variations, two fresh arrivals and velocity inheritance 0.7. The rule mutations have independent scales $10^u$ with $u$ uniform on $[-1.3,0]$ and unrestricted coefficients. Choose the best of the final 24 by total incumbent reward on 12 further practice lifetimes. Freeze all four winners before testing. The four initial rules in the test are the first unselected samples from each search.

## Frozen tests

Use 96 paired seeds 20000–20095. For each seed evaluate all four rules and both original baselines with the same input, test and proposal streams. Keep mixed mutation scales and inertial variation within every population. The learner has no clock. Test every chosen leader offline on 2,048 held-out phrases per panel using the eight sign patterns absent from training. No offline choice changes the next trial.

* **ABA** repeats the three 96-batch blocks. The main measure is the mean held-out accuracy over the first 24 selections back in A. Report the first selection, exact reappearance of any earlier A leader, occupancy and recovery on B as well. An exact match requires equality in all eight parameter slots. Report separately whether a previously inactive team took over.
* **BBA** controls for first learning A after the same total practice. Its longer exposure to B may also change subsequent learning.
* **Varied** alternates for five blocks of 51–125 batches, starting with A on even seeds and B on odd seeds. Both arrangements return. Average the last three blocks within seed. Count promotions just after a return and on the remaining batches separately.
* **Random keep** preserves the learned count on its own population at each step, then randomly chooses that many eligible teams. Subsequent counts may diverge. **Random time** keeps the learned ranking and substitutes a coin flip whenever an inactive team is available. For each rule the coin probability is its observed promotion frequency conditional on availability on 12 separate ABA runs (16000–16011). Actual promotion counts may differ. These two interventions and the unselected initial rules run on ABA.

For each contrast average across the four fitted rules within each seed before resampling the 96 paired seed differences 20,000 times. Descriptive 95% percentile intervals condition on these four fits. Show individual fits to expose training variation. The six-slot baseline uses additional storage and tests two saved teams per batch in place of two new variations. The learned and ordinary arms have no external store.

The CSV contains integer counts. Each accuracy panel covers 8,192 choices. `early` totals 24 panels. `before` measures the previous incumbent on the current task. `first`, `eighth` and `final` follow the indicated selections. `wake` is promotion after the first batch of the block and `later_wakes` totals the rest. `inactive` sums idle places over the block before selection, `first_idle` and `max_idle` give the initial and maximum counts, and `available` counts batches with at least one idle team. Empty promotion fields denote baselines without that mechanism.
