# How much must you remember before you know the question?

## 1. What the theorem says

Imagine I read you a sequence of numbers. You know the questions I might ask, but I get to choose one only after I’ve finished. By then you have just your memory. How much of what you heard can you afford to forget?

Here’s the result we proved. **Even when you owe me only one yes-or-no answer, you need one number of memory for each independent score I might ask about.** If I can work out a new score by adding or scaling scores you already keep, that question costs you no extra memory. A genuinely independent score costs one more number.

The theorem covers a particular kind of question. Each score is a weighted sum of the inputs. A positive score means yes, a negative score means no, and at zero either answer will do. The list of questions is finite. The listener must get every answer right for every sequence of real inputs, and its stored numbers must vary continuously as the inputs vary. (Without continuity, you could encode the whole pattern of yes/no answers in a single integer that jumps to a new value whenever an answer flips.) Under those rules the count is exact. You can keep that many running totals as the inputs arrive. With fewer, some pair of histories will leave the same memory even though a later question demands opposite answers. [Machine-checked memory theorem](https://github.com/andrekramer/equus-pattern/blob/fd84f0ee0ec2bae45bdf02c80ad42c1c634ce5ee/lean/Equus/Dimension.lean#L55)

This gives Gregory Bateson’s “difference which makes a difference” a precise reading. Suppose you make the same edit to different starting sequences. If the edit leaves every allowed score unchanged, it can never force a different answer. If it shifts even one score, there is **some** starting sequence on which it forces the answer to flip. That word *some* matters. A score can move and still stay on the same side of zero. [Bateson’s lecture](https://faculty.washington.edu/jernel/521/Form.htm) · [Machine-checked relevance theorem](https://github.com/andrekramer/equus-pattern/blob/fd84f0ee0ec2bae45bdf02c80ad42c1c634ce5ee/lean/Equus/Memory.lean#L54)

## 2. Two pitch changes you can hear

Play **E, E, F**, then **E, F, F**. Did the pitch rise overall? Yes both times. You could forget the middle note and still answer. Now ask whether the second pitch change was greater than the first. In the first tune the rise comes late, so the answer is yes. In the second it comes early, so the answer is no.

Moving the middle note left the first score alone and flipped the second answer. Call the pitch changes *a* and *b*. The two scores are *a + b* and *b − a*. They can vary independently. If either question can come later, two continuous memory coordinates are both sufficient and necessary. [Pitch proof](https://github.com/andrekramer/equus-pattern/blob/fd84f0ee0ec2bae45bdf02c80ad42c1c634ce5ee/lean/Equus/Pitch.lean#L22)

> **The Equus loop in this example**
>
> **Sense** each pitch change as it arrives. **Lift** each change into a pair of contributions. The first gives (*a*, −*a*) and the second (*b*, *b*). **Retain** their running totals. **Squeeze** when the question arrives by reading the sign of the chosen total.
>
> This is one way to build the listener. The proof sets the minimum memory for *any* continuous encoding. In mathematical terms that minimum is the **rank** of the question weights. Here it is two.

## 3. Who needs the distinction?

For an engineer building a listener, this is a design decision. If the job is to report whether the pitch rose overall, one running total finishes the job. Promise that the user can also ask *when* the rise came, and no clever choice of a single continuous number can keep that promise for every tune. The cost comes from leaving the choice open.

I tried the tunes on a piano app. When I sped them up, they took on a mood. Both pitch scores stayed exactly the same. Tempo was a difference I could hear and a difference the listener I’d specified could safely ignore. That’s what I find valuable in Bateson’s phrase. You have to say **for whom, and for what later action**, before you can say what matters.

For someone studying birdsong, the theorem begins partway through the story. Give me the questions a young bird must be ready to answer, and in this model I can tell you what it must retain. How does the bird learn that the timing of a rise is worth attending to in the first place? That’s the part I’d like to understand next.

*To try the two tunes as a short Lean exercise, start with* [FirstSteps.lean](https://github.com/andrekramer/equus-pattern/blob/fd84f0ee0ec2bae45bdf02c80ad42c1c634ce5ee/lean/FirstSteps.lean).
