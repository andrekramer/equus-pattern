"""Select a one-hand gate using only realised binary bills. Requires NumPy."""

import csv
from functools import lru_cache
import sys

import numpy as np

from learn_norm import Gate, OPTIONS, TICKS, miss_chance, start_at, transition
from one_hand import probability

SEEDS = range(710000, 710064)
SIZE, ROUNDS, PRACTICE, FINAL = 16, 12, 256, 2048
STARTS = (.5, .99, 1.)
TARGETS = (.5, .99, .01)


@lru_cache(maxsize=1)
def tables():
    """Compile the scalar policy for all reachable states up to 12 decisions.

    A table lookup simulates one transition. No policy sees the simulator's
    table of alternatives or its mapping from jobs to bill probabilities.
    """
    states = [start_at(p) for p in STARTS]
    ids = {s: i for i, s in enumerate(states)}
    rows = []
    for _ in range(TICKS):
        for i in range(len(rows), len(states)):
            row = np.zeros((max(OPTIONS)+1, 2), dtype=np.int32)
            for h in OPTIONS:
                for j, cue in enumerate("RB"):
                    nxt = transition(states[i], cue, h).state
                    if nxt not in ids:
                        ids[nxt] = len(states)
                        states.append(nxt)
                    row[h, j] = ids[nxt]
            rows.append(row)
    actions = np.array([probability(s.value) for s in states])
    offset = np.where(actions == .5, 0, 2).astype(np.int8)
    meter = np.array([[miss_chance(p, q) for q in TARGETS] for p in actions])
    return np.stack(rows), offset, actions, meter


def sample(rng, runs):
    start = rng.choice(3, size=runs, p=(.5, .25, .25))
    change = rng.random(runs) < .25
    colour = np.where((start == 0) & (rng.random(runs) < .5), 1, 2)
    job = np.where(change, colour, np.where(start == 0, 0, 1))
    blue = np.array([.5, .1, .9])[job]
    cues = (rng.random((TICKS, runs)) < blue).astype(np.int8)
    coins = rng.random((TICKS, runs))
    return start, job, cues, coins


def batch(randoms, runs):
    return tuple(np.stack(parts) for parts in zip(*(sample(r, runs) for r in randoms)))


def play(gates, examples, history=None):
    """Axes are seed, candidate, run. Every candidate sees only its own last bill."""
    nxt, offset, actions, meter = tables()
    start, job, cues, coins = examples
    state = start[:, None, :]
    last = False
    losses = np.zeros(gates.shape[:2], dtype=np.int64)
    seed, slot = np.indices(gates.shape[:2])
    for t in range(cues.shape[1]):
        threshold = gates[seed[..., None], slot[..., None], offset[state]+last]
        state = nxt[state, threshold, cues[:, None, t, :]]
        last = coins[:, None, t, :] < meter[state, job[:, None, :]]
        losses += last.sum(axis=2)
        if history is not None:
            history.append((actions[state], last))
    return losses


def random_gates(rng, n, feedback):
    cols = 4 if feedback else 2
    g = rng.choice(OPTIONS, size=(n, cols)).astype(np.int8)
    return g if feedback else g.repeat(2, axis=1)


def vary(rng, parents, feedback):
    children = parents[rng.integers(4, size=10)].copy()
    for child in children:
        j = int(rng.integers(4 if feedback else 2))
        if not feedback:
            j *= 2
        choices = [v for v in OPTIONS if v != child[j]]
        child[j] = rng.choice(choices)
        if not feedback:
            child[j+1] = child[j]
    return np.concatenate((parents, children, random_gates(rng, 2, feedback)))


def train(feedback, seeds=SEEDS):
    # Matching worlds, independent populations. No feedback can change future cues.
    worlds = [np.random.default_rng([s, 0]) for s in seeds]
    search = [np.random.default_rng([s, 1+int(feedback)]) for s in seeds]
    pool = np.stack([random_gates(r, SIZE, feedback) for r in search])
    checkpoints = {"initial": pool[:, 0].copy()}
    for generation in range(ROUNDS+1):
        runs = FINAL if generation == ROUNDS else PRACTICE
        misses = play(pool, batch(worlds, runs))
        survivors = []
        for rng, rules, counts in zip(search, pool, misses):
            best = np.lexsort((rng.random(len(counts)), counts))[:4]
            survivors.append(rules[best])
        if generation == 0:
            checkpoints["first"] = np.stack(survivors)[:, 0]
        if generation == ROUNDS:
            checkpoints["winner"] = np.stack(survivors)[:, 0]
        else:
            pool = np.stack([vary(rng, p, feedback) for rng, p in zip(search, survivors)])
    return checkpoints


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("seed", "access", "stage", *Gate._fields))
    for feedback in (False, True):
        for stage, rules in train(feedback).items():
            for seed, rule in zip(SEEDS, rules):
                writer.writerow((seed, "feedback" if feedback else "cue", stage, *rule))


if __name__ == "__main__":
    main()
