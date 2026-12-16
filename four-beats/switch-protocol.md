# Two changes without warning

We keep the [first experiment's](protocol.md) population size, input distribution, payoff, data split, unlabelled rotation slots and selection rule. The only training signal is the total payoff for entering or waiting on a batch. In order **A** the gaps follow cues 1, 2, 3, 4. In **B** they follow cues 3, 4, 1, 2. The four input gestures always arrive in their original order. Only the partner who scores the replies has the permutation.

## Design

Use fresh paired seeds 2000–2063. Pilot seeds 0–7 suggested that the original cooling schedule leaves little variation for a switch and that four rotors are worth testing. The separate [capacity check](test_switch.py) uses known angles to verify solvability. The search starts from independent random turns and retentions and uses no such angles.

* **ABA** plays 96 generations in A, then 96 in B, then 96 in A. Continue the same population and velocities without a restart, change flag, score history or phase-specific schedule. As before, a listener starts each phrase at rest. Parameters, variation and selection carry learning across phrases.
* **BBA** replaces the first 96 generations by B, with the same seeds, partners in the last two blocks and total age. This population sees A for the first time at the final change. It has twice as much practice on B. Differences can reflect specialisation to B as well as retention of A.
* **--A** starts a fresh population for the last 96 generations on exactly the same final training phrases. This additional control covers the four-rotor mixed and archive conditions. A new population receives its first selection before its first measured score. It has no previous leader.

The histories are run separately. Within a seed they use the same streams for training cues, initial teams and mutation draws, test phrases, scale draws and archive sampling respectively. Fresh starts begin the population streams at their first draws. Test phrases have the eight odd sign patterns excluded from training. Each seed uses one fixed panel of 2,048 such phrases for all offline measurements, with independent strengths in (0,1]. There are 8,192 decisions per generation per panel. The learner never receives a test result.

## Controls

Compare inherited mutation velocity at $\beta=0.7$ with independent mutations at $\beta=0$ in every condition. Both keep the same rotation dynamics within each phrase.

* **Cool** continues the first experiment with two or four rotors. Once the original decay reaches 0.001, keep that scale for the rest of the run.
* **Mixed** draws each offspring's scale independently as $10^u$, with $u$ uniform on $[-3,0]$, throughout all three blocks. Try two rotors, four rotors and a delay line that learns six taps. A six-beat lag is needed in B and is unavailable to the previous four-tap delay. The delay line uses six state values, the four rotors eight. The four-rotor mixed arm is the main comparison because both orders are possible and variation continues.
* **Archive** uses the four-rotor mixed search with a reservoir sample of six past winners and their velocities. After generation $g>6$ the winner enters with probability $6/g$ and replaces a uniformly chosen slot. Repeated winners can occupy several slots. Two saved slots compete again on the current batch each generation, sampled without replacement when possible. These replace two offspring. The archive receives no order labels and keeps no old scores. Its extra storage is explicit.

Each generation tests 24 teams on the same 32 phrases, including six survivors and, after initialisation, two fresh arrivals. That costs 73,728 team-phrase scores per block. The search does not see the number of blocks. Its access to past teams and computational cost per reply differ across arms.

## Measures fixed before the main runs

* **Adaptation** compares the mean held-out accuracy of the first 24 selected leaders after each change, paired by seed. The primary contrast is inertial minus plain VSR with four rotors and mixed scales. Also report final accuracy, the original 99% plus all unit-strength decisions criterion, and the first of three consecutive generations at or above 90%. A time of 97 means the criterion was never reached within the block. Count failures separately.
* **Memory** first tests the incumbent before it sees any feedback on the restored order. Also inspect how well the best of the six survivors and the best archived example could still play A at the end of B. These two maxima use an observer who knows A. They are never used to choose a team. Compare the first selection and the first 24 selections on returning to A with BBA and a fresh start. Compare the ABA minus BBA difference between the two momentum settings. Faster relearning than the first acquisition alone is weak evidence because prior practice on B can also help or hurt.
* **Uncertainty** uses paired differences resampled by seed, 20,000 bootstrap draws and descriptive 95% percentile intervals. No individual beat or training generation counts as an independent run.

The CSV stores integer numbers of correct beats per panel in `before`, `g1` through `g96` (selected checkpoints) and the two `best` columns. `first24` and `total` sum those counts across 24 and 96 selections. `passed`, `missed` and `interrupted` describe the final leader. A blank means no previous leader or no archive. Final parameters are radians followed by retentions in unsorted slot order, or delay coefficients from lag one to six.

## Repeat and follow-up checks

After seeing the first 64 runs we repeated the four-rotor mixed and archive arms, with both velocity settings and both full histories, on seeds 3000–3255. The [repeat](repeat_switch.py) uses the same search and the same first-24 measure. Its [compact CSV](switch-repeat.csv) keeps correct beat counts for each seed and condition. The two change columns cover the first 24 selections and the last selection in the B block of ABA. The return and first columns cover the last A block of ABA and BBA respectively. Counts ending in 24 sum over 24 panels. Other counts cover one panel.

After the repeat we checked how often an old winner returned exactly. The [trajectory replay](plot_switch.py) compares the full parameter vector of the first team selected after restoration with every selected leader in the initial A block. It also checks the archive and active survivors at the end of B. This is an exploratory test of exact reuse. A near match or a different team giving the same answers does not qualify.
