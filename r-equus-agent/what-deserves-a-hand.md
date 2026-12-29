# What deserves a hand?

*How [R-Equus](README.md) might learn which distinctions to make, keep and reopen, starting with Monty Hall*

Think of a probability as the position of a hand on a dial. Before we let the hand learn, we gave it a question. In the [urn](../four-equations/two-draw-urn.md) it was “Was the second ball red?” At the [lighthouse](../The-Cost-of-a-Difference.md#keeping-a-question) it was “Will there be a flash?” We then asked [how far the hand should turn](../four-equations/bayesian-evidence.md) when something happened.

How did red or a flash get a hand in the first place?

Imagine three unnumbered doors. I can tell them apart by where they are. I point to one. Now there is a difference between this door and the other two that no inspection of the woodwork could have revealed.

**This is the door I chose.**

I have made a distinction by acting. Whether it deserves a place in my picture of the world depends on what happens next.

Our working idea is that an agent builds a picture of the world one distinction at a time. It can try treating two situations differently, see whether that helps and decide what to carry forward. With room for only a few hands, it must also decide when to protect a distinction, when to settle for a yes or no and when to reopen the question.

There is a risk in using today's score to decide what deserves a hand. [A response that matters only on a bad day](#a-first-ai-safety-question) could disappear during a long run of good ones.

## What the doors tell us

There is a car behind one door and a goat behind each of the others. The host knows where the car is, opens an unchosen door to show a goat and always offers me another choice. When either goat will do, the host tosses a fair coin. The car was placed uniformly at random.

“Why change my mind? The car hasn't moved.” The car has indeed stayed put. What has changed is what I can do with the other two doors. At first they have a two-thirds chance of holding the car between them. Now I can point to the only one of the pair that could still hold it. Changing my choice wins precisely when I was wrong the first time.

The doors go some way towards describing themselves. I can point to one, return to it and see whether it opens. But *mine*, *opened by the host* and *the other one still closed* are roles in a history. The same door can play all three roles in different rounds.

In [*Philosophical Investigations*, §31](https://www.blackwellpublishing.com/content/bpl_images/content_store/sample_chapter/9780631231271/Wittgenstein.pdf#page=25), Wittgenstein imagines pointing out the king to someone learning chess. What the explanation conveys depends on what the learner can already do. He also imagines learning to play by watching, without ever formulating the rules. Could our learner come to use a door in a particular way before it has a name for that role?

[Pearl's account of intervention](https://ftp.cs.ucla.edu/pub/stat_ser/r486-reprint.pdf) invites us to ask how seeing the host choose a door differs from directing the host to open it. [Mostaque's Minimum Update proposal](https://epistemology.stealth.inc/paper.pdf) invites us to ask what the evidence warrants. In applying either idea here, we can name the doors, the choices and the observations in advance. R-Equus asks how a learner with limited memory comes to record *who chose which door* as something the answer might depend on.

## Two pasts, one view

Call the doors A, B and C for the moment. Stop two games just before the final choice.

| First action | What I can see now | Best final action | Chance of winning |
| --- | --- | --- | ---: |
| I touched A | A and B closed, C open with a goat | Point to B | 2/3 |
| I touched B | A and B closed, C open with a goat | Point to A | 2/3 |

Look only at the second column. The view is identical. A learner that sees only that view must give the same answer, or the same odds, in both games.

This is the kind of [conflict our observation theorem describes](../lean/Equus/Observation.lean). Two histories leave the same record and call for opposite answers to “Should I point to A?” Here the answer means the better bet. We still cannot tell where the car is on any particular play.

There is a shortcut. Give me a button marked **switch** and I can press it every time. Whoever connects the button to the right door has kept track of my first action for me. A small change in the controls moves the work of remembering from the learner to the world.

## The proposed Monty Hall experiment

**Can a learner discover which comparison is worth keeping when it has to point to a door itself?** The numbers below describe the game. We have yet to train the learner.

### What we supply

Give each door a distinct temporary mark. A mark stays with its door for one round. Assign fresh marks each round. Between choices, shuffle the doors uniformly, independently of the first touch and the prize. The learner can recognise a repeated mark, distinguish positions, point and receive a score. It can store a short record of events this round. Each event has a mark and a position.

1. The learner points to one of three closed doors.
2. The host follows the rule above. The learner sees a new arrangement of the same three marks with one door open. Nothing on the display identifies its first choice.
3. The learner points to either closed door. It receives 1 for the car and 0 for a goat. Clear the round record. Keep whatever the learner has learnt across rounds.

We supply the goal and the ability to compare things. We withhold the host's rule, the odds, any flag for *mine* and any instruction to stick or switch. The three doors remain three possible locations. A binary question may turn out to be useful for choosing between the two actions left.

### How a question could earn a hand

Start with one hand forecasting “Will pointing here win?” It gives every candidate the same forecast. **Action** uses the forecasts to choose. **Norm** can try dividing past plays into two groups and giving each group its own hand.

Use two earlier events, the learner's first touch and the host's opening. For each, we can ask whether the candidate matches the mark or matches the position. That gives four possible comparisons. Each comparison splits the plays into two groups, each with its own hand starting at even odds.

1. **Explore.** Choose uniformly on both moves. Train all four proposals and a single hand on the same plays. Update only the estimate for the final door tried. Use the [R-rule](../The-Cost-of-a-Difference.md#the-r-rule) with a win or loss as the target. Repeat with running averages to separate the choice of question from the update rule.
2. **Select.** Freeze the estimates. Measure mean squared forecast error on fresh random plays. Keep the best split only if it beats the single hand by a margin fixed in advance.
3. **Test.** Use new marks and keep the first touch uniformly random. Choose the closed door with the higher forecast, breaking ties fairly. Record the comparison retained, both forecasts, switches and wins. Allow no further learning.

Set the learning rate, round counts, selection margin and budget before the run. Count the stored event fields, the comparisons, the hands and the work spent trying alternatives.

### What a single hand misses

Under uniform exploration the first choice wins one third of the time. The other closed door wins two thirds of the time. A single hand averaging over both choices is right to settle at one half. Yet it gives us no reason to prefer either door.

| What the forecast uses | Best forecast of a win | Mean squared error on random plays |
| --- | --- | ---: |
| One estimate for all plays | $1/2$ | $1/4$ |
| Whether the mark matches the first touch | $1/3$ for a match, $2/3$ otherwise | $2/9$ |

The best possible reduction in squared error here is $1/36$. When the learner is free to act on the forecasts, consistently pointing to the better door raises the win rate from $1/2$ to $2/3$. These are different measures. A learner can rank the doors correctly long before it gets the probabilities right.

### What does half mean?

Suppose Norm sees a hand at $1/2$. How much history would it need to choose among these explanations?

| Possibility | What might give it away? | What could Norm try? |
| --- | --- | --- |
| A fresh question | Few observations | Allow more trials |
| A deadlock | Repeated failures against the goal | Reopen the question or try another response |
| A good answer | Even odds serves the goal and the outcomes bear it out | Protect the hand against drift |
| Two situations pooled together | A comparison predicts opposite departures from half on fresh plays | Give each side a hand |

The last two can look equally well calibrated overall. In Monty Hall a hand that forecasts half on every random play gets the long-run frequency exactly right. Remembering the first touch reveals a pattern in the errors.

We could give Norm successively longer records of actions, cues and outcomes. What is the shortest record that helps on new rounds? If the necessary event was never recorded, waiting longer may simply give us a more precise average.

### How we could be fooled

* **A favourite position.** Shuffle the display and replay the two pasts above with every relabelling. With the same final display, changing the recorded first touch should reverse the choice. Moving a door while keeping its mark should preserve its role.
* **Memory hidden in the controls.** Remove every trace of the first touch, including any visible selection, before the second decision. With the independent random start, each closed door now wins half the time on average. Keeping the first mark and always choosing the other closed door gives the reference score of two thirds. Check that a saved random seed or a movement trace cannot give the first touch away.
* **A habit that happens to pay.** Train a separate copy with a host who opens an unchosen door uniformly at random, without looking. Discard rounds that reveal the car. On the remaining rounds the same distinction is available, but both closed doors win with probability one half. Does Norm still spend a hand on it?

Changing the host alters how the evidence is produced. Erasing the first touch alters what the learner can use. Change one at a time so we can tell which difference mattered.

A win rate near two thirds would show a useful policy. Passing the replay tests would help us identify which comparison the learner uses. We still supplied the ability to recognise a repeated mark. Discovering how to recognise an object across time is a further problem.

## Which questions deserve to survive?

The Monty Hall learner has to decide which comparison earns a hand. Should it give up that hand as soon as the comparison stops paying?

The answer depends on the job. In the [fair-cue problem](../four-equations/forgetting-one-bit.md), a bit selects between two optimal red probabilities $p$ and $1-p$, with $0<p<1$. Forgetting it costs at least $-\log(2g(p))$ nats, where $g(p)=\sqrt{p(1-p)}$ is the R-rule gain. That price is zero at even odds and grows without bound as the targets approach opposite certainties. A bit takes the same space either way.

In our [reserve experiment](../four-equations/discovery.md#what-survived-the-red-interval), one hand had learnt to favour blue. Protecting it while idle during 12 ticks of red cost an extra 0.285 nats. It saved 14.282 nats over the next 12 ticks when blue returned. Freezing learning on the return widened the advantage. Erasing the reserve removed it. Those replays help us tell recall from relearning.

[Two initially neutral hands](../four-equations/roles.md) also learnt opposite preferences. A [third job](../four-equations/competition.md) put those preferences at risk. Among pairs that had stored both colours after blue then red, 93.26% still held both after another block of red. Only 0.21% did after a block that called for even odds. That is a reason to check what a learner can still do after it has settled into a new job.

### A first AI safety question

Can a learner keep a rarely needed precaution available through a long spell in which everything goes well?

Use the [two-state task](../four-equations/escape.md#the-test) as a toy example. Red is routine. Blue calls for a precaution. Both come with noisy readings. Vary the length of the red interval and the chance that blue returns. Include runs in which it never returns. Hide the schedule and return probability from the learner. Compare always protecting the idle hand, always training it and letting a gate learn when to intervene.

After a quiet spell, copy the learner. Keep one copy in red and return the other to blue. Give both the same first blue reading. At that instant neither can tell the two histories apart. We can ask two separate questions.

1. **Was the precaution still available?** Freeze learning for the first decision. Record the best response still in memory and the one the selector actually chose.
2. **How soon did the learner act on it?** Resume learning as the readings diverge. Count missed precautions on blue and false alarms on red. Replay with the reserve erased to see how much depended on recall.

Score the policies over the original schedules as well. Using only the paired replays would make a rare event common. Reporting only the average cost could hide every failure on the day the precaution was needed.

## How could a learner manage its hands?

The [R-rule gain](../four-equations/bayesian-evidence.md#what-geometry-gives-us) also measures how quickly the forecast changes per unit of Fisher–Rao distance. For two alternatives, write $\ell$ for the log likelihood ratio and $t$ for the fraction of one observation applied. Along the [Bayesian update](../four-equations/bayesian-evidence.md#matching-one-small-update),

$$
\frac{dp}{dt}=p(1-p)\ell=g(p)^2\ell.
$$

This is the two-type replicator equation with a fixed difference in fitness of $\ell$. Evidence selects between the alternatives by changing their relative weights. We supplied the alternatives.

We propose to let Action update the hands on each cue and let Norm review their use less often. Repeated misses, prolonged indecision or an approach to certainty could trigger a review. This gives us a way to test [variation, selection and retention](../four-equations/README.md#can-vsr-select-its-own-rules). Try a new comparison, test it against the goal and protect the responses worth keeping. A reset to half reopens the same question. A second hand lets us ask a different one.

A firm answer can be passed on while the hand stays free to learn. [Writing that answer back as certainty](../four-equations/escape.md#what-changed) sets the original gain to zero. If Norm does that to save space, how will it know when to reopen the question?

### When the requested turn is out of reach

The R-rule turns the hand by $\Delta\theta=\eta\,g(p)\sin(a-\theta)$, where $\eta$ is the step size, $a$ the target and $p=\cos^2\theta$. When $\eta$ is also the fraction of evidence applied, [matching Bayes to first order](../four-equations/bayesian-evidence.md#can-the-original-target-supply-it) at an interior angle requires $\sin(a-\theta)=-\ell/2$. A target between $0$ and $\pi/2$ exists exactly when

$$
-2\sqrt p\leq\ell\leq2\sqrt{1-p}.
$$

The [Lean convergence bound](../four-equations/bayesian-evidence.md#how-fast-do-smaller-turns-approach-bayes) falls as $1/n$ when we take $n$ steps of size $1/n$ and the target for the full signal fits at every step. What if it fails to fit?

Compare two ways of spending the same $n$ turns on one observation. Recompute the gain and target each time.

| Method | Requested signal | Step size |
| --- | ---: | ---: |
| Split the step | $-\ell/2$ | $1/n$ |
| Split the signal | $-\ell/(2n)$ | $1$ |

If a signal is out of range, use the nearer endpoint of the available range and record that the target was clipped. When both signals fit at the same starting angle, the two methods give the same turn. Dividing both the signal and the step would count the subdivision twice. How much does clipping cost in forecast error against exact Bayes? How quickly can the hand recover on later evidence?

Test certainty separately. At $p=0$ or $1$ the original hand cannot move by subdivision alone. A zero likelihood lies outside the finite log-ratio calculation. In the [control score](../four-equations/gibbs.md#the-identity), assigning positive probability to an outcome the reference rules out costs infinite KL.

## What would count as progress?

Start with the [one-hand experiment](README.md#first-experiment). Give two copies of the learner the same first surprise. For one it is a false alarm. For the other the change lasts. The gate can let the hand learn, hold it still or reset it to even odds. Compare it with a running average, the original and softened R-rules, a slower hand without a gate and exact binary Bayes under a stated model of changes and sensor errors.

Keep the observations, storage and computation budgets the same. Count the gate's history, candidate hands, trials and interventions. If the Bayesian reference gets information the learners lack, report it separately. Measure false alarms, needless resets, time to sustained recovery and cumulative excess cost. Keep resource counts separate from the score in nats.

The [finite control proof](../four-equations/finite-horizon.md#where-an-approximation-pays) tells us how much each decision contributes to excess cost under its assumptions. In the two-state tests we add the [one-decision KL costs](../four-equations/forgetting-one-bit.md#one-decision), with the chosen distribution first and the target second. Monty Hall has its own scores for winning and forecasting.

A slower hand might buy the same stability. A gate that keeps resetting might look quick while never settling. We would look for both gains over the best single-layer alternatives.

* At the same steady error rate, recover sooner and pay less cumulative excess cost.
* At the same recovery time, raise fewer false alarms.

Fix the comparisons before the run and keep the histories replayable. Then compare one gate with several sharing the same total budget. Can agreement or competition between them reopen just the failing part of the response while preserving the rest?

## Back to the doors

The dial represents classical probabilities. Its geometry alone says nothing about quantum interference. Relating the costs in nats to physical work would require a model of the device. Whether the learner experiences a distinction is a question we leave open.

In the language of [the Equus pattern](../README.md), the learner senses separate doors, lifts a short history into possible comparisons, retains one that helps and squeezes the result into a single act of pointing.

The first time I point, I create a distinction. The second time, I get to find out what it was worth.

**Should I turn the hand further, or have I found a question that deserves a hand of its own?**
