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

## Can a population learn when to come in?

The [Equus pattern](equus-pattern-post.txt) suggests a *universal explorer*. Lift a signal into a larger space. Turn while moving with inertia, building up pairs of position and tendency. Map the result back down to an action. Could intelligence emerge in a population of these transformations? The consequences of acting could teach the population which turns to keep and how one turn should influence another.

In the example we supplied the two angles and the rule for hearing them. The next experiment would let the learner discover how to play the duet.

Give the partner a four-beat phrase of nods and winks. In the next bar the partner leaves a gap for each nod and plays through each wink. Reward a well-timed entry, charge for an interruption and give zero for waiting. Let the learner hear what the partner played only after choosing. Later, without warning, have the partner use the gestures in a different order, taking beats three and four before beats one and two. Then restore the original arrangement.

Let a few explorers try different turns and carry different amounts of motion forward. Allow one explorer's output to steer another's next turn. Let the outcome of the duet change which transformations are used again. Give the learner no target angles or labels for the two arrangements.

Compare with a delay line and a general recurrent learner given the same memory, training examples and computation. Count the cost of trying extra candidates. Test separately what happens when all turns are identical, when motion stops as soon as the input stops, and when explorers can only contribute independently to the final vote. Score missed entries, interruptions and time to recover on fresh phrases.

The telling intervention is to **exchange the tendencies between explorers while leaving their positions and the present output alone**. Can we predict which later entries will change? If independent turns work just as well, the case for interaction weakens. If the delay line learns both arrangements as readily, the task has demonstrated the value of memory and leaves the advantage of rotation open.

## Check the result

The [Lean proof](lean/Equus/FourBeats.lean) covers the state after two beats (`halfway`), the recurrence (`four_steps`), the reply to an arbitrary phrase (`echo`) and the sharp memory bound (`memory`). The learning experiment is still open.

After the [first-time setup](lean/README.md#check-the-general-memory-theorem), run the following from the repository root.

```sh
cd lean
lake build Equus
```
