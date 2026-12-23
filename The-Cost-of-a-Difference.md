DRAFT not published on substack - for 2027 work

# The Cost of a Difference

*What must I keep in order to notice that something has changed?*

There is the darkness between two flashes of a lighthouse. And there is the darkness when the next flash fails to come.

At what point did I begin to see a difference between the two darknesses?

I remember running along the edge of the Cooley Peninsula. I could see a lighthouse and another light out in the shipping lane. Suppose I had kept an impeccable record of the time of every flash. I might still have got the number of lights wrong.

It depends on what I thought worth recording.

## One without a second

In the *Chāndogya Upanishad*, Śvetaketu returns home rather pleased with his education. His father invites him to consider a lump of clay and all the things that can be made from it. We give them different names. Pick up any one of them and what have you got in your hand?

A little further on comes the expression *ekam evādvitīyam*, “one only, without a second”. [1]

I want to see how far I can get by starting there.

I nearly wrote, “Imagine an idealised observer looking out at the world.” But there are two already. I have given the observer a world to look at and a position from which to look.

So let me begin with awareness and leave open the question of who, if anybody, owns it. That is the assumption I borrow from Advaita. By *first* I mean first in the argument. A clock would be quite an elaborate piece of equipment to have acquired at this stage.

Allow one difference to appear within the whole. I cannot say why it appears. I can ask what it would take to keep it.

## Keeping a question

Suppose the distinction is between a flash and no flash.

I can remember that I saw a flash. I can also retain the ability to recognise another one, though it may be fainter, further along the horizon or partly obscured by mist. These are quite different accomplishments.

In the second case I have learnt to let a considerable number of differences make no difference at all.

There is an economy in this, and a risk. If I disregard the bearing of the light, I may count the flashes of two quite separate lights as the irregular behaviour of one.

**To keep a distinction is to keep a question available long enough for the answer to change.**

Once I have learnt a rhythm, I can ask a more interesting question. Was there a flash *when one was due*? For that I need two things to be available together. I need what I see and what I had expected to see.

If the darkness immediately replaces my expectation of a flash, I shall never miss one.

## A little machinery

The engineer in me wants to know how little machinery would do the job.

I call the fast-changing impression $A$, for active, and the more slowly acquired expectation $N$, for normative. The norm here is simply what I have come to regard as usual. I let $A$ change with each observation. I keep $N$ long enough to make the comparison.

Take one particular place in the rhythm. Let $p$ be the probability I give to seeing a flash there. I can draw my expectation as a right-angled triangle with a hypotenuse of length one. Its other sides are $\sqrt p$ and $\sqrt{1-p}$. The perpendicular from the right angle to the hypotenuse has length

$$
r=\sqrt{p(1-p)}.
$$

I can put the two sides into a column $N$ and multiply it by its transpose.

$$
N=\begin{pmatrix}\sqrt p\\ \sqrt{1-p}\end{pmatrix},
\qquad
\rho_N=NN^{\mathsf T}
=\begin{pmatrix}
p&r\\
r&1-p
\end{pmatrix}.
$$

The probabilities of the two alternatives sit on the diagonal. The altitude inside the triangle has turned up twice, in the two places where the alternatives meet.

This is also the density matrix of a particularly simple pure quantum state. A general pure state of a two-level system allows a relative phase here. I have chosen zero phase, so the whole matrix can be reconstructed from $p$. [2]

Where, then, is the memory? It is in keeping this expectation available while a fresh impression arrives. The matrix on its own remembers nothing.

## The R-rule

Imagine the expectation as a hand on a dial. At one end I am certain of a flash. At the other I am certain of darkness. A second hand follows what I see.

The angle between the hands tells me how far the observation departs from my expectation. I let the slower hand turn part of the way towards the faster one. I call this the R-rule, the R standing for rotation.

There are two decisions here. Which way should I turn? How far should I go?

The new evidence gives me a direction. For the amount I am prepared to turn, I have been experimenting with a factor that will look familiar by now.

$$
\lambda=\eta\sqrt{p(1-p)}.
$$

The constant $\eta$ sets the pace of learning. The triangle gives me the greatest freedom to move when I am undecided and progressively less as a conviction takes hold.

One missing flash on a misty evening need hardly disturb a rhythm learnt over many nights. After a succession of missed flashes I may have to think again.

There is an awkward consequence. At absolute certainty the rule will never turn the hand at all. An observer can become so sure of the light that no amount of darkness will persuade him otherwise.

## What does a change cost?

A recent result in Euclidean tensor geometry gave me a fresh reason to look at that old square root. In this mathematics, sharing a single binary label between two points has a geometric price equal to their distance. For three points the price is half the perimeter of their triangle. [3]

Place a third copy of the label anywhere on the line between the first two. The price stays the same. Move it a little sideways and something interesting happens.

The first-order change in price is zero. The first contribution comes from the very term we so often discard when making a linear approximation.

Give me a small fixed allowance for that extra cost and ask how far sideways I can move. If the point divides a unit line in the proportions $p$ and $1-p$, the answer, to a first approximation, is proportional to

$$
\sqrt{p(1-p)}.
$$

I had arrived at this expression by asking how readily a learner should change its mind. Here it emerges from asking how far a shared distinction can extend in a new direction on a limited budget.

The theorem gives a price for sharing a label across a geometry. I have supplied the idea of using that price to regulate a change of mind. What would justify that step remains an open question.

## The other light

There is something the R-rule, applied to a single dial, will never do. However carefully I adjust my expectation of the next flash, I am still asking the same question about the same supposed light.

At some point I may look a little further along the horizon.

*Are there two of them?*

Now the bearing I had so economically discarded matters. If all I kept was a list of times, I may have to go back to the shore.

Perhaps this is where I would begin to look for agency, in the capacity to reconsider which differences are worth keeping.

And where does this leave the observer?

In the *Bṛhadāraṇyaka Upanishad*, Yājñavalkya asks Maitreyī, “Through what, O Maitreyi, should one know the Knower?” [4]

I can observe the light. With a little attention I can catch myself expecting it. I can even discover that I have spent the last few minutes trying to make one lighthouse out of two.

My little piece of mathematics has given me a way of describing how an expectation might persist and change. The expectation itself is among the things of which I am aware.

I began with two kinds of darkness. I can now say a little more about the difference between them.

I am still left with the question of what it is that knows them both.

---

## A note on the mathematics

**The turn.** Write the retained expectation as $N=(\cos\theta,\sin\theta)^{\mathsf T}$ and the active impression as $A=(\cos\alpha,\sin\alpha)^{\mathsf T}$, with both angles in the first quadrant. Then $p=\cos^2\theta$. In two dimensions the signed area $N_1A_2-N_2A_1$ is $\sin(\alpha-\theta)$. This gives a planar version of my rotor rule.

$$
\delta=\eta\sqrt{p(1-p)}\,\sin(\alpha-\theta),
\qquad
R(\delta)=
\begin{pmatrix}
\cos\delta&-\sin\delta\\
\sin\delta&\cos\delta
\end{pmatrix}.
$$

$$
N'=R(\delta)N,\qquad
\rho_{N'}=R(\delta)\rho_N R(\delta)^{\mathsf T}.
$$

For $0<\eta\leq1$ the expectation moves towards the evidence without overshooting, provided $0<p<1$ and the two directions differ. The rotation preserves the unit length of the expectation. For example, starting at $p=0.90$, a single observation of darkness ($\alpha=\pi/2$) with $\eta=0.2$ brings the estimated probability of a flash down to about $0.863$. The comparison takes place before the update. If we need a permanent record of an earlier expectation we must keep it separately.

There is a second-order quantity here too. With $\rho_A=AA^{\mathsf T}$, the mismatch is

$$
1-\operatorname{tr}(\rho_A\rho_N)=\sin^2(\alpha-\theta).
$$

For small angles it is approximately the square of the angular difference. The signed area tells me which way to turn. Squaring it gives a measure of disagreement that has lost the direction.

**The price.** Keep the unit baseline of the original triangle. Now let a third point move freely above it. Its height $y$ can vary independently of $p$, so the angle at the apex need no longer be a right angle. Applying the shared-label formula to the points $(0,0)$, $(1,0)$ and $(p,y)$ gives the additional price

$$
\Delta C=
\frac{\sqrt{p^2+y^2}+\sqrt{(1-p)^2+y^2}-1}{2}
=\frac{y^2}{4p(1-p)}+O(y^4).
$$

At a fixed interior point $0<p<1$, a sufficiently small budget $\epsilon$ therefore allows

$$
|y|_{\max}\approx 2\sqrt{\epsilon}\sqrt{p(1-p)}.
$$

The exact geometry offers a useful caution. The approximation breaks down near the endpoints. At $p=0$ or $p=1$ the exact allowance is $2\epsilon(1+\epsilon)/(1+2\epsilon)$, which is positive for every positive budget. That suggests an experiment with a learner capable of revising even a certainty. It would be a modification of the R-rule described above.

### Reading

1. *Chāndogya Upanishad*, [6.1.4](https://upanishads.org.in/u/chhandogya/p/6.1.4) and [6.2.1](https://heritage.iitk.ac.in/CHU/6.2.1?script=IAST).
2. John Preskill, [Quantum Computation, Lecture 3](https://www.preskill.caltech.edu/ph219/Ph-CS-219A-Slides-2020/Ph-CS-219A-Lecture-3-Measurements.pdf), especially the density operator of a qubit.
3. OpenAI, [Euclidean geometry in the asymptotic spectrum of tensors](https://github.com/openai/math/tree/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026), preprint, 24 November 2026, Theorem 1.1 and the discussion of shared labels.
4. *Bṛhadāraṇyaka Upanishad*, [4.5.15](https://heritage.iitk.ac.in/BRU/section/667/read?script=pa), translated by Swami Madhavananda.
