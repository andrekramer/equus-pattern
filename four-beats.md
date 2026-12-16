# Four beats and two turns

*Work in progress · 16 December 2026*

A nod means “come in” and a wink means “wait”. Can you give me those cues a bar early? Here is a listener that keeps two pairs of numbers. Halfway through the bar, the pairs average to zero for either gesture. Two beats later the listener can still tell which cue you gave.

## A bar of music from the little matrix

Let *n* and *w* be the strengths of a nod and a wink. Only one can be active at a time. The difference and sum are

$$
H\binom{n}{w} =
\begin{pmatrix}1&-1\\1&1\end{pmatrix}\binom{n}{w}
=\binom{n-w}{n+w}.
$$

A [single neuron](changing-questions/tomorrow.md#two-possible-listeners) can use the first row to put the gestures on opposite sides of silence. For these exclusive gestures $n+w=|n-w|$. We could reconstruct the second answer from the first. Where could a genuinely independent second number come from?

**Let the matrix act again, this time on what survived the last beat.** The normalised matrix $R=H/\sqrt2$ turns a pair through 45°. The matrix itself takes two numbers to two numbers. The lift comes when we send one signed gesture $x=n-w$ into two pairs. Start both at rest. Each pair holds a position and a tendency to move. Turn the first by 45° per beat and the second by 135°, using $R$ and $R^3$. After each turn add the new gesture to each first coordinate. Read out the mean of those two coordinates. The second coordinate of each pair now carries something of earlier gestures into the next turn.

Here is a unit nod followed by silence, with no damping. Put $c=1/\sqrt2$.

| Beats since the nod | First pair | Second pair | Output |
|---:|---:|---:|---:|
| 0 | $(1,0)$ | $(1,0)$ | $1$ |
| 1 | $(c,c)$ | $(-c,c)$ | $0$ |
| 2 | $(0,1)$ | $(0,-1)$ | $0$ |
| 3 | $(-c,c)$ | $(c,c)$ | $0$ |
| 4 | $(-1,0)$ | $(-1,0)$ | $-1$ |

Halfway through, even the **average of the two complete pairs** is zero. A wink would have left the same average, with the two tendencies exchanged. Two beats later the replies are opposite. What matters is **which tendency belongs to which turn**. Pool the pairs at beat two and the reply disappears.

## A four-beat reply

Give each turn a retention factor $0<\rho\leq1$. From rest, play any four signed gestures, then leave four beats free. The reply repeats the phrase in order with every sign reversed and every strength multiplied by $\rho^4$. Let a negative reply tell the player to enter and a positive one to wait. A nod is still an invitation, but now you can give it a bar early. The [Lean calculation](lean/Equus/FourBeats.lean) gives a simple rule for the output $y$ on any stream.

$$
y_{t+4}=x_{t+4}-\rho^4 y_t.
$$

A four-slot delay line can therefore do the same job. Each beat it reads the oldest output, applies the rule above and replaces that slot with the new output.

Suppose the listener chooses which reply beat to ask about only after the phrase. The four scores are the original gestures multiplied by $-\rho^4$, so the [score matrix has rank four](lean/README.md#the-theorem). For arbitrary real inputs, continuous storage and exact signs with either answer at zero, [four real coordinates are necessary and sufficient](lean/Equus/FourBeats.lean). The turns use precisely that many.

## One evolving state, one choice

The listener can keep the whole phrase in motion and still make just one choice on this beat. I think of a probability here as the listener’s **subjective belief about a particular question**. The question determines how to read the state. The reward for a well-timed entry and the cost of interrupting determine how sure the player needs to be.

Suppose the population keeps $N$ pairs of position and tendency. We can write those $2N$ real values as $N$ complex numbers. For one question, let the population contribute to two complex scores $a,b$. How it learns to form them is open. Here we can check exactly what happens once we have them.

Set $T=|a|^2+|b|^2>0$. Read the first score’s share of the total, then ask a second question about the difference between the scores. The same rotation $R$ gives both the difference and the sum, each scaled by $1/\sqrt{2}$, and preserves $T$.

$$
p=\frac{|a|^2}{T},\qquad
p'=\frac{|a-b|^2}{2T}.
$$

These are two readings of **the same state at the same instant**. The prime labels a change of question.

### Where the R-rule enters

Let $\phi$ be the relative phase, the argument of $a\overline b$. Expanding the square gives

$$
p'=\frac12-\frac{\operatorname{Re}(a\overline b)}{T}
   =\frac12-\sqrt{p(1-p)}\cos\phi.
$$

At fixed $p$, the **greatest possible distance of the second reading from half** is $\sqrt{p(1-p)}$. There is the uncertainty factor from the [R-rule](https://github.com/andrekramer/chevron/blob/main/r-rotor.txt). If one score vanishes the factor is zero and $p'=1/2$ regardless of phase.

| Direct reading $p$ | Lowest $p'$ | Highest $p'$ |
|---:|---:|---:|
| 0.50 | 0 | 1 |
| 0.80 | 0.10 | 0.90 |
| 0.90 | 0.20 | 0.80 |
| 1 | 0.50 | 0.50 |

Take $a=\sqrt p$ and $b=\sqrt{1-p}$ for the low end. Reverse the sign of $b$ for the high end. Squaring the bound $|p'-1/2|\leq\sqrt{p(1-p)}$ gives the complementarity relation

$$
(2p-1)^2+(2p'-1)^2\leq1.
$$

With learning rate $\eta\geq0$, the R-rule gain $\lambda=\eta\sqrt{p(1-p)}$ is therefore the greatest possible value of $\eta|p'-1/2|$ at that $p$. The [value triangle](lean/Equus/TriangleValue.lean) gives the same number by multiplying the square root of the perfect cue’s area by $\eta$. This is an identity for the scalar gain. Choosing to use it to control a learner’s turn remains a modelling decision.

### Why the listener needs a reference

A nod and a wink of equal strength produce opposite signed replies. Squaring $y$ alone would make them indistinguishable. Keep a fixed reference of one and use $(a,b)=(1,y)$. Now it is the **difference** reading that we use as the listener’s belief that the partner will leave a gap.

$$
p_{\rm gap}(y)=\frac{(1-y)^2}{2(1+y^2)}
              =\frac12-\frac{y}{1+y^2}.
$$

| Earlier gesture | Signed reply $y$ | Direct reading $p$ | Belief in a gap $p'$ |
|---|---:|---:|---:|
| Nod | $-1/3$ | 0.90 | 0.80 |
| None | $0$ | 1 | 0.50 |
| Wink | $1/3$ | 0.90 | 0.20 |

Choosing $\rho=1$ and gestures of strength $1/3$ recovers the beliefs in [A difference to whom?](a-difference-to-whom.md). Both gestures attain the extremes in the 0.90 row above. The unit reference sets the scale. Beyond $|y|=1$, stronger replies bring the belief back towards half. To test whether these beliefs are calibrated we would have to compare them with the gaps the partner actually leaves.

If the player enters only above half, the choice is exactly the one we started with. For every $\rho>0$, the reply $y=-\rho^4 x$ gives $p_{\rm gap}>1/2$ exactly when $x>0$. A player who insists on 90% would wait through all three cues. Either way, the population can carry on evolving after the choice.

## Can a population learn when to come in?

The [Equus pattern](equus-pattern-post.txt) suggests a *universal explorer*. Lift a signal into a larger space. Turn while moving with inertia, building up pairs of position and tendency. Map the result back down to an action. Could intelligence emerge in a population of these transformations? The consequences of acting could teach the population which turns to keep and how one turn should influence another.

The first [inertial VSR experiment](four-beats/README.md) gave each team random turns and retention rates. With only the payoff for entering or waiting, **62 of 64 two-rotor teams passed the choice test**. Their median unsigned turns across all runs were 45.01° and 134.98°. Scoring the rotors separately gave one pass. Selection without search momentum also gave 62 passes, and a four-tap delay line passed all 64 times.

The surprise was how little of a gesture the listener had to return. One team got 99.80% of unseen beats right while returning about 13% of the strength. The [new proof](lean/Equus/TurnIdentification.lean) explains why. With two equally weighted rotors, always making the right first entry for arbitrary real continuations forces the two diagonal directions and a common retention. Any positive common retention preserves the sign. When we rewarded strength as well, 55 of 64 runs reproduced the signed echo to within 0.01 on the whole input box.

### What happens when the partner changes the rhythm?

The partner used the gestures in the order **1 2 3 4**, then **3 4 1 2**, then **1 2 3 4** again. We gave no warning. Each team still got just one total score for playing 32 phrases. An entry that used to earn a point could now cost one.

There was a snag. In the second arrangement the cues from two beats ago and six beats ago both have to invite entry. The cue from four beats ago must cancel. [Two equally weighted turns cannot do that exactly](lean/Equus/TurnIdentification.lean). Four turns can. So we let teams of four try, still without telling them any angles.

The [order-change experiment](four-beats/switch.md) separated two questions. **Can the population adapt?** Yes, especially if it keeps trying large changes as well as small ones. **Does it remember?** After playing the changed order it recovered the original about as quickly as a population meeting it for the first time. In 256 fresh runs, inheriting a direction of change across generations did little for the speed of either adjustment.

Then we gave the population a simple memory. We kept a random sample of six past winners. Every generation two of them tried again in place of two new variations. Nobody labelled them by the order they had played. On returning to the original order, the inertial population went from 47% correct before feedback to 88% after one batch. In 187 of the 256 runs the winner was exactly a team that had won the first time round.

**An answer can stop being useful without having to disappear.** The population still had to play to find out which answer worked today.

### Who is worth keeping?

We supplied the rule for keeping past winners. Could the population learn which losing transformations were worth keeping and when to bring them back?

In the [next experiment](four-beats/retention.md) we took away the separate archive. A team could sit out, but it still occupied one of the 24 places. That meant one fewer variation could play. We gave each team a record of its best and latest payoff and a way of comparing its transformation with another's. That left two decisions. Who should stay? Who should play next?

Four independent searches learned much the same thing. A team that had done well and was now losing stood a better chance of staying if it did something different from the new leader. A sudden fall in the leader's payoff could bring an inactive team back.

When the original order returned, **353 of 384 populations put an inactive team in charge after one batch. In 207 cases that team had never led before.** On fresh phrases the new leaders across all trials got 93.51% of the choices right. Keeping the same number of teams by lottery and calling them back at exactly the same times gave 47.68%.

There was a clue to what the population had remembered. Of the 353 teams brought back, 341 belonged to the group of active parents at the end of the first arrangement. With four, six or eight parents the median number sitting out at the return was four, six or eight. A whole group could survive losing its place at the front.

### Retention itself can be learned

At the start of the duet the listener had to remember a gesture for four beats. Now the population has to remember a way of responding through a spell when it is losing. A rule that saved only past winners would have passed over those 207 teams.

That gives *retain*, one of the four strokes of the [Equus pattern](equus-pattern-post.txt), a second role. It is part of how the population learns, and it can itself be learned.

We [supplied the information and the form of the two decisions](four-beats/retention.md#what-did-we-supply). Across many practice duets, inertial variation, selection and retention (VSR) learned how much weight to give each piece of information. We then fixed those weights. Each fresh population still had to discover its own turns and decide which teams to keep and when to bring them back.

The lottery showed that it mattered *who* stayed. [Timing mattered too](four-beats/retention.md#did-both-decisions-matter). Once the partner returned to the original order, the population got 96.46% of the choices right over the first 24 selections. With random timing for bringing teams back, it got 87.44% right.

I take this as **experimental evidence for a candidate learning mechanism in this duet**. We have tried only two recurring arrangements. How far the result carries, and how much it owes to inertia, remain open.

Keeping those alternatives cost the population some chances to try new turns. It learned the changed order a little less well the first time round. A fall in payoff can be a reason to try an old answer again. How do you tell whether you have been here before?

The turns in each team still cooperate through their common score. What changes if one explorer's output can steer another's next turn? We could **exchange the tendencies while leaving the positions and the present output alone**, then predict which later entries will change. A fair comparison with independent turns, a delay line and a general recurrent learner would have to count the extra storage and work as well as the number of phrases played.

## Check the result

The [Lean proof](lean/Equus/FourBeats.lean) covers the state after two beats (`halfway`), the recurrence (`four_steps`), the reply to an arbitrary phrase (`echo`) and the sharp memory bound (`memory`).

The [complementarity proof](lean/Equus/Complementarity.lean) checks how the same matrix relates the two readings. The [first experiment](four-beats/README.md#scope-and-reproduction) tests the fixed-order duet. The [second experiment](four-beats/switch.md#reproduce-the-experiment) changes the order twice. The [third experiment](four-beats/retention.md#reproduce-the-result) learns which teams to keep and when to bring them back. The [proof of the limit for two turns](lean/Equus/TurnIdentification.lean) is in the same Lean build.

| Lean theorem | What it establishes |
|---|---|
| `forced_turns`, `no_half_swap` | Exact play forces the two diagonal turns in the first order. Two equal-weight rotors cannot play the second order exactly. |
| `turn_total`, `phase_rule` | The turn preserves the total squared length and exposes the relative phase. |
| `complementarity`, `endpoints` | The two readings satisfy the bound, and both extremes are attainable. |
| `r_rule_max`, `triangle_max` | The greatest scaled displacement is the R-rule gain and agrees with the value triangle. |
| `gesture_values`, `reply_entry` | The three rows of the gesture table are exact. The half-threshold choice follows from the four-beat reply. |

After the [first-time setup](lean/README.md#check-the-general-memory-theorem), run the following from the repository root.

```sh
cd lean
lake build Equus
```
