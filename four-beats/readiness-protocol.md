# When does responsiveness become a liability?

## Predictions before the fresh runs

The [false-alarm comparison](false-alarm.md) puts the lasting fraction needed to justify immediate selection at 24.32% after 96 A and 96 B, and 26.16% after 72 A and 120 B. For just the first panel those figures are 48.78% and 47.78%. Test **one quarter** over 24 panels with the same four frozen rules. Expect holding to win at 10% and ordinary selection at 50%. Estimate the crossing with uncertainty and show the contrast at 25%. Treat the first panel as a separate horizon.

## Fresh histories

Use the [same forks](false-alarm-protocol.md) on 384 new seeds for each schedule, 610000–610383 and 620000–620383 respectively. Run both regardless of the first result. Each history gets one surprise batch of A. Compare ordinary learned selection with keeping the incumbent for just one selection. For each choice, branch after that identical surprise into 24 batches of A (lasting) or 24 of B (brief). Hold the practice, surprise, future phrases and proposal draws paired. At each of the 24 steps measure the leader on the same 8,192 unseen beat decisions per seed before playing the next training batch. Save the first panel and total, plus the actual leaders’ total training errors.

Let G be errors saved by ordinary selection if A lasts, L its extra errors if B resumes, both per 100 test beats. Let p be the chance A lasts given the surprise. Price each error on a lasting continuation at d and each on a brief one at f. The expected saving is

$$p d G - (1-p) f L.$$

When G and L are positive the crossing is $fL/(dG+fL)$. Compare (f, d) of (1, 1), (2, 1) and (1, 2). These are prices on all errors in the respective continuations. No separate charge for changing leader. Compare with the first panel under equal prices. Average fits within each seed, then resample whole paired seeds 20,000 times per schedule (NumPy generator seeded with 1123 and 1124 respectively). Report 95% percentile intervals conditional on these fits.

## Can a listener revise its readiness?

Give an outer learner a decision at each surprise. It can allow ordinary selection or hold once. Only its memory carries across fresh populations. It sees **one bill after each choice**, the sum of the 24 chosen leaders’ training errors times the applicable price. The balanced batches make this computable from the ordinary payoffs. Under unequal prices the bill can indirectly convey information about the outcome. No alternative bill, test score, branch label, prevalence, phase boundary or break-even estimate enters the learner.

Compare two memories. One keeps all previous bills and one keeps the most recent 48 opportunities, including both actions. Try unobserved actions first. With both actions observed, choose the cheaper sample mean with probability 0.9, the other with 0.1. Break ties fairly. Run each fit separately. Freeze these choices before the new runs.

* In steady environments draw independent futures with p of 5%, 10%, 20%, 25%, 30%, 40%, 50% or 65%. Measure how often the listener allows ordinary selection over the last 128 opportunities. Compare full-run test costs against always allowing and always holding. Repeat 25% with both unequal prices.
* In changing environments use three blocks of 128 surprises each, 5% → 65% → 5% and the reverse. Keep equal prices. Compare readiness in the first and last 32 opportunities after each change. For a useful reversal look for increased readiness after a rise and decreased readiness after a fall. Separately ask whether that pays over all 384 opportunities against each fixed choice and cumulative memory. Count exploration and adjustment costs from the start.

For each schedule randomly permute the 384 histories without replacement in each of 512 replays. Use independent draws for order, future and action, paired across comparisons, with shared histories and futures across fits. These are randomisations of the same two banks. They measure behaviour on these histories and do not enlarge the independent sample. Report both schedules and both directions even if readiness moves the right way but costs more. No tuning or extra runs chosen by the outcome.
