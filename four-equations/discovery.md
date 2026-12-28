# Can two red hands find and keep a blue one?

**Yes, under a simple selection rule.** Both hands start certain of red. Within 12 ticks of blue, the reserve comes to favour blue with probability **94.25%**. It reaches the exact blue hand supplied in the [earlier test](escape.md) with probability **69.58%**. Keeping a useful preference proves easier than preserving certainty.

![The two copies end the red interval with a blue majority in reserve 87.4% versus 1.7% of the time. Two ticks into blue’s return, the selected hand favours blue 76.2% versus 4.6% of the time.](discovery.svg)

## What can the population learn?

Keep one red hand fixed. Give its copy eight steps along a quarter circle from red to blue. Each tick the sensor names the favoured colour correctly with probability 90%. The [same selector](escape.py) switches slots after two consecutive contrary readings. Try two small mutations of the reserve per tick. Each tries one step in a random direction. Keep a challenger if it gives the colour just seen a higher probability. **Protecting the reserve** means blocking replacements while the first hand acts.

Both trials use the same cue. It gets no change flag, optimum or cost. We supply the action space, the cue meanings and the selector. The population discovers a response within that space. The original hand stays frozen.

Run 12 ticks of blue, 12 of red, then 12 more of blue. The optimum for red is 0.01 in blue and 0.99 in red. For each block we sum [excess control cost](forgetting-one-bit.md#one-decision) in nats over 12 decisions. We weight all possible cues and proposals, merging identical states. The [protocol](discovery-protocol.md) fixes the design.

## Finding blue

| First 12 ticks | Ever favours blue | Ever certain blue | Wait to act on blue | Cost |
|---|---:|---:|---:|---:|
| Two fixed red hands | 0% | 0% | 12.00 | 55.26 |
| Replace on a coin toss, with protection | 17.86% | 1.81% | 11.30 | 46.44 |
| Select on the cue, with protection | 94.25% | 69.58% | 6.46 | 24.37 |
| Select on the cue, always allow replacement | 97.01% | 79.86% | 5.26 | 19.50 |
| Supply blue in advance | 100% | 100% | 1.35 | 7.07 |

The first two percentages track the reserve. Wait counts decisions before the **selected** hand first favours blue, capped at 12. A blue majority means strictly more than half. On a separate 12 ticks of steady red, the protected search ever acted on a blue majority with probability 0.022%. With blue supplied in advance the chance was 9.70%. The same delay that slows recovery also filters out brief false alarms.

## What survived the red interval?

Copy the protected population after the first blue block. In one copy, allow replacement even while the reserve is idle **only during the red interval**. This intervention is timed by the experimenter. Both copies use the same rules on the return.

| Measure | Protected | Exposed during red |
|---|---:|---:|
| Blue majority at the start of red | 92.50% | 92.50% |
| Kept that majority at every tick, given it was present | 93.81% | 0.89% |
| Blue majority at the end of red, including repairs | 87.37% | 1.71% |
| Exactly blue at the end of red | 16.92% | 0.08% |
| Cost during red | 5.27 | 4.99 |
| Cost on return, search continues | 7.38 | 21.67 |
| Cost on return, search frozen | 11.34 | 51.93 |
| Cost on return, reserve reset and search continues | 23.83 | 23.83 |

**What did memory buy?** Protection cost 0.285 extra nats on red and saved 14.282 on blue’s return. With search frozen, the selector can use only what survived. Erase the reserve instead, leave the selector bits intact and resume search. The difference disappears. Both copies select the reserve an average of 10.61 times on return.

The always-on policies give a second comparison. Protection throughout costs 37.02 nats over all 36 decisions. Allowing replacement throughout costs 42.31. It wins on first discovery and loses on the return. The size of the benefit depends on how often a colour comes back.

## Why did exact certainty disappear?

At the start of red, 63.13% of reserves were exactly blue. Of those, **23.45%** stayed exactly blue at every tick through red under protection. The first contrary reading can still change the active reserve while the selector waits for confirmation. At the blue endpoint either local trial can move it towards red. The chance of staying put through both is just $1/4$. With protection disabled throughout the gap, uninterrupted survival from that endpoint has probability $(0.1+0.9/4)^{12}$.

**Exploratory check after the main run.** Pause replacement while confirmation is pending too. The reserve can now improve only on blue cues, so exact blue is permanent by construction once found. It was found in 79.51% of first blue blocks. Red cost rose from 5.27 to 6.28 nats and return cost fell from 7.38 to 6.58. This rule assumes the reserve will keep the same job.

## Does the search rule matter?

With protection throughout, inherited motion gives the last successful local direction a 75% chance of being proposed again. Fresh variation draws uniformly across the grid on one trial in five. It can jump directly to an endpoint.

| Trials per tick | Variation | Found exact blue in first block | Blue majority just before return | First cost | Red cost | Return cost |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Local | 4.72% | 40.37% | 38.07 | 2.86 | 13.97 |
| 2 | Local | 69.58% | 87.37% | 24.37 | 5.27 | 7.38 |
| 4 | Local | 98.19% | 88.81% | 15.00 | 5.00 | 7.18 |
| 2 | Local with motion | 92.28% | 94.32% | 19.23 | 5.80 | 7.29 |
| 2 | Fresh and local | 87.04% | 70.02% | 17.84 | 4.45 | 9.81 |
| 2 | Fresh and local with motion | 94.69% | 71.05% | 16.14 | 4.57 | 9.63 |

Motion helped on the first run of blue and made the red reversal more expensive at both fresh rates. The fixed red anchor makes the roles asymmetric. In the [follow-up with both hands learning](roles.md#how-long-do-the-jobs-last), inherited motion made opposite certainties more common, but the two hands kept their roles for less time.

In the main comparison, protection also lowered return cost at 75% and 95% sensor accuracy, saving 10.40 and 14.39 nats respectively. Starting at 0.99 with the 90% sensor saved 12.93 nats. Costs exclude the work of search.

## Reproduce

From the repository root with Python 3.9 or later, run

~~~sh
python3 -B -m unittest discover -s four-equations
python3 -B four-equations/discovery.py | diff - four-equations/discovery.csv
python3 -B four-equations/plot_discovery.py | diff - four-equations/discovery.svg
~~~

The [program](discovery.py) produces the [results](discovery.csv). The [chart](plot_discovery.py) runs the same transitions one tick at a time. The [tests](test_discovery.py) check short histories by enumeration and recover the earlier fixed-hand results.

* The main rows use `start=1.0`, `accuracy=0.9`, `trials=2` and `fresh=inertia=0`. Compare `protected` with `open_gap`. The `open` policy allows replacement throughout. The extra check is `hold_pending`.
* `first`, `gap` and `return` are consecutive blocks. `steady` starts from scratch. `frozen` and `reset` replay the return separately. In `frozen` the trials column identifies the preceding search budget. No new trials are made.
* `zero` means red probability zero in the reserve, `majority` a reserve favouring blue and `action` the selected hand favouring blue. `ever_acted` records at least one such action. `end` measures the last tick. Divide `kept_majority` in the gap by `end_majority` in the first block for conditional survival. The same convention applies to `kept_zero`.

[Back to Four Equations](README.md#work-in-progress)
