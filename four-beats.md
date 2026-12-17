# Four beats and two turns

*Work in progress · 17 December 2026*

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

### Could today’s hidden tension become tomorrow’s belief?

I ask two listeners the same two questions. Both give me a probability of $1/2$ for each. One silent beat later they give me opposite answers to the second question, each with complete confidence. What did I miss?

This time I take the two turning pairs themselves as the scores $a,b$, before averaging their positions. Draw them as arrows from the same origin. The triangle they make has a signed area. I’ll call twice that area divided by $T$ the *tension*.

$$
\tau=\frac{\operatorname{Im}(\overline a b)}{T}
=\frac{\operatorname{Re}(a)\operatorname{Im}(b)-\operatorname{Im}(a)\operatorname{Re}(b)}{T}.
$$

I measure from $a$ to $b$, so a quarter turn anticlockwise gives positive tension. The real part of $\overline a b$ gives the same dot product as before. Its imaginary part supplies exactly what we dropped in the complementarity bound. Since $|\overline a b|^2=|a|^2|b|^2$,

$$
p(1-p)=\left(p'-\tfrac12\right)^2+\tau^2.
$$

Equivalently,

$$
(2p-1)^2+(2p'-1)^2+(2\tau)^2=1.
$$

At fixed $p$, the R-rule factor $\sqrt{p(1-p)}$ is the radius of a circle. The two coordinates are the displacement of $p'$ from half and the tension. **Today’s two readings tell me the size of the tension. They can leave its sign hidden.**

Now let $a$ turn through 45° and $b$ through 135°, with the same retention $\rho>0$ and no new input. The second arrow gains a quarter turn on the first. The product $\overline a b$ is multiplied by $i\rho^2$ and $T$ by $\rho^2$. The real part of $i\overline a b$ is $-\operatorname{Im}(\overline a b)$. The common factor $\rho^2$ cancels and the minus sign in the formula for $p'$ gives us

$$
\boxed{p'_{t+1}=\tfrac12+\tau_t}.
$$

| Scores today | $p_t$ | $p'_t$ | $\tau_t$ | $p'_{t+1}$ |
|---|---:|---:|---:|---:|
| $(1,i)$ | $1/2$ | $1/2$ | $+1/2$ | $1$ |
| $(1,-i)$ | $1/2$ | $1/2$ | $-1/2$ | $0$ |

So I know how far tomorrow’s belief will be from half. To know which way it will go, I need the sign of today’s tension.

In the first row the arrows end up pointing in opposite directions. In the second they coincide. Neither listener has heard anything new. I can ask how surprised a listener is when the partner finally plays a note. The tension was there during the silence.

The [Lean proof](lean/Equus/Complementarity.lean) follows the two turning pairs. The gap example above uses a fixed reference $(1,y)$, so it asks a different question. We would still have to test how well either reading predicts what the partner will do.

### A use for Hamilton’s numbers?

I can write the two duals, each a position and a tendency, as one quaternion $q=a+bj$. In Hamilton’s notation the two rows above become $1+ij$ and $1+ji$, since $ji=-ij$. A change of order reverses the tension while leaving both of today’s readings alone.

Divide $q$ by $\sqrt T$ to put it on the unit sphere in four dimensions. The three readings $(2p-1,2p'-1,2\tau)$ give a point on the ordinary sphere. Up to a choice of axes this is the [Hopf map](https://nilesjohnson.net/hopf-articles/Lyons_Elem-intro-Hopf-fibration.pdf). A common turn of both arrows disappears in this projection. Their relative turn survives.

There is a trade-off. Hamilton’s notation makes the order easy to see. It could also obscure how little we needed for the proof. Two arrows and a relative quarter turn did the job. Building quaternion multiplication into the learner could add complexity and supply the very structure we hoped it would discover. With the same four real numbers to keep, would it help a population learn which changes of order matter on unfamiliar phrases?

This is a question about representation and learning. I make no claim about quantum mechanics.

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

### Could the population learn how much inertia to preserve?

A rotor carries a tendency from one beat to the next. A team can also pass on some of the direction in which its turns and retention rates have been changing. The first kind of inertia acts while we play. The second acts while we learn.

In the [order-change experiment](four-beats/switch.md#did-inertia-help-adaptation) we chose how much of that direction to pass on. We tried a fixed weight of $0.7$ and we tried zero. Both populations kept their rotors turning. We found little evidence that inheriting the direction helped the population adjust faster.

Suppose the partner gradually gives more weight to the third cue and less to the first when deciding whether to leave the first gap. A change that helped me yesterday might help me again today. Now let the weights take steps of the same size, with the direction decided each time by a toss of a coin. **How much of yesterday’s direction would I want to keep?**

For 2027 I’d like to let inertial VSR learn a rule that uses recent payoffs to decide how much search momentum to pass on to the next generation. We could freeze the rule after practice and try it on fresh duets with steady drift, random steps, abrupt changes and returns to an old arrangement.

How much would the population earn compared with one using no momentum and another using the best fixed weight found in practice? Give all three the same phrases, the same rule for recalling teams and the same number of chances to play.

If the learned rule helps, try shuffling the sequence of momentum weights it chose. Does it matter *when* the population decides to persist?

## Opposites and duals

*A possible representational scheme for Equus.*

A nod and a wink are opposites if I ask “Should I come in?” If I ask “Did the partner give me a cue?” they count on the same side. The question makes a difference to what I need to keep.

**Opposites give a difference its sign. A dual lets that difference have a history.**

Look at the first pair halfway through the bar. A unit nod has left it at $(0,1)$ and a unit wink at $(0,-1)$. I see the same position in both cases. One more silent turn takes the first to a negative position and the second to a positive one. The two coordinates of the dual are position and tendency. Either tendency can survive a moment of silence.

Could the listener discover which features to put on opposite sides? Suppose we give it the following capacity.

$$
\underbrace{N}_{\text{Sense}}
\longrightarrow \underbrace{M}_{\text{Lift}}
\longrightarrow \underbrace{2N}_{\text{Retain}}
\longrightarrow \underbrace{N}_{\text{Squeeze}}
$$

Lift the inputs $x_t$ into a temporary workspace $h_t=\Phi(x_t)$ with $M$ coordinates. We could start with random connections or a familiar geometry. We can choose $M$ freely. The shorthand $2^N$ fits the special case of one coordinate for every subset of the inputs.

For each pair $i$, let the learner try two ways of pooling activity in that space. With nonnegative features and weights, the little matrix gives us a signed difference and a total.

$$
a_{i,t}=u_i^\top h_t,\qquad b_{i,t}=v_i^\top h_t,\qquad
H\binom{a_{i,t}}{b_{i,t}}
=\binom{a_{i,t}-b_{i,t}}{a_{i,t}+b_{i,t}}.
$$

Let the difference drive a rotor in its own two-dimensional subspace of the retained state.

$$
\binom{q_{i,t+1}}{p_{i,t+1}}
=\rho_i R_{\theta_i}\binom{q_{i,t}}{p_{i,t}}
+\binom{a_{i,t}-b_{i,t}}{0}.
$$

Here the second coordinate $p_i$ carries a tendency from one beat to the next. The sum above measures activity on this beat. In a simple environment we could read out just the $N$ positions $q_i$. The other coordinates could influence the next answer without appearing in this one.

Some pairs could lie idle. Others might have to share an input. In the duet itself we used two pairs for one signed input and averaged their positions for one reply. The proposed $2N$ is a choice of capacity.

This suggests a question in the spirit of [Ashby’s requisite variety](https://ashby.info/Ashby-Introduction-to-Cybernetics.pdf#page=108). Once the workspace has gone, can the listener still tell apart the histories that [call for different replies](lean/README.md#the-theorem)?

Independent rotors could advance in parallel between cues. Whether that saves time once we count the lift and the search is open. We supplied the opposites and the rotating planes in Four Beats. Could a population learn which differences matter to its future actions, and discover the planes in which to carry them?

### An optional global field

**Could the population learn how much variety to preserve?**

Suppose several rotors have found much the same way of responding. That may pay well while the partner keeps playing the same way. How many of them can we afford to have doing the same job when the rhythm changes?

We could let each rotor carry on turning under its own inertia and give the population a common influence on how those turns evolve. One possibility is a soft repulsion. Let $d_{ij}$ measure the distance between rotors $i$ and $j$ and give a proposed arrangement a cost

$$
V=\lambda\sum_{i<j}\frac{1}{\epsilon+d_{ij}^2},
\qquad \epsilon>0,\quad \lambda\geq 0.
$$

Nearby pairs cost more. At $\lambda=0$ the field is off. We could measure distance between rotational planes, or play the same phrases to the rotors and compare their replies. Two different turns can sound alike to the listener.

There is a reason to allow some rotors to coincide. In the [changed order](four-beats/switch.md#why-change-the-number-of-turns), one exact solution uses turns of 45°, 135°, 90° and 90° with no damping. Four beats after a unit nod the first two contribute $-1$ each and the other two contribute $+1$ each. **The second 90° turn earns its place by doing exactly what the first one does.**

[Repulsion has also been tried in neural networks](https://proceedings.neurips.cc/paper/2018/hash/177540c7bcb8db31697b601642eac8d4-Abstract.html). The question for Equus is whether the population could adjust the strength of the field as it plays. We could let the consequences of later choices decide when to encourage different replies and when to allow agreement. We have yet to test whether that helps more than a fixed field or leaving it off altogether.

### What guides the next turn?

In a [one-step replay](four-beats/retention.md#did-both-decisions-matter) we asked the recall rule to ignore just the change in the leader’s payoff when the original order returned. **None of the 353 promotions took place.** The teams were still there. The fall in payoff gave the population a reason to try one of them again.

That reminds me of [Bohm and Hiley’s account of active information](https://casinoqmc.net/local_papers/bohm_hiley_kaloyerou_1986.pdf#page=6). A ship supplies the power for its voyage. A radio signal can guide its course. I am borrowing an analogy here. I make no claim about quantum mechanics.

A [droplet bouncing on a vibrating bath](https://thales.mit.edu/bush/wp-content/uploads/2021/04/Bush-AnnRev2015.pdf#page=4) leaves waves behind. At the next bounce the local slope of the water depends in part on earlier bounces and helps steer the drop.

**Could a population shape the field that guides its own search?** In the duet so far, a team sitting out has to come back into play to lead. What if its remembered way of responding could already influence which variations the active teams try? We could give two populations the same teams to recall and let just one use them to steer its search. Which would find its way back sooner?

## Inertial Idealism

*A possible synthesis.*

Suppose I am the listener. Given the state I am in now, what should I expect to hear next?

Markus P. Müller starts [Algorithmic Idealism](https://mpmueller.net/aid/) with the subject's present state. In one model he uses Solomonoff induction to assign chances to possible next states. Taking that as an ideal, I wonder how a listener with limited memory might learn which regularities to expect.

**Locality.** Suppose the pitch moves up or down one semitone on every beat. I know how far the next note can be from this one. If a fresh toss of a fair coin decides the direction, the last step gives me no clue which way the next one will go.

**Inertia.** Suppose the step size stays the same and the player continues in the previous direction three times out of four. Now it pays to remember which way the pitch was moving. I could learn that tendency by counting continuations and reversals.

What if the tendency itself turns? In a larger space we might try

$$
v_{t+1}=\rho R_\theta v_t+\epsilon_t,\qquad
z_{t+1}=z_t+v_{t+1}.
$$

Here $z$ is a position, $v$ a tendency to move, $R_\theta$ a turn and $\epsilon$ a small variation. What persists may be the angle of the turn. Hearing just one coordinate, I might miss it.

That brings me back to the little matrix. Could a population learn a lift in which a regularity becomes easy to see, keep several ways the phrase might continue, and use them to form one expectation about the next beat?

The tendency to persist is an extra assumption. Locality alone gives us no such guarantee. In the duet we supplied the rotating pairs. The [retention experiment](four-beats/retention.md) gives us a reason to ask this question. Whether a listener could discover the lift for itself, and what inertia would contribute, remain open.

### What can the listener forget?

In [Müller's bit model](https://mpmueller.net/aid/), each new self-state adds one bit to the previous string. Read the string back to any earlier length and you recover the state at that point. Müller points out how much memory this gives the subject.

**Could we retain the regularities of our history without retaining the history itself?**

Try these two phrases from the same note. Each arrow is a step of one semitone.

$$
\uparrow\ \uparrow\ \downarrow\ \uparrow
\qquad\qquad
\uparrow\ \downarrow\ \uparrow\ \uparrow
$$

I finish on the same note, moving up. In each phrase I continued once and reversed twice. If I keep the note, the last direction and those two counts, I can update my estimate of how often the player continues. I can no longer tell you which phrase I heard. Ask me which way the second step went and the difference matters again.

One possible Equus model would take the subject's present state $S_t$ to be the whole population of transformations, including the inactive teams, their records and the learned rules for retention and recall. What survives of a past duet might be a tendency to anticipate the next beat and a way of responding to it.

There is still a gap. In our duet the partner supplies the next gesture and scores the reply. We can describe how the listener changes given an experience $e_{t+1}$,

$$
S_{t+1}=F(S_t,e_{t+1}).
$$

To make this a model of Algorithmic Idealism we would also have to say how the present state alone assigns chances to possible next states, and show in what sense that rule provides a universal method of induction. The four beats leave both questions open.

## A question for 2027

**Could what looks like memory in the smaller space be geometry in the larger one?**

Suppose all I can see is the shadow of a point moving round a circle. On each beat the point turns through the same angle $\theta$. Its shadow moves to and fro along a line.

$$
z_t=e^{i(\phi+t\theta)},\qquad x_t=\operatorname{Re}(z_t)=\cos(\phi+t\theta).
$$

Take the first rotor in the duet. With $\theta=\pi/4$, four turns give $e^{i\pi}=-1$. Halfway through, the nod and the wink both cast a shadow at zero. One arrived from the right and the other from the left. Which way will the shadow go next?

If I know the angle, I can answer from the last two shadows.

$$
x_{t+1}=2\cos(\theta)\,x_t-x_{t-1}.
$$

On the line I keep the present position and the previous one. In the plane I keep the two coordinates of the point **now**. Either way I carry two numbers. What changes is how I represent the past.

The tension gives us another example. Start with two scores of positive total squared length and put $d_t=p'_t-1/2$. On each silent beat of the 45° and 135° duet with common positive retention, the relative quarter turn gives

$$
(d_{t+1},\tau_{t+1})=(\tau_t,-d_t).
$$

So after two silent beats $p'_{t+2}=1-p'_t$. Once I have two successive readings in the silence I can continue the sequence for as long as the silence lasts. [Classical linear systems theory](https://underactuated.mit.edu/sysid.html) gives us a way to find such equivalent descriptions. We can use them as controls when we ask what a population can discover from payoff alone.

[Müller](https://mpmueller.net/aid/) asks what I should expect next given my present state. [Hoffman, Singh and Prakash](https://pubmed.ncbi.nlm.nih.gov/26384988/) ask what it pays an organism to perceive. Here is a question we could try with Equus.

**Given only the shadows, could a learner discover a space in which the motion becomes simple?**

We could hide several rotors and let the listener hear only a mixture of their projections. This time we would supply neither the pairs nor the turns. Could the listener predict a phrase starting at unfamiliar phases? With the same allowance for memory, how well would it do against a listener that simply kept recent samples?

The two descriptions of the circle give the same predictions. A good forecast alone would leave the geometry open. Could we find a pair of coordinates in the learner, hold the shadow still at zero and reverse its tendency? Which of the later replies would change?

### Which agreements survive learning?

**Could the significance of a representation lie as much in how it can change as in what it currently represents?**

There is an overlap here between AI safety and shadow projection. In [Same prediction today, different response tomorrow](changing-questions/tomorrow.md#one-more-label), two learners both give the next outcome a probability of $1/2$. They still agree after a delay. Give them the same new label and one moves further than the other. In that example the update improves one learner's expected score on independent evidence and makes the other's worse. What would a safety review miss if it recorded only today's predictions?

In the duet even the meaning of *agree* depends on what we listen for. Try 50°, 85°, 95° and 130° in place of the [four turns with two 90° rotors](#an-optional-global-field). With no damping, the two teams make the same 64 choices on the 16 unit-strength phrases in the changed order. Listen to the strength of the reply and you can tell them apart.

The circle poses a harder problem. The nod and the wink share a shadow for an instant. The rotor and the listener keeping two successive shadows can agree **on every beat**. Even reversing the tendency has an equivalent operation on the stored shadows.

Write the point as $(x_t,p_t)$. Turning back one beat gives $x_{t-1}=\cos(\theta)x_t+\sin(\theta)p_t$. So reversing $p_t$ while holding $x_t$ fixed amounts to replacing the previous sample by

$$
x'_{t-1}=2\cos(\theta)x_t-x_{t-1}.
$$

At zero I simply change the sign of the previous sample. Both descriptions will play the same reversed motion. That test alone leaves the geometry open.

For 2027 I would like to try **one more lesson**. Start with two listeners that agree on every beat of the tune. Give both the same unexpected note and one opportunity to learn. How do their predictions change on fresh phrases? Does the difference help either listener when the original tune returns?

If we translate the update exactly along with the coordinates, the two descriptions must still agree. That gives us a control. The open question is whether the learning rule each listener actually uses preserves that agreement, and what we would need to know today to anticipate a difference tomorrow.

## Check the result

The [Lean proof](lean/Equus/FourBeats.lean) covers the state after two beats (`halfway`), the recurrence (`four_steps`), the reply to an arbitrary phrase (`echo`) and the sharp memory bound (`memory`).

The [complementarity proof](lean/Equus/Complementarity.lean) checks how the same matrix relates the two readings. The [first experiment](four-beats/README.md#scope-and-reproduction) tests the fixed-order duet. The [second experiment](four-beats/switch.md#reproduce-the-experiment) changes the order twice. The [third experiment](four-beats/retention.md#reproduce-the-result) learns which teams to keep and when to bring them back. The [proof of the limit for two turns](lean/Equus/TurnIdentification.lean) is in the same Lean build.

| Lean theorem | What it establishes |
|---|---|
| `forced_turns`, `no_half_swap` | Exact play forces the two diagonal turns in the first order. Two equal-weight rotors cannot play the second order exactly. |
| `turn_total`, `phase_rule` | The turn preserves the total squared length and exposes the relative phase. |
| `complementarity`, `endpoints` | The two readings satisfy the bound, and both extremes are attainable. |
| `tension_identity`, `tension_sphere` | The signed area completes the R-rule identity and turns the complementarity bound into an equality. |
| `silent_products`, `next_beat` | With common positive retention, the 45° and 135° turns carry today’s tension into the next silent beat’s difference reading. |
| `opposite_tensions` | Both rows of the tension table hold for every common positive retention. |
| `r_rule_max`, `triangle_max` | The greatest scaled displacement is the R-rule gain and agrees with the value triangle. |
| `gesture_values`, `reply_entry` | The three rows of the gesture table are exact. The half-threshold choice follows from the four-beat reply. |

After the [first-time setup](lean/README.md#check-the-general-memory-theorem), run the following from the repository root.

```sh
cd lean
lake build Equus
```
