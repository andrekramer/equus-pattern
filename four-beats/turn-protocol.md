# Tracking a moving Bell pair

This is a follow-up to the [fixed pair](bell-pair.md). These comparisons and measures were chosen before running seeds 50000–50255.

## Information available

The source sends fresh simulated pairs in the state $(I\otimes R_y(\phi))|\Phi^+\rangle$. The referee can equivalently subtract $\phi$ from both of Bob’s measurement angles before using the [existing simulator](bell_pair.py). One $\phi$ holds for a generation. Each player sees just their local question during play. Between batches the population sees the scalar scores of its teams. All four angles are free. The search is given no angle targets, source angles, motion cues, clock for the change, gradient or diagnostic scores.

Start from random settings. Hold $\phi=0$ for 96 generations, then move by a fixed angular increment for 90 generations and reverse the increment for 90, ending at zero. Even seeds turn positive first and odd seeds negative first. Compare magnitudes 0°, 0.25°, 1° and 2° per generation. The stationary run has the same duration. Also freeze the last stationary incumbent and score that fixed quartet along the moving path.

## Paired comparisons

* Use [the same VSR rule](experiment.py) throughout each run. Keep six teams out of 24, try 16 variations and two fresh proposals. Use inherited velocity weight 0.7 or zero. Compare both methods at every speed and variation scale. No resets at either change.
* The fixed-pair run shrank its step scale from 0.6 to 0.0006 radians. For continuing variation, stop the decay at the geometric midpoint, $0.6/\sqrt{1000}$ radians (about 1.09°). Also try floors 0.006 and 0.06 radians. Each floor takes effect well before motion begins. The scale multiplies the velocity in each coordinate.
* Each seed shares initial teams, proposal noise, fresh arrivals and question streams across matched runs. Score every team afresh on each batch. Use 32, 4,096 or 262,144 simulated games per team, or the exact expectation as a simulator control. The finite batches share fresh question counts across teams, with separate binomial win draws. Reusing a measurement seed need not couple individual outcomes when probabilities differ.
* At 1° per generation with the middle floor, also give each retained parent an independent fair sign on its inherited velocity when making offspring. Restore the parent’s original velocity after variation. This preserves the length of the inherited component and the innovation weight while disrupting directional persistence.

## Measures

The primary comparison is **inertial minus plain VSR at 1° per generation, 4,096 shots and the middle floor**. Average exact win probabilities across all 180 test generations. For generation $t$ use the incumbent selected at $t-1$, before any feedback at $t$. Score those settings on the current source by an independent correlator calculation. All test generations including the first and the reversal count equally. Compare the advantage with that at zero speed. Inspect sensitivity to speed, variation scale and shot budget. These additional comparisons are descriptive.

A team’s best fitting source angle is the argument of

$$
z=e^{i(b_0-a_0)}+e^{i(b_1-a_0)}+e^{i(b_0-a_1)}-e^{i(b_1-a_1)}.
$$

Indeed its win probability is $1/2+\operatorname{Re}(z e^{-i\phi})/8$. Measure the mean absolute wrapped difference from $\phi$ in degrees and the signed lag along the current direction of motion. Also measure the mean score on the best fitting source, $1/2+|z|/8$, to separate errors in relative orientation from distortion of the four settings. No diagnostic feeds back into selection.

Summarise the first and second legs, and the first 10 steps following reversal. For uncertainty resample whole paired seeds 10,000 times and use descriptive 95% percentile intervals. Repeated generations within a seed are dependent.
