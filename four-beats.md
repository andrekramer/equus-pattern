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

In the example we supplied the two angles and the rule for hearing them. The next experiment would let the learner discover how to play the duet.

Give the partner a four-beat phrase of nods and winks. In the next bar the partner leaves a gap for each nod and plays through each wink. Reward a well-timed entry, charge for an interruption and give zero for waiting. Let the learner hear what the partner played only after choosing. Later, without warning, have the partner use the gestures in a different order, taking beats three and four before beats one and two. Then restore the original arrangement.

Let a few explorers try different turns and carry different amounts of motion forward. Allow one explorer's output to steer another's next turn. Let the outcome of the duet change which transformations are used again. Give the learner no target angles or labels for the two arrangements.

Compare with a delay line and a general recurrent learner given the same memory, training examples and computation. Count the cost of trying extra candidates. Test separately what happens when all turns are identical, when motion stops as soon as the input stops, and when explorers can only contribute independently to the final vote. Score missed entries, interruptions and time to recover on fresh phrases.

The telling intervention is to **exchange the tendencies between explorers while leaving their positions and the present output alone**. Can we predict which later entries will change? If independent turns work just as well, the case for interaction weakens. If the delay line learns both arrangements as readily, the task has demonstrated the value of memory and leaves the advantage of rotation open.

## Check the result

The [Lean proof](lean/Equus/FourBeats.lean) covers the state after two beats (`halfway`), the recurrence (`four_steps`), the reply to an arbitrary phrase (`echo`) and the sharp memory bound (`memory`).

The [complementarity proof](lean/Equus/Complementarity.lean) checks how the same matrix relates the two readings. The learning experiment is still open.

| Lean theorem | What it establishes |
|---|---|
| `turn_total`, `phase_rule` | The turn preserves the total squared length and exposes the relative phase. |
| `complementarity`, `endpoints` | The two readings satisfy the bound, and both extremes are attainable. |
| `r_rule_max`, `triangle_max` | The greatest scaled displacement is the R-rule gain and agrees with the value triangle. |
| `gesture_values`, `reply_entry` | The three rows of the gesture table are exact. The half-threshold choice follows from the four-beat reply. |

After the [first-time setup](lean/README.md#check-the-general-memory-theorem), run the following from the repository root.

```sh
cd lean
lake build Equus
```
