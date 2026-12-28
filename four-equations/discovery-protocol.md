# Finding the other hand · protocol

The [two-state test](escape.md) supplied a blue hand. Can two red copies produce one, keep it through a run of red and use it when blue returns? Fix the rules below before calculating the results. There is no fitting.

## One tick

Keep the original [sensor, costs and two-cue selector](escape-protocol.md). A hidden red regime has optimum $q=0.99$, a blue one $q=0.01$. Independent readings name the regime with probability 0.90. Only the scorer sees $q$. Each tick proceeds in this order.

1. Read one colour. Two consecutive readings against the selected slot switch the index. The first slot starts selected. Both slots initially give red probability $p_0=1$, with $0.99$ as a second start.
2. Keep the first hand fixed. The second occupies one of nine equally spaced angles from $\arccos\sqrt{p_0}$ (index 0) to $\pi/2$ (index 8). Start it at 0. Propose a neighbour of the **second** hand by tossing a fair coin for a step of +1 or −1, clipping at the ends. A clipped repeat still costs a trial.
3. Test the variant on the observed colour. It replaces its parent if it assigns **higher probability to this cue**. Ties keep the parent. Under **protection**, the second hand cannot be replaced while slot one acts. Make two successive trials using that same reading, each from the surviving parent. A blocked trial still counts. No proposal sees the colour or optimum.
4. Act with the selected slot after variation. Charge the realised policy $k$ the [excess control cost](forgetting-one-bit.md#one-decision) $D_{\rm KL}(k\Vert q)$ in nats before averaging over histories. The score and the draw are hidden. A cue gives one observation even when used in two trials.

The population has two stored hands, the selector index and pending bit, and room for the sign of the last accepted step. A trial uses one temporary challenger. There is no archive of past winners. The ordered space of possible actions, the meaning of the cues and the selector are supplied. The search changes a response by replacing a hand. A change of learning rate alone cannot move a certain hand under the original R-rule.

## Schedules and controls

* Run 12 ticks of blue, 12 of red and 12 more of blue. Carry the entire state through both reversals. Also start independently on 12 steady red ticks. There is no change flag.
* **Primary comparison.** Copy the protected population after the first blue block. Disable protection on one copy for just the red interval. Restore the same protection for both copies on the return. This timed intervention belongs to the experimenter. Compare survival and total return cost with identical rules outside the interval. Also test leaving protection off throughout.
* **Recall versus new search.** At the second reversal also try freezing the stored hands for the 12 return decisions, with selection still running. In another replay, replace the reserve with its initial red copy and clear its motion, then search as usual. Never reset the selector. The frozen replay tests availability alone. The reset replay gives the same trial budget to a fresh search.
* **References.** Two fixed red copies and a supplied blue hand reproduce the earlier baselines without search. For a blind comparison keep protection and replace on a fair coin instead of scoring against the cue. This still uses cues for the selector.
* **Checks on the design.** Vary the local budget to one or four trials per tick. At two trials also cross two changes. Fresh variation replaces a local proposal with a uniform grid draw with probability $1/5$. Inherited motion repeats the sign of the last accepted local step with probability $3/4$ instead of $1/2$. With no sign, use a fair step. Accepted fresh draws clear the sign. Rejections leave it alone. Compare motion on and off at the same fresh rate and protection. Repeat the main comparison at sensor accuracies 0.75 and 0.95.

## Measures

Use finite probability propagation over the sensor and proposal outcomes, merging identical states. No sampled seeds or confidence intervals are needed. Report these quantities at tick boundaries.

* **Discovery.** Count reaching the original alternative exactly ($k_{\rm reserve}=0$) and crossing to a blue majority ($k_{\rm reserve}<1/2$) separately. Record probability of ever reaching each, first passage and availability at the end of the first blue block.
* **Retention.** Among reserves meeting each criterion at the start of the red interval, what fraction meet it after every tick through the interval? Also record unconditional availability just before the return. This includes later discoveries and repairs. A majority can survive a change of angle.
* **Use.** Record the first blue-majority action, its probability on the last decision, how often the second slot acts, and total excess cost by block. Waiting counts decisions before the first hit, capped at 12. An alarm on steady red means any blue-majority action. Report the price of protection on red alongside any saving on return.

The main setting uses local variation without motion. With two local trials, the exact alternative needs at least four ticks of progress from the initial copy. Check short runs against full enumeration, the fixed references against [the original results](escape.csv) and the probability mass at every step.
