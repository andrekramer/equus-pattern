# Which losing teams are worth keeping?

**The population learned to keep useful alternatives and bring them back after a loss of payoff.** On the return to the original four beats, 353 of 384 populations put an inactive team in charge after one batch. In **207** of those cases the team had never been selected to lead before.

In the [previous experiment](switch.md) we kept six past winners elsewhere and let two compete again every generation. This time every team had to fit inside the population of 24. Keeping an inactive team cost a chance to try another variation. It earned no new scores while inactive.

![The number of inactive teams changes throughout the duet. The fraction brought back to lead peaks sharply after the original order returns.](retention.svg)

The green curve averages four independently learned rules, each tested on the same 96 fresh seeds. Each red bar shows the fraction of populations promoting an inactive team after that batch. The partner switched after batches 96 and 192, without warning. An entry earned one point in a gap and lost one over the partner. Waiting scored zero.

## What did we supply?

We gave each team its highest and latest payoff. Teams could compare their own responses to the same four basis phrases. Two weighted sums decided who stayed and who came back. We supplied the inputs, the two decisions and the available places. Inertial variation, selection and retention (VSR) learned all nine weights, including both thresholds, over many practice duets. A rule earned only the payoff of the leader it chose **before** the next batch.

The partner alternated between orders **A** (1 2 3 4) and **B** (3 4 1 2). During practice a stretch lasted 14–37 batches. We froze the four [fitted rules](retention-rules.json) before testing. A new population then started with random rotations and no saved teams. The rule stayed fixed while the population learned its turns and changed its membership. We supplied no order labels, switch times, target angles or desired number to retain.

All four searches found the same three tendencies.

* Give a losing team more reason to stay when its present score has fallen far below its own best.
* Give it more reason to stay when it does something different from the new leader.
* Give an inactive team more reason to take over when the incumbent's payoff suddenly falls.

Other coefficients differed. The [protocol](retention-protocol.md) gives the exact inputs, search, costs and controls.

## How well did the population play?

The partner played A for 96 batches, B for 96 and A for 96 again. The table reports correct choices on unseen phrases. Each selected team faced 8,192 test decisions. After one batch of 32 phrases in the restored order, the population has had one opportunity to change its leader.

| On returning to A | Before feedback | After one batch | Mean over first 24 selections | After 96 |
|---|---:|---:|---:|---:|
| Ordinary inertial VSR | 47.41% | 68.12% | 89.42% | 97.72% |
| Fixed archive of six winners | 47.80% | 89.78% | 96.38% | 97.87% |
| Learned retention and recall | 46.32% | **93.51%** | **96.46%** | 98.01% |

Over the first 24 selections the learned rule gained **7.04 percentage points** over ordinary VSR (paired 95% interval +6.11 to +8.05). Its difference from the archive was only +0.08 points (−0.66 to +0.88). Its advantage over the archive was clearest at the first selection, +3.72 points (+0.74 to +6.85). Intervals resample seeds and hold the four rules fixed.

For comparison, populations given B twice before meeting A for the first time averaged 87.67% over the first 24 selections. Previous experience of A was worth 8.79 points (+7.90 to +9.71) in this comparison. The comparison population also had twice as much practice on B.

| Independent search | Mean inactive at the return | Promoted after one batch | Accuracy after one batch | First 24 mean |
|---|---:|---:|---:|---:|
| 12000 | 4.68 | 87/96 | 94.83% | 96.67% |
| 13000 | 5.54 | 92/96 | 93.37% | 96.43% |
| 14000 | 4.50 | 84/96 | 90.16% | 95.64% |
| 15000 | 3.78 | 90/96 | 95.67% | 97.09% |

### Who came back?

We [traced](trace_retention.py) the eight parameters of each returning team through the original populations. Of the 353 promotions, 341 had been among the six active parents at the end of the first A. Only 120 had led during that A. A further 26 had led during B alone. The other 207 had never led. In 194 cases the team stayed inactive after every selection throughout B.

The number inactive just before the return varied from zero to 11, averaging 4.63. Across the entire duet it averaged 3.84 places, leaving an average of 20.16 teams to play each batch. The old archive could test 24 while keeping six extra records. The new rule also uses two numbers per team, comparisons of their transformations and a separate cost to evolve the rule.

The median of six looked suspiciously familiar. The underlying search still used six active parents. We therefore changed that number without retraining the rules or changing the 24 places.

| Active parents | Median inactive at return | Learned first 24 mean | Ordinary first 24 mean |
|---:|---:|---:|---:|
| 4 | 4 | 96.39% | 89.61% |
| 6 | 6 | 96.46% | 89.42% |
| 8 | 8 | 96.66% | 88.93% |

The typical number kept followed the size of the old breeding group. The population learned a way of preserving useful members of that group. This gives no reason to think it discovered an optimal memory size.

### Did both decisions matter?

Randomly choosing the teams to keep reduced the first 24 mean to 88.90%. Under this intervention the population soon kept very few teams. We therefore repeated the comparison with a stricter control. An observer copied the **exact number of idle places and every promotion time** from the learned run. A lottery decided which eligible teams occupied those places. The alternative population still ranked them for recall. First-selection accuracy fell from 93.51% to 47.68%. This control received the original run's timing information only for diagnosis.

Keeping the rule for choosing teams and randomising promotion times gave 87.44% over the first 24 selections. The two policies made similar numbers of promotions over all fixed A → B → A trials, 553 learned and 551 random. In a separate one-step replay we removed just the incumbent's change in payoff at the return. **None of the 353 promotions occurred.**

### What does it cost?

On the **first** encounter with B, the learned rules also promoted an inactive team in 151 of 384 trials. A drop in payoff can mean a genuinely new situation. By the end of this first B, accuracy was 91.87% against 94.09% for ordinary VSR. The learned population gave up some ability to explore.

We also varied the starting order and changed it four times, at intervals of 51–125 batches. Across the three returns the first 24 mean was 94.71% for learned retention, 93.24% with the archive and 84.69% for ordinary VSR. The learned rules promoted an inactive team right after 1,111 of 1,152 returns, then only 14 times in the remaining 100,984 batches of those blocks. The rules have been tested on two recurring arrangements. Whether they can distinguish several old arrangements from a genuinely new one remains open.

## Reproduce the result

Use Python and NumPy from the repository root. The [analysis](audit_retention.py) reads the [per-block scores](retention-scores.csv). The [trace](trace_retention.py) runs the follow-up interventions and checks first selections by playing the phrases beat by beat. The [figure replay](plot_retention.py) checks the timing and occupancy against the stored records.

```sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_retention.py
python3 -B four-beats/trace_retention.py
python3 -B four-beats/plot_retention.py
```

To rerun the [rule search](retention.py) and [evaluation](evaluate_retention.py), use new paths. Evaluation reads the archived rules. The first comparison checks that refitting recreated them. The fitted rules and scores were reproduced on the original numerical stack.

```sh
python3 -B four-beats/retention.py --output four-beats/refit.json
cmp four-beats/retention-rules.json four-beats/refit.json
python3 -B four-beats/evaluate_retention.py --output four-beats/replay-retention.csv
cmp four-beats/retention-scores.csv four-beats/replay-retention.csv
```
