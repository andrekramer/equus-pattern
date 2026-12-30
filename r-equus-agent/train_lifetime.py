"""Train one hand for an entire lifetime. Only its cap can change across jobs."""

import csv
from copy import deepcopy
import sys

import numpy as np

from four_way import FIELDS, ROOT, play, random_rules, settings, vary
from train_discount import FAST, family, sample
from train_norm import FINAL, PRACTICE, ROUNDS, SIZE, TICKS

SEEDS = range(840000, 840064)
PRACTICE_LENGTH = 64
CAPS = (0, 1, 2)
TYPES = ("history", "fixed")


def choices(fast, kind):
    base = settings(family(fast, "common"))
    return base + ((CAPS, CAPS, tuple(range(8, 41, 2))) if kind == "history" else (CAPS,))


def environments(rng, high, law="75"):
    """One random tape for quiet and changeable jobs. The regime is scorer-only.

    Rows are lives. Columns are successive jobs. The last axis of the three
    time-varying fields indexes the 12 decisions within each job.
    """
    quiet = sample(deepcopy(rng), high.size, "0")
    changing = sample(rng, high.size, law)
    assert np.array_equal(quiet[0], changing[0]) and np.array_equal(quiet[3], changing[3])
    fields = [quiet[0].reshape(high.shape)]
    for a, b in zip(quiet[1:], changing[1:]):
        selected = np.where(high.ravel(), b, a)
        fields.append(selected.T.reshape(*high.shape, TICKS))
    return fields


def practice(rng, lives):
    first = rng.random((lives, 1)) < .5
    boundary = rng.integers(16, 49, size=(lives, 1))
    return environments(rng, first ^ (np.arange(PRACTICE_LENGTH) >= boundary))


def update(score, bill):
    """Six bits across jobs. Only misses from the chosen action enter."""
    return np.clip(score - (score+4)//8 + 2*bill, 0, 63)


def pick(rule, score):
    if rule.shape[-1] == 7:
        return rule[..., 6]
    return np.where(score < rule[..., 8], rule[..., 6], rule[..., 7])


def practice_cost(name, pool, data, trace=None):
    """One job at a time, sharing each life across the candidates in a seed."""
    start, jobs, cues, coins = data
    seeds, lives, length = start.shape
    count = pool.shape[1]
    rules = np.repeat(pool, lives, axis=0)
    gate = rules[:, :, :7].copy()
    scores = np.zeros((seeds*lives, count), dtype=np.int16)
    total = np.zeros_like(scores)
    for j in range(length):
        cap = pick(rules, scores)
        gate[:, :, 6] = cap
        data_j = (start[:, :, j].reshape(-1, 1),
                  *(x[:, :, j, :].reshape(-1, TICKS, 1) for x in (jobs, cues, coins)))
        bill = play(name, gate, data_j)
        if trace is not None:
            trace.append((cap.copy(), bill.copy()))
        total += bill
        if rules.shape[-1] == 9:
            scores = update(scores, bill)
    return total.reshape(seeds, lives, count).sum(axis=1)


def train(fast, kind, seeds=SEEDS):
    name = family(fast, "common")
    options = choices(fast, kind)
    worlds = [np.random.default_rng([s, 0]) for s in seeds]
    stream = 1 + FAST.index(fast)*2 + TYPES.index(kind)
    search = [np.random.default_rng([s, stream]) for s in seeds]
    pool = np.stack([random_rules(rng, options, SIZE) for rng in search])
    for generation in range(ROUNDS+1):
        lives = (FINAL if generation == ROUNDS else PRACTICE) // PRACTICE_LENGTH
        data = tuple(np.stack(xs) for xs in zip(*(practice(r, lives) for r in worlds)))
        losses = practice_cost(name, pool, data)
        selected = []
        for rng, candidates, values in zip(search, pool, losses):
            parents = candidates[np.lexsort((rng.random(len(values)), values))[:4]]
            selected.append(parents[0] if generation == ROUNDS else vary(rng, options, parents))
        pool = np.stack(selected)
    return pool


def load_rules(path=ROOT / "lifetime-rules.csv"):
    groups = {(fast, kind): {} for fast in FAST for kind in TYPES}
    with path.open() as f:
        for row in csv.DictReader(f):
            key, seed = (row["fast"], row["kind"]), int(row["seed"])
            assert seed not in groups[key]
            groups[key][seed] = [int(row[k]) for k in (*FIELDS, "low", "high", "threshold")
                                 if row[k] != ""]
    for key, by_seed in groups.items():
        assert sorted(by_seed) == list(SEEDS)
        rules = np.array([by_seed[s] for s in SEEDS], dtype=np.int16)
        options = choices(*key)
        assert rules.shape[1] == len(options)
        assert all(np.isin(rules[:, i], c).all() for i, c in enumerate(options))
        groups[key] = rules
    return groups


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("fast", "kind", "seed", *FIELDS, "low", "high", "threshold"))
    for fast in FAST:
        for kind in TYPES:
            for seed, rule in zip(SEEDS, train(fast, kind)):
                writer.writerow((fast, kind, seed, *rule, *([""]*(9-len(rule)))))
            sys.stdout.flush()


if __name__ == "__main__":
    main()
