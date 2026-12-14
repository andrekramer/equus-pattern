# The extended Equus theorem

*What did the learner forget, and what did it never get to see?*

Andre Kramer, with AI

![A white horse in the saffron robes of an Advaita philosopher sits beneath a banyan tree, contemplating his reflection in the river.](images/advaita-philosopher.png)

Towards the end of [The Equus Pattern](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/equus-pattern-post.txt) I left myself with an awkward question. Suppose an agent gradually changes its mind about what counts as doing well. A year later, could it tell how far it had travelled?

The software architect in me has a ready answer. Keep the old scoring function under version control.

Fine. What am I going to run it on?

Let’s leave its standards alone for a minute. Can I even tell you which way it’ll vote after a short silence?

## A change of mind in silence

In my [Advaita Agent experiment](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/changing-questions/README.md#1-what-changes-during-silence), the learner went from **yes to no** while I told it absolutely nothing.

The fast bank of evidence favoured yes. The slow bank favoured no. The fast bank had the edge, but its evidence faded more quickly. Given time, the slow bank won.

Call their signed margins *f* and *s*. The sign of *f + s* gives me today’s vote. Can I use that sum to predict tomorrow’s?

Swap the margins between the banks and the sum stays exactly the same. Now it’s the evidence for no that fades quickly. The learner sticks with yes.

Advaita keeps both margins. If I can read them, I can log the contrast *f − s* alongside the sum and [predict which way the vote will go](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/lean/Equus/Advaita.lean#L14-L43) after a spell of silence. 
If the reviewer gets only **one pooled reading before the delay**, no amount of disk space will help. With known, unequal decay rates and no new evidence, two pooled readings at distinct known times suffice to recover both margins.

## Equal in what respect?

I called the pattern Equus as a nod to the one-trick pony. I’m going to take a second liberty with the name and play on *equal*.

Two histories can be equal as far as my log is concerned. Were they already equal as far as my instruments were concerned?

Here’s the first part of what I’m calling the **extended Equus theorem**. Suppose a later question calls for yes when a score is positive and no when it’s negative. At zero I’ll accept either answer.

> A record lets me answer every allowed question correctly for every possible history **if and only if** no two histories with equal records require opposite answers to the same question.

Same record, same question, same answer. That takes care of one direction. For the converse, look at all the histories consistent with the record. Say yes if any of them requires yes, and no otherwise. The condition rules out a compulsory yes and a compulsory no on the same record.

That’s the [whole argument](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/lean/Equus/Observation.lean#L31-L64). It works for any way of making a record. Finding those histories might be quite a job. Two of them can be enough to disprove a claim.

If the observations were equal, the distinction was **unobservable** through that interface. If the observations differed and I gave them the same entry in the log, I **forgot** a distinction I could have kept.

## How much memory would put it right?

I describe the Equus loop as *Sense → Lift → Retain → Squeeze*. The [original theorem](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/lean/Equus/Dimension.lean#L55) said how much I had to retain if I could observe the whole history and start from scratch. With linear scores and continuous memory I needed one real number per independent score. I’d now like to allow for a limited instrument and a log format I’m stuck with.

Let *x* range over all histories of a fixed length with real entries. I’ll use three matrices.

- *Ox* is everything the instrument lets me observe.
- *Ax* is the archive I already keep. It must be obtainable by taking linear combinations of the observations.
- *Bx* gives the scores for a finite list of possible later questions, one weighted sum per question.

I know the list in advance. You choose the question afterwards. I can supplement the fixed archive with real numbers calculated from *Ox* alone, while it’s available. They must vary continuously with the observation. The calculation can be nonlinear and the decoder can use any rule it likes.

The kernel of a matrix is the set of changes it can’t see. That gives us two useful spaces of score differences.

- **U = B(ker O)** contains all the ways the scores can change while the observation stays the same.
- **T = B(ker A)** does the same job for the archive.

Anything invisible to the instrument is invisible to the archive, so *U* lies inside *T*. Here’s the equality.

> **Missing = unobservable + forgotten**
>
> dim T = dim U + dim(T/U)

We’re counting independent ways the scores can vary. In the quotient *T/U*, two score changes count as equal if the difference between them could arise with no change in the observation.

That’s familiar linear algebra. The interesting bit is what the last term buys me.

> **The minimum extra memory needed to preserve everything observable about the scores is exactly dim(T/U) continuous real coordinates.**
>
> **I can design a record that guarantees every original yes-or-no answer if and only if dim U = 0 and I have at least that much extra memory.**

By “preserve” I mean that whenever the enlarged records are equal, the scores can differ only by something in *U*. Keeping the entire observation would leave just that much uncertainty.

To calculate the total missing dimension, put the rows of *B* underneath *A* and see how much the rank goes up. Do the same with *O* to get the unobservable part. Subtract to get the forgotten part. If every row of *B* is already a linear combination of rows of *A*, the old archive will do nicely. We checked [the split and the minimum](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/lean/Equus/Observation.lean#L97-L250) in Lean, a proof assistant.

## The microphone packs up

In the [birdsong example](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/two-pitch-changes.md) you hear two successive pitch changes, *a* and *b*. Did the pitch rise overall? Was the second change greater than the first? The scores are *a + b* and *b − a*.

This time the microphone cuts out after the first change. It picked up *a*. To complete a thoroughly unsatisfactory afternoon, you’ve lost the recording.

Suppose you’d kept *a*. By choosing the unheard *b* large enough in one direction or the other, I can still make both answers yes or both answers no. So what on earth was the point of keeping it?

Subtract the second score from the first.

> (a + b) − (b − a) = 2a

You knew **exactly how far apart the two scores were**, and which was the larger if they differed. The unheard note could move them up or down together. It couldn’t alter that gap.

There’s the [mixed case](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/lean/Equus/Observation.lean#L252). Two dimensions missing, one unobservable, one forgotten. A single number would have saved everything the microphone could tell you about those scores, even though it couldn’t settle either question.

## Why can’t I squeeze it into less?

Treat changes in *U* as zero. What’s left of the score vector can be calculated from the observation. With the archive held fixed, it can vary in *d = dim(T/U)* independent directions. Choose a basis starting with those directions. Save those first *d* coordinates. The archive already determines the rest.

Could I get away with fewer when *d* is positive? Pick *d* histories that give zero in the archive and whose scores give one independent direction apiece in the quotient. Draw a unit sphere in the space spanned by those histories. If you try to keep fewer than *d* continuous numbers, the [Borsuk–Ulam argument](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/lean/Equus/Antipodes.lean) gives you two opposite points with exactly the same memory. Their scores differ in something the instrument could see. If *U* is zero, at least one of the original questions requires opposite answers.

So even a very ingenious nonlinear encoder has to live with that pair.  Drop continuity and you could pack the answers to finitely many **answerable binary questions** into a single integer. That trick can’t encode a continuum of distinct observable score vectors exactly.  How many bits you’d need at a given accuracy is a separate problem.

## Back to the old scoring function

In [Reflect](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/changing-questions/README.md#2-can-a-reviewer-change-the-standard), another Advaita experiment, a learner has to work out whether a signal has changed or its sensor has started inverting the readings. It can pay for a reference check. We compared a policy that plans ahead with one that insists on regular checks.

In [one run](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/changing-questions/reflect.json), the planner won on the original score, which charged for prediction errors and checks. Suppose I also care how long each policy was confidently wrong about the cause.

In the recorded run the sensor inverted. The planner spent less time confidently wrong. The very same readings could have come from a change in the signal itself. In that case the advantage goes to the rechecker.

Give those mistakes a small penalty and the planner still wins either way. Give them enough weight and **the verdict turns on which explanation is true**. The [observation log](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/changing-questions/README.md#3-what-should-a-reviewer-save-before-the-truth-is-known) alone can’t settle that.

Changing what I value has changed what I need to find out.

## What goes in the log?

Suppose I can verify the cause and timing later. I’d keep the original scores. Then, for each cause, I’d jot down when just one policy was confident of it and which policy it was. Where they agreed, their contributions cancel.

There’s a neat [converse](https://github.com/andrekramer/equus-pattern/blob/ecba0ce08412b0e68bd7c19816fac0285506ad3d/lean/Equus/Advaita.lean#L55-L83). Move the supposed change a step later. If the gap in confident mistakes shifts against the planner, only the planner was confident of that cause at the earlier step. If it shifts the other way, only the rechecker was. Any log that can give the exact gap for every possible report must preserve those disagreements somehow.

## Two things I’d like to try next

### AI safety

Remember the contrast *f − s*? Put it back alongside the sum and the learner can ask itself **“If I heard nothing more before I had to act, would I vote the other way?”**

I’d give two versions of the learner the same budget for independent checks. One checks when it’s unsure. The other can also use a predicted reversal to **ask for independent evidence before acting**, even when it’s confident now. Would spotting that hidden disagreement catch more mistakes for the same money?

### Values as opposites

In my shorthand for Equus, *2ᴺ* evokes a large space of possibilities and *2N* suggests keeping things in pairs. There’s a lovely snag here. If I take a score and its exact opposite, *v* and *−v*, the second costs me no extra memory at all. It adds no rank.

Now take the nuisance of interrupting someone unnecessarily and the harm of failing to interrupt when it mattered. Those concerns can pull a decision in opposite directions. I can also do badly on both in the course of a day. If all I keep is a weighted total, how will I reconsider the weight I gave each? I’d like to know how a learner might discover for itself that these two things are worth keeping apart.

---

I’d still put the scoring function under version control. I’d add one question to the code review.

*Could yesterday’s rules give opposite verdicts on two histories that look exactly the same in this log?*
