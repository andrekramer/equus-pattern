# Same prediction today, different response tomorrow

Two learners assign probability 1/2 to the next outcome. Both have 40 units of balanced evidence. The first has 38 in a fast bank and 2 in a slow bank. The second has the opposite allocation. Their forecasts still agree after the fast bank halves and the slow bank stays unchanged. Should both take the next training label?

Run the [exact example](tomorrow.py) from the repository root with Python 3. It uses only the standard library.

```sh
python3 changing-questions/tomorrow.py
```

## One more label

With one prior count per outcome and remaining evidence mass $B$, the prescribed update takes $p$ to $p+(y-p)g$ for label $y$, where $g=1/(3+B)$. The two possible new predictions are $g$ apart. Weighting the labels by the model's own forecast gives a value triangle of area $p(1-p)g^2$. Its square root is the R-Rule uncertainty factor multiplied by the response $g$.

For a separate assessment, draw the training and test labels independently at the same fixed true rate, either $7/16$ or $9/16$. The table gives the exact expected reduction in squared prediction error on the test label, compared with skipping the update. Both true rates give the same result.

| Fast, slow before delay | Remaining mass | Response | Area | Expected improvement | Better choice |
|---|---:|---:|---:|---:|---|
| 38, 2 | 21 | 1/24 | 1/2304 | −1/9216 | Skip |
| 2, 38 | 39 | 1/42 | 1/7056 | +5/112896 | Update |

The model with the larger response gets worse on average. A reviewer who records only the current probability and total initial evidence cannot distinguish the two cases. With equal decay rates the difference disappears. The example gives a training audit a specific question to ask about checkpoints that agree today. How do their responses to the same new evidence compare on independent outcomes?

## Two possible listeners

The first half of the example prices the loss of a distinction. A musician can wait for zero or enter for expected payoff $2(q-t)$, where $q$ is the probability of a rest and $t$ is the musician's threshold. Merging equally likely beliefs 0.20 and 0.50 costs the listener at 0.35 exactly 0.15. The listener at 0.65 waits in both cases and loses nothing.

The general proof considers two mutually exclusive nonnegative inputs, each varying continuously from silence to strength $d$. They move a neutral belief $p$ in different directions, with $p-d$ and $p+d$ both in the unit interval. A learner stores one number before learning which of the two thresholds $p-d/2$ and $p+d/2$ will be used. To keep the loss below $d/2$ on **every equally likely pair merged by the record**, a continuous encoder must put the endpoint codes on opposite sides of silence. For a single affine neuron this is equivalent to opposite signs on its two input weights. This worst-case guarantee leaves open which representations training on average loss will find.

## Proofs

The six modules are included in the normal Equus build. For a first build see the [Lean setup](../lean/README.md#check-the-general-memory-theorem). From the repository root, `python3 changing-questions/check_decision_memory.py` runs the exact example, the build and the Lean checks. Add `--advaita ../advaita-agent` to run the optional archive replay too.

To run only the [worked examples and axiom checks](../lean/CheckDecisionMemory.lean), use the following commands.

```sh
cd lean
lake build
lake env lean -DwarningAsError=true CheckDecisionMemory.lean
```

| Module | Starting points |
|---|---|
| [TriangleValue](../lean/Equus/TriangleValue.lean) | `area_eq`, `triangle_area`, `r_weight` |
| [OppositeCodes](../lean/Equus/OppositeCodes.lean) | `opposite`, `no_third`, `exclusive` |
| [DecisionMemory](../lean/Equus/DecisionMemory.lean) | `lossless_iff`, `rank_cost`, `observation_cost` |
| [TwoListeners](../lean/Equus/TwoListeners.lean) | `two_listeners`, `clip_sharp`, `neuron_iff` |
| [TwoQuestions](../lean/Equus/TwoQuestions.lean) | `four_coordinates`, `two_coordinates`, `opposite_choices` |
| [ResponseTriangle](../lean/Equus/ResponseTriangle.lean) | `response_dimensions`, `label_area`, `larger_area_can_hurt` |

## Check against the Advaita archive

The [replay](response_check.py) uses [Advaita at d55ec75](https://github.com/andrekramer/advaita-agent/tree/d55ec75865b5311c1337d99374faae5e90cc322f). From the Equus root, with Advaita in a sibling directory, compare against the [saved measurements](response_check.json).

```sh
python3 -B changing-questions/response_check.py ../advaita-agent | diff -u changing-questions/response_check.json -
```

This check uses Advaita's native half-lives of 64 and 1,024 ticks. It restores the same checkpoint for each possible label after a 64-tick gap. Across 192 distinct targets the largest absolute discrepancy between the predicted and replayed quantities was below $10^{-15}$.

For 46 targets, keeping both signed margins and only the total strength left enough uncertainty in the bank strengths to allow opposite answers about responsiveness relative to a reference of 20 units per bank. In 40 of those cases the actual predicted direction did not reverse. This ambiguity is over admissible real states. The replay checks the update equations. It does not measure whether those updates improved predictions on independent data.
