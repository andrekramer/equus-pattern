"""Learn how much credit to keep after a bill. See discount-protocol.md."""

import csv
from functools import partial
import sys

import numpy as np

from four_way import FIELDS, ROOT, settings, train
from train_norm import TICKS

SEEDS = range(830000, 830064)
FAST = ("run", "momentum")
METHODS = ("latest", "original", "common", "separate")
LAWS = ("0", "25", "50", "75", "balanced")
CAPS = ("pass_cap", "miss_cap")


def family(fast, method):
    if method == "latest":
        return fast
    return "balance" if fast == "run" else "both"


def options(fast, method):
    n = {"latest": 0, "original": 0, "common": 1, "separate": 2}[method]
    return settings(family(fast, method)) + ((0, 1, 2),) * n


def sample(rng, runs, law):
    """A latent pair of jobs, an initial choice and at most one unseen swap.

    Keep the first five draws in train_norm.sample order. All conditions draw
    the boundary and switch coin, including when the change probability is zero.
    """
    start = rng.choice(3, size=runs, p=(.5, .25, .25))
    alternative_first = rng.random(runs) < .25
    alternative = np.where((start == 0) & (rng.random(runs) < .5), 1, 2)
    cue_draw = rng.random((TICKS, runs))
    coins = rng.random((TICKS, runs))
    boundary = rng.integers(3, 9, size=runs)
    chance = np.where(alternative_first, 1., 1/3) if law == "balanced" else int(law)/100
    swap = rng.random(runs) < chance
    after = np.arange(TICKS)[:, None] >= boundary
    other = alternative_first ^ (swap & after)
    job = np.where(other, alternative, np.where(start == 0, 0, 1))
    cues = (cue_draw < np.array([.5, .1, .9])[job]).astype(np.int8)
    return start, job, cues, coins


def batch(randoms, runs, law):
    return tuple(np.stack(fields) for fields in zip(*(sample(r, runs, law) for r in randoms)))


def select(fast, method, law, seeds=SEEDS):
    stream = 10 + len(METHODS) * FAST.index(fast) + METHODS.index(method)
    return train(family(fast, method), seeds, choices=options(fast, method),
                 examples=partial(batch, law=law), search_stream=stream)


def winners(path=ROOT / "discount-rules.csv"):
    groups = {}
    with path.open() as f:
        for row in csv.DictReader(f):
            key = row["fast"], row["method"], row["practice"]
            group = groups.setdefault(key, {})
            seed = int(row["seed"])
            assert seed not in group
            values = [int(row[k]) for k in FIELDS if row[k]]
            if row["common_cap"]:
                values.append(int(row["common_cap"]))
            values.extend(int(row[k]) for k in CAPS if row[k])
            group[seed] = values
    assert len(groups) == len(FAST) * len(METHODS) * len(LAWS)
    for key, group in groups.items():
        assert sorted(group) == list(SEEDS)
        rules = np.array([group[s] for s in SEEDS], dtype=np.int16)
        choices = options(*key[:2])
        assert rules.shape[1] == len(choices)
        assert all(np.isin(rules[:, i], c).all() for i, c in enumerate(choices))
        yield key, rules


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("fast", "method", "practice", "seed", *FIELDS, "common_cap", *CAPS))
    for fast in FAST:
        for method in METHODS:
            for law in LAWS:
                for seed, rule in zip(SEEDS, select(fast, method, law)):
                    base = list(rule[:6]) + [""] * max(0, 6 - len(rule))
                    common = rule[6] if method == "common" else ""
                    caps = rule[6:] if method == "separate" else ("", "")
                    writer.writerow((fast, method, law, seed, *base, common, *caps))
                sys.stdout.flush()


if __name__ == "__main__":
    main()
