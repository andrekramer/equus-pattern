# Can Alice and Bob learn the CHSH game?

**Yes.** With a bit shared before the questions, 255 of 256 final inertial VSR leaders achieved the classical maximum of 75%. When Alice could **write after seeing her question**, 174 of 256 learned pairs played perfectly. Giving Bob a message about an unrelated question brought the mean back to 75%.

The field in this experiment is one bit of shared storage. Alice writes once and Bob reads once. We supplied the channel and let the team discover the code. This is a classical communication experiment. Sending the current question changes the rules of [the game with no communication](../four-beats.md#what-can-alice-and-bob-observe-together).

## What did they learn?

Take the first live run, seed 30000. Alice turned her own question into her reply and put its opposite in the field. Bob reversed what he read when his question was 0. When it was 1 he always nodded. Here 0 means nod and 1 means wink.

| Alice’s question | Bob’s question | Alice replies | Alice writes | Bob replies | Required |
|---:|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 1 | 0 | Agree |
| 0 | 1 | 0 | 1 | 0 | Agree |
| 1 | 0 | 1 | 0 | 1 | Agree |
| 1 | 1 | 1 | 0 | 0 | Differ |

**86 perfect inertial leaders copied Alice’s question into the field. The other 88 inverted it.** In either convention Bob could recover the distinction he needed. We can check all 4,096 possible joint policies in this model. Exactly eight play perfectly and all eight use one of these two codes.

## Does it matter when the bit is written?

On every trial the referee independently draws fair question bits $x,y$ and three independent fair coins $r,s,z$. Alice sees $(x,r)$. She produces an answer and has a separate rule $W$ for writing. Bob sees only his own question $y$ and one bit. Each row below trains fresh populations. Each percentage averages exact win probabilities over the same 256 seeds.

| What Bob receives | Before selection | First leader | Final leader | Final leaders at their ceiling |
|---|---:|---:|---:|---:|
| Private coin $s$ | 49.91% | 70.56% | 74.56% | 248/256 |
| Prepared field $r$, shared with Alice | 49.86% | 75.00% | 74.90% | 255/256 |
| Decoy message $W(z,r)$ | 50.03% | 72.51% | 74.51% | 247/256 |
| Live message $W(x,r)$ | 49.93% | 77.73% | **95.65%** | **174/256** |

The first three conditions obey the [Lean bound](../lean/Equus/CHSH.lean). Even the decoy can carry information about the shared coin. It cannot carry Alice’s current question. All three conditions reached 75% at some point on every seed. A leader can later lose its place because selection uses a fresh sample of 32 trials. In the live condition 75 final leaders won seven times in eight and seven won three times in four, alongside the 174 perfect ones.

Now **freeze** the 256 live leaders and change only what reaches Bob. Replacing $x$ with an independent $z$ at the writer preserves the distribution of messages while breaking the link to the current question. Mean success fell from 95.65% to **75.00%**. Passing the original coin $r$ gave 73.63%. Flipping the transmitted bit gave 50.05%. For each perfect pair, flipping the bit spoiled exactly half its decisions.

## How much did the search contribute?

The prepared condition was easy. Every initial pool already contained a 75% pair. With private coins, 41 opening pools lacked such a pair and all 41 finished with one. With communication, only 12 opening pools contained a perfect pair. Of the other 244, **162 finished with one** under inertial VSR.

![Perfect live strategies at five recorded generations. Random challengers start slower and finish with 249 perfect leaders, plain VSR with 191 and inertial VSR with 174.](chsh.svg)

| Live field, same evaluation budget | Perfect at generation 8 | Perfect at 96 | Mean win rate at 96 |
|---|---:|---:|---:|
| Inertial VSR | 106 | 174 | 95.65% |
| VSR without search momentum | 122 | 191 | 96.68% |
| Retain six and draw 18 fresh challengers | 77 | 249 | 99.61% |

Tracing the first perfect inertial leader in each run gave 12 from the opening pool, 124 newly varied offspring, 35 fresh arrivals and three previously retained teams. The other 82 runs never selected a perfect leader.

Random challengers overtook both searches. Each fresh team has a 1 in 512 chance of having a perfect code. With 1,734 independent draws including the opening pool, the probability of sampling at least one is about 96.6%. These results show that selection can find a working code. They give little reason to favour inherited momentum for this small search.

## Protocol and reproduction

* We select Alice and Bob as one team. Three four-entry tables specify Alice’s reply, her message and Bob’s reply. Each entry starts with a uniform angle on the circle. A negative cosine gives 1, otherwise 0. This gives all 12 bits independent initial values. Each table takes inputs in order 00, 01, 10, 11. The only memory across trials is in the search. Inertia acts on changes to angles across generations.
* The [experiment](chsh.py) reuses [the duet’s variation rule](experiment.py). Start 24 teams, keep the best six, vary 16 offspring and introduce two fresh teams. The velocity weight is 0.7 for inertial VSR and zero for plain VSR. The angular step starts at 0.6 radians and shrinks by a factor of 1,000 over the run. Random challengers replace all 18 proposals with fresh draws. Earlier slots win ties.
* Development seeds 0 and 1 were used for checks. Seeds 30000–30255 share initial populations and question streams across four fields and three search methods. Each of 96 generations receives 32 fresh trials shared by the candidates. Selection sees only total team wins. The last batch selects the reported leader.
* After selection, [independent replay](audit_chsh.py) checks each saved plan on all 32 equally likely combinations of the five bits. This measures the exact probability for the game used in training. It does not test transfer to unfamiliar games. The [CSV](chsh-runs.csv) records initial wins out of 768, best initial score out of 32, the first generation with a leader at the ceiling (0 if absent), and the three concatenated four-bit tables at five checkpoints. Read plan columns as strings to preserve leading zeros.

From the repository root with Python 3 and NumPy, run

```sh
python3 -B -m unittest discover -s four-beats
python3 -B four-beats/audit_chsh.py --retrain
python3 -B four-beats/plot_chsh.py
```

Omit `--retrain` for a quick audit. To generate a separate CSV use `python3 -B four-beats/chsh.py --output four-beats/chsh-replay.csv`. The writer requires a new path.
