# What does it cost to share one bit?

In the [urn example](README.md#why-the-path-matters), making the first draw fair costs an extra $\log(5/4)$ nats. The same number appears in a paper on tensor geometry. The match is exact. After relabelling the colours, both calculations use a fair distribution as the first argument of KL and an 80–20 distribution as the second.

## The price of sharing

Imagine three sites at the corners of a unit equilateral triangle. Are they sharing one label, or does each pair have a different label? In OpenAI's [Euclidean tensor geometry preprint, Theorem 1.1 and Figure 1](https://mathcommunity.github.io/oai-math-revised/papers/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf#page=2), the same triangle gives two prices.

| What the tensor represents | Spectral price |
| --- | ---: |
| One binary label common to all three sites | $3/2$ |
| Three independent binary labels, one per edge | $3$ |

For one common bit the price is the **normalized mean width** of the convex hull, scaled so a segment costs its length. On a triangle this is half the perimeter. The set function is the [mean-width diversity of Bryant and Tupper](https://www.maths.otago.ac.nz/~dbryant/Papers/14Hypergraph.pdf#page=5). OpenAI's [Lean catalogue](https://github.com/openai/math/blob/main/lean/docs/379.md) describes the hypotheses of its finite-dimensional formalization.

The spectral price is exact within that model. The [arithmetic preprint](https://mathcommunity.github.io/oai-math-revised/papers/Arithmetic-tensor-geometry-December-11-2026/) uses it in a lower bound for reproducing many copies under specified approximation rules. In [Feng's triangle example](https://arxiv.org/pdf/2612.21913#page=1), sharing a single bit over pairwise wires requires two bits of wire capacity. The cost per bit approaches $3/2$ for long blocks.

## The connection to the R-rule

[Pengbin Feng, §19.3, Proposition 19.1](https://arxiv.org/pdf/2612.21913#page=127) varies the weights of two labels while leaving the sites fixed. His local price also accounts for rescaling the labels. In his example, with $s$ the log radius, the price and the probability of the second label are

$$
U(s)=3\log(1+e^{2s}),\qquad p_s=\frac{e^{2s}}{1+e^{2s}}.
$$

Write $g(p)=\sqrt{p(1-p)}$ for the original [R-rule gain](README.md#where-the-gain-comes-in). In these coordinates, Feng's second derivative is

$$
U''(s)=12p_s(1-p_s)=12g(p_s)^2.
$$

The gap between the price and its tangent has a prediction interpretation. With $P_s=(1-p_s,p_s)$,

$$
U(s+h)-U(s)-hU'(s)=3D_{\mathrm{KL}}(P_s\Vert P_{s+h}).
$$

At $s=0$ and $h=\log 2$, dividing the gap by three gives the urn's $0.2231$ nats. The gain appears because a binary log partition function has a second derivative proportional to the variance. The factors 3 and 12 depend on Feng's choices of scale and parameter. These two scalar identities would make modest Lean targets. They leave us free to choose how far to turn the hand.

Two averages appear here. Gaussian projections measure the width of a set of sites. [Feng's heat equation, §§18.2 and 19.4](https://arxiv.org/pdf/2612.21913#page=128) comes from repeatedly averaging a function over small circles, with elapsed time scaled to the squared radius.

## A possible benchmark for Equus

Suppose State, Action and Norm each supply a distribution over the same alternatives. We could place them at their [square-root probability vectors](README.md#why-square-the-coordinates) and measure half the perimeter using straight chords. That gives a score for their disagreement. If all three agree, the score is zero even if they spent considerable effort reaching agreement.

To claim a lower bound on synchronisation, we would have to identify the shared label, justify the distances between sites, specify the allowed operations and show how their measured cost compares with tensor price. The KL in [equation 3](README.md#3-variational-inference) already compares whole path distributions. Mean width raises a different question. What does it cost for several sites to share the **same** distinction?
