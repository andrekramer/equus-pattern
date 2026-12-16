# A difference to whom?

*A nod, a wink and what an AI might learn tomorrow*

Andre Kramer, with AI

Here’s the little matrix I keep coming back to.

$$
H=\begin{pmatrix}1&-1\\1&1\end{pmatrix}
$$

Feed it two numbers and out come their difference and their sum. Feed it the probabilities of no and yes, in that order, and the sum is always one.

Seems a waste of a perfectly good row.

Plot the answer. If the probability of yes is *p*, the point *(1 − 2p, 1)* can move left or right, but it stays one unit above the origin. There’s the height of my triangle.

We’re playing a duet. Will you leave me a gap to come in on the next beat? I put it at fifty-fifty.

You nod. I’m up to 80%. Had you winked I’d have been down to 20%.

![Two triangles share a vertical side of length one. From a starting belief of 50%, a nod gives a signed area of +0.30 and a wink gives −0.30.](images/a-change-of-mind.png)

Join the origin to my old and new positions. Half the base times the height is ½ × 0.6 × 1, or 0.3. Count an anticlockwise turn as positive and a clockwise turn as negative. For any move from *p* to *q*, the [signed area is exactly *q − p*](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/TriangleValue.lean#L20-L35).

Suppose a nod and a wink are equally likely. On average the two signed areas cancel.

I’d still quite like to see your face.

## How far should I turn?

In [the R-Rule](https://andreruler.substack.com/p/the-r-rule-geometry-of-a-minimal) I pictured an agent turning under the influence of what it wanted and what the world required of it. I used **√(p(1 − p))** to let uncertainty influence the size of the turn.

Draw the [same change of belief](https://andrekramermsc.substack.com/p/how-far-should-a-learner-turn) another way. Take the square roots of the two probabilities as the coordinates of the tip of an arrow. Its length is always one. At fifty-fifty it points at 45°. Your nod turns it through about 18.4°.

That tells me how far I’ve turned. Why did I want to look?

## What’s a nod worth?

Gregory Bateson described information as [“a difference which makes a difference”](https://faculty.washington.edu/jernel/521/Form.htm). I’d like to add two words. **To whom?**

Give me a point for coming in on cue and dock me one for interrupting your solo. Waiting scores zero. At fifty-fifty I might as well wait. After a nod I stand to gain 0.8 − 0.2, or 0.6 of a point on average. After a wink I’ll wait. Half the time I get the nod, so seeing your face is worth 0.3 of a point to me.

Put somebody in my seat who wants to be 90% sure before risking an interruption. A nod’s as good as a wink. They’ll sit through both.

Go back to the first drawing. Replace my old belief with the listener’s threshold *t*. The signed area *q − t* now tells me which side of a decision I’m on.

Let’s vary that threshold and plot what the listener gains by seeing the cue. I’ll keep two points between success and failure, awarding 2(1 − *t*) for a good entry and deducting 2*t* for a bad one.

![Expected gain plotted against the listener’s threshold. The cue makes a triangle from 20% to 80% with area 0.09. A perfectly reliable cue makes the larger triangle with area 0.25.](images/what-the-cue-is-worth.png)

Another triangle. Read off the height for a particular listener. The area, weighting all thresholds equally, is the [variance of the possible forecasts](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/TriangleValue.lean#L98-L114). Weather forecasters have a close relative of this picture in their [Murphy diagrams](https://arxiv.org/abs/2311.18258).

A perfectly reliable cue gives the largest triangle. For any starting probability *p*, the base is one and the peak height is 2*p*(1 − *p*). So the area is *p*(1 − *p*).

Take the square root. There’s my [R-Rule factor](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/TriangleValue.lean#L116-L130) again. It still leaves me to decide how much I mind interrupting you.

## How much of the tune must I remember?

On New Year’s Day I did what a software architect does when he’s a bit vague about the nature of agency. I issued a [Request for Comments](https://andrekramermsc.substack.com/p/malt-request-for-comments-definition). I even gave it a number, MALT-0001.

I wanted to know how an agent might propose alternatives, choose between them and retain something of the experience. After experimenting with [Chevron](https://andrekramermsc.substack.com/p/chevron-nets-in-three-regimes) and [Advaita](https://andrekramermsc.substack.com/p/advaita-agent), I’d got the question of what to retain down to [three notes](https://andrekramermsc.substack.com/p/two-pitch-changes).

Play **E, E, F**. Now play **E, F, F**.

Did the pitch rise overall? Yes, both times. Was the second change bigger than the first? That depends on the middle note.

Call the changes *a* and *b*. The scores are *a + b* and *b − a*. There’s the opening matrix again, with rows and columns interchanged.

For arbitrary pitch changes, one running score suffices if you tell me the question in advance. Wait until the tune is over to choose and I need two.

The [Equus theorem](https://andrekramermsc.substack.com/p/the-equus-pattern-538) covers any finite list of weighted sums. I need **one real number per independent score**, even though you only want a yes or a no. My record must vary continuously with the inputs and work for every real sequence of the given length. At zero either answer will do.

## Did I forget the rhythm?

Hang on to the first E a little longer. Both scores stay the same.

[Donald Hoffman and colleagues](https://www.preprints.org/manuscript/202410.1305/v1) ask what survives observation. In [trace logic](https://traceinstitute.org/papers/working/trace-logic-and-computation.pdf) you can follow a process from one visible state to the next, however many hidden steps intervene. Write down just the successive notes and the rhythm can disappear.

Did my instrument ever give me the timing? If it did, what possessed me to leave it out of the log?

The [extended Equus theorem](https://andrekramermsc.substack.com/p/the-extended-equus-theorem) separates what I never observed from what I could have kept. In the linear case it counts the extra numbers needed to preserve everything observable about the scores.

There’s a test for whether my record will always do. Can you find two histories with the same record that demand opposite answers to the same question? For our duet, give the two histories equal chances and the height of the value triangle tells us [what we lose by confusing them](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/DecisionMemory.lean#L18-L44).

A [recent result in Euclidean tensor geometry](https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/) caught my eye. In that setting the cost of sharing a bit among three sites is half their triangle’s perimeter. I found myself wondering what the recipient would pay to keep the bit.

## Why would a neuron learn opposites?

My hunch was that putting two things at opposite ends of one scale might be economical.

Start from fifty-fifty. Let the strength of a nod take me gradually up to 80%, or a wink down to 20%. I can keep one number that varies continuously with the gesture.

If I have to recognise a nod, a wink and no gesture, the two signals [must take the number to opposite sides of its resting value](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/OppositeCodes.lean#L58-L73). Otherwise a nod and a wink could give me the same reading.

But who asked me to identify the gesture? I only want to know when to come in.

One listener comes in at 35%, another at 65%. I find out afterwards which one needs my record.

At 20% both wait. At 80% both come in. **With no gesture at all, they disagree.** Neither was asked to recognise a face at rest.

Suppose both gestures push the reading up. Follow the longer excursion with your finger. It has to pass through the end of the shorter one. Suppose a full nod and a partial wink leave the same record.

The listener at 65% has to treat an 80% chance and a chance of at most 50% alike. Coming in on the nod earns an average of 2 × (0.80 − 0.65), or 0.30. Mix it equally with the wink and the best I can do is break even. Losing the distinction [costs 0.15 of a point](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/TwoListeners.lean#L45-L94). Swap the gestures and the other listener pays.

That’s the worst loss on any pair for these listeners, even if I keep **nothing at all**.

Give a single neuron two nonnegative inputs, one per gesture. Only one can be active at a time. It stores their weighted sum plus a constant. To beat that worst-case loss [the two weights must have opposite signs](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/TwoListeners.lean#L186-L206). Either way round will do. One signed number then suffices.

I gave the gestures their consequences and left the signs of the weights free. Would training on average error produce the same result? It might be cheap to get a rare pair wrong.

## Would you give it one more lesson?

In [Advaita](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/changing-questions/README.md#1-what-changes-during-silence) I’d watched a learner change its mind in silence. After 64 ticks without new evidence, 10 of the 192 distinct cases I checked had crossed the fifty-fifty line.

I began to wonder what I’d miss if I only looked for reversals.

Take two learners with 40 units of evidence apiece. One has 38 in a fast bank and 2 in a slow bank. The other has them the other way round. Every bank is evenly split between yes and no.

Halve the fast evidence and keep all the slow evidence. That leaves 21 units in one learner and 39 in the other. Both still say fifty-fifty.

I allow one extra vote each way to start with. Now add a single yes. The first learner says 52.1%. The second says 51.2%.

How far apart are the two forecasts I’d get after a yes or a no? Call that gap *g*. In this model the square root of the [value triangle’s area for one label](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/ResponseTriangle.lean#L48-L78) is my R-Rule factor multiplied by *g*. Same uncertainty, different readiness to change.

Which way will it vote? Is it more responsive than a reference learner? Allow either question now or after a delay. Across all the possible states of these banks, the [minimum continuous memory](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/ResponseTriangle.lean#L18-L38) is two numbers if the banks fade at the same rate and four if their rates differ.

Suppose the true chance of a yes is 9/16, or 56.25%. Both learners moved closer. I’d be inclined to congratulate the first one.

I’ve cheated a little. I let you see the label before asking whether you’d take the lesson.

Decide beforehand. Draw the training label and a fresh test label independently at that same rate. Compare the squared prediction errors with and without the update.

**The first learner does worse on average if it takes the lesson. The second does better.** Seven times in sixteen, on average, the lesson is a no. That bigger step takes the first learner further the wrong way. You can [run the example](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/changing-questions/tomorrow.md) or [check the proof](https://github.com/andrekramer/equus-pattern/blob/1bc8d0b97ca93a7f9cb81858a516c3dbbc6a1f6c/lean/Equus/ResponseTriangle.lean#L88-L106).

If you’d told me on New Year’s Day I’d end up with a handful of theorems checked in Lean, a proof assistant, I’d have been astonished. I was still trying to say what I meant by an agent.

## What would I test in 2027?

I’d like to try a small AI safety experiment. Take two versions of a model that agree on the tests we care about. Ask a reviewer to predict which answers each will get wrong after the next batch of human feedback. Give a second reviewer the same information plus a chance to see how copies of the models respond to a few trial corrections.

Train fresh copies. Which reviewer spotted more of the new mistakes for the same number of warnings?

Back at the piano, it’ll only take you a few bars to notice which gestures I respond to. You might stop winking at me altogether. The teacher is learning too.

I’d start by holding the lesson fixed.

**When two learners agree today, what would I have to measure to tell whether the same lesson tomorrow will help one and harm the other?**
