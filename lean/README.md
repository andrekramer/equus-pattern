# How much must a system retain for a later question?

Two successive pitch changes arrive, first $a$ and then $b$. Later the system is asked one of two questions. Did the pitch rise overall? Was the second change greater than the first? The answers depend on the signs of $a+b$ and $b-a$. If the first question is known in advance, one running sum suffices. If either question can arrive later, the minimum is two real memory coordinates. The eventual action is still a single yes or no.

## The theorem

Take a history $x$ of $k$ real differences and a fixed, finite matrix $A$ with one row per possible cue. Row $i$ asks for the sign of $(Ax)_i$. An encoder sees the history and leaves $m$ real coordinates. A decoder sees only those coordinates and the later cue. It must answer correctly for every history and cue. At a zero score either answer is allowed. Only the encoder is required to be continuous.

**An exact encoder and decoder exist if and only if $m$ is at least the rank of $A$.** Equivalently, the minimum is the number of linearly independent questions the system might later have to answer. Duplicating a cue or asking for its opposite adds no rank. Zero cues and rank zero are included.

**Why that many coordinates suffice.** The possible vectors of scores form a space of dimension $r = \operatorname{rank}(A)$. Store a score vector in a basis of that space. The encoder is linear, so each new scalar input contributes a fixed vector times the input. Start from zero and add those contributions in input order. The update uses the known step index and the current scalar. The decoder recovers the requested score and takes its sign. The basis in the general Lean construction is chosen abstractly. For the pitch example you can just keep the two running scores themselves.

**Why fewer coordinates fail.** In the pitch example, vary $(a,b)$ around a circle. For any continuous one-register encoder $E$, consider $E(x)-E(-x)$. Half a turn reverses its sign, so somewhere it is zero. Those two opposite histories now look identical to the decoder. At least one of $a+b$ and $b-a$ is nonzero on the circle, so that cue requires opposite answers. In the general proof, select $m+1$ independently variable score coordinates. The Borsuk–Ulam theorem supplies the same collision on their unit sphere. Lean imports the topological theorem from a pinned upstream proof. [Borsuk–Ulam formalization](https://github.com/akopjan/HamSandwich/blob/76202dbbb6610ffcebbccfbf7a56f833a4c2a376/HamSandwich/SphereOddDegree/BorsukUlam.lean)

## Which differences make a difference?

The second result asks about changing a history by $d$. There is some starting history $x$ and some allowed cue for which $x$ and $x+d$ force opposite actions **if and only if** $Ad\ne0$. To see the interesting direction, start at $-d/2$ and end at $d/2$. Any cue sensitive to $d$ now gives strictly opposite scores.

For example, $(1,-1)$ leaves overall pitch change untouched but alters the comparison between the changes. Whether this difference can matter depends on which questions are allowed. This gives Bateson's phrase an operational reading and an Ashby-style lower bound on retained variety. The cue family supplies the criterion of relevance. How a system acquires that criterion, how noisy observations change the bound, and which physical circuits implement it remain open. The bound concerns continuous real coordinates and exact decisions. The four stages, exponential lifts, and a universal $2N$ register count would require additional arguments.

## Try the pitch example first

Open this `lean` directory in VS Code with the Lean 4 extension and select [FirstSteps.lean](FirstSteps.lean). The file uses only Lean's built-in integer arithmetic. It proves that keeping the sum of two pitch changes loses information needed to compare them. Both $(0,1)$ and $(1,0)$ have total 1. Which history requires the decoder to answer yes?

Click just after `rw [rising] at falling` to see `true = false` in the Infoview. The next tactic closes the proof. You can also run `lean FirstSteps.lean` from this directory. A successful check exits silently. You can try this file before building the full project.

## Check the general memory theorem

From the repository root, with Lean's toolchain manager Elan installed, run the following commands. These commands download Mathlib’s compiled cache and compile the upstream topology proof once. Allow several gigabytes of disk space for this first build.

```sh
cd lean
lake exe cache get
lake build
```

Open [Pitch.lean](Equus/Pitch.lean) at `pitch_memory` for the result about every continuous encoder. The symbol `↔` means “if and only if.” This file imports the Borsuk–Ulam proof, which in turn imports all of Mathlib. The editor can take time to load these compiled imports after a successful build.

Then follow the steps of the proof.

| File | Declaration | What to look for |
| --- | --- | --- |
| [Memory.lean](Equus/Memory.lean) | `Exact`, `CanRetain` | What information reaches the encoder and the decoder |
| [Memory.lean](Equus/Memory.lean) | `action_relevant_iff` | When a change can force a different action |
| [Memory.lean](Equus/Memory.lean) | `canRetain_rank`, `retain_stream` | The sufficient state and its scalar-by-scalar update |
| [Antipodes.lean](Equus/Antipodes.lean) | `antipodal_collision` | How a continuous encoder can identify opposite inputs |
| [Dimension.lean](Equus/Dimension.lean) | `rank_le_of_canRetain`, `canRetain_iff_rank_le` | Why the memory bound is necessary and sharp |

## When the question changes

Suppose the archive is already specified. It saves the **scores** $Ax$ for a real history $x$. A later review asks for signs of the scores $Bx$. The matrices may be rectangular and have redundant or zero rows. The decoder can be arbitrary. As before, either answer is allowed at zero.

**Looking back.** Every new sign is recoverable for every history if and only if there is a matrix $D$ with $B=DA$. Equivalently, every new row belongs to the span of the saved rows. Even a decoder that only owes one bit must meet this condition. If it fails, there is a difference $v$ with $Av=0$ and $Bv$ nonzero. Histories $v$ and $-v$ leave identical records and require strictly opposite answers on some new question.

**Planning ahead.** Keep the old archive unchanged. While the history is available, allow an additional continuous summary $E(x)$ in $d$ real coordinates, possibly nonlinear. The exact minimum for answering the new signs from $(Ax,E(x))$ is

$$
d_{\min} = \operatorname{rank}\begin{pmatrix}A\\B\end{pmatrix}
           - \operatorname{rank}(A)
           = \dim B(\ker A).
$$

For necessity, restrict to the histories in $\ker A$. The archive always reads zero. On that space, the original memory theorem applies to $B$ with only the extra record available. For sufficiency, choose coordinates for $B(\ker A)$ and extend the corresponding linear encoder from $\ker A$ to the whole input space. Subtract its decoded contribution from $Bx$. The remainder vanishes on $\ker A$, so the old record determines it. Rank-nullity on the restricted map gives the displayed difference. No repacking of the original archive is required.

For example, two banks with net evidence $f,s$ can report today's direction using $f+s$. For a delayed decision with weights $r,t$, the score is $rf+ts$. Equally weighted decay leaves the old total sufficient. When $r\ne t$, one extra coordinate, such as $f-s$, suffices and is necessary in the continuous real model. See the [Advaita checks](../changing-questions/README.md).

The prospective family must be specified when choosing the extra measurements. Allocating more space **after** discarding a history cannot restore distinctions already lost. The proof concerns real scores and continuous summaries. A finite dataset, integers with bounded range, keeping only signs, changing the input features, and approximate decisions require separate analysis.

### Proof map

All the declarations below are in [ChangingQuestions.lean](Equus/ChangingQuestions.lean).

| Declaration | Result |
| --- | --- |
| `retrospective` | Arbitrary exact sign decoding is equivalent to linear factorisation through the archive. |
| `blindSpot_iff`, `no_blindSpot_iff` | A lost difference, a conflicting pair of histories and failure of exact decoding describe the same obstruction. |
| `rank_fromRows` | The increase in rank equals the dimension of the new scores on the old kernel. |
| `CanSupplement`, `canSupplement_iff` | The sharp additional continuous memory bound with the existing archive fixed. |
| `pooled_blindSpot` | Unequal weights reveal a difference hidden by pooling. |
