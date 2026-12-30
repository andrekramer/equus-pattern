"""Paired quiet spells and hidden changes for the four frozen families and controls."""

import argparse
import csv
from math import acos, log, pi, sqrt
from pathlib import Path
from typing import NamedTuple

import numpy as np

from four_way import FIELDS, ROOT, SEEDS, SLOW, credit, decide, winners
from one_hand import HALF, SOFT, TICKS

AGES = (0, 12, 24, 60, 120)
STARTS = (.5, .99, 1.)
RUNS = 1024
FLAT = ["hold"] + [f"{kind}-{rate}" for kind in (*SOFT, "average") for rate in (.25, .5, 1.)]


class Record(NamedTuple):
    angle: object
    p: object
    fast: object = 0
    slow: object = 0
    miss: object = False


def initial(p, shape):
    return Record(np.full(shape, HALF if p == .5 else acos(sqrt(p))), np.full(shape, p))


def loss(k, q):
    def term(a, b):
        return a * np.log(np.where(a == 0., 1., a) / b)
    return np.maximum(0., term(k, q) + term(1-k, 1-q))


def turn(x, p, blue, rate=1., epsilon=0.):
    a = (p + epsilon) / (1 + 2 * epsilon)
    angle = x + rate * np.sqrt(a * (1-a)) * np.sin(blue * (pi / 2) - x)
    prob = np.where(angle == HALF, .5, np.where(angle == pi/2, 0., np.cos(angle)**2))
    return angle, prob


def tick(name, rule, state, blue, coin, q):
    """Only scoring and the bill use q. All updates allocate a fresh state."""
    x, p, z, m, bill = state
    if rule is None:
        hold = release = np.zeros_like(blue, dtype=bool)
        if name != "hold":
            kind, rate = name.split("-")
            if kind == "average":
                p = p + float(rate) * ((~blue) - p)
            else:
                x, p = turn(x, p, blue, float(rate), SOFT[kind])
    else:
        half = p == .5
        protected = half | (p >= .95) | (p <= .05)
        hold, release, z = decide(name, rule, half, protected, p > .5, z, m, bill, blue)
        a, k = turn(np.where(release, HALF, x), np.where(release, .5, p), blue)
        x = np.where(hold, x, a)
        p = np.where(hold, p, k)
    kl = loss(p, q)
    miss = coin < .05 + (.90 / log(100)) * kl
    caps = () if rule is None else rule[len(FIELDS):]
    return Record(x, p, z, credit(name, m, hold, miss, caps), miss), kl, hold, release


def draws(start, stream, ticks, runs=RUNS):
    # Fresh streams by seed, start and fork. Generate in the same order for all rules.
    data = np.stack([np.random.default_rng([s, 100 + STARTS.index(start), stream])
                     .random((ticks, 2, runs)) for s in SEEDS])
    return data.transpose(1, 2, 0, 3)


def quiet(start, stream):
    q, blue = (.5, .5) if start == .5 else (.99, .1)
    return q, ((u < blue, coin) for u, coin in stream)


def branch(start, stream, changed):
    q, blue = ((.01, .9) if changed else
               ((.5, .5) if start == .5 else (.99, .1)))
    return q, ((np.ones_like(u, dtype=bool) if i == 0 else u < blue, coin)
               for i, (u, coin) in enumerate(stream))


def walk(name, rule, start, state, q, steps, stops):
    """Yield snapshots without conditioning on survival or clearing pending bills."""
    shape = state.p.shape
    stayed = np.ones(shape, dtype=bool)
    alarm = np.zeros(shape, dtype=bool)
    tail, away, holds, releases, resets = (np.zeros(shape, dtype=np.int16) for _ in range(5))
    cost = np.zeros(shape)
    for t, (blue, coin) in enumerate(steps, 1):
        prior = state.p
        state, kl, hold, release = tick(name, rule, state, blue, coin, q)
        cost += kl
        holds += hold
        releases += release
        resets += release & (prior != .5)
        at_start = state.p == start
        stayed &= at_start
        away += ~at_start
        alarm |= state.p < .5
        tail = np.where(state.p < .5, tail + 1, 0)
        if t in stops:
            yield t, state, dict(kept=stayed.copy(), away=away.copy(), any_blue=alarm.copy(),
                                 cost=cost.copy(), charged=cost + .01 * (holds + releases),
                                 holds=holds.copy(), releases=releases.copy(), resets=resets.copy(),
                                 updates=t - holds if name != "hold" else np.zeros(shape),
                                 sustained=tail >= 3, delay=t - np.where(tail >= 3, tail, 0))


def forks(name, state, start, age):
    yield "intact", state
    if age == 60 and start == .5 and name not in FLAT:
        yield "clear-fast", state._replace(fast=0)
        if name in SLOW:
            yield "clear-slow", state._replace(slow=0)


def experiments(name, rules, start, runs=RUNS):
    rule = None if rules is None else rules.T[:, :, None]
    shape = (len(SEEDS), runs)
    fresh = initial(start, shape)
    ages = (60,) if rules is None else AGES
    states = {0: (fresh, np.ones(shape, dtype=bool))}
    prior = quiet(start, draws(start, 0, max(ages), runs))
    for age, state, row in walk(name, rule, start, fresh, *prior, ages):
        states[age] = (state, row["kept"])
        yield age, "intact", "quiet", None, row
    for age in ages:
        current, reached = states[age]
        coins = draws(start, age + 1, TICKS, runs)
        for reset, state in forks(name, current, start, age):
            first = None
            for change in (False, True):
                q, sequence = branch(start, coins, change)
                # Check that the first output is identical across the two targets.
                k = tick(name, rule, state, np.ones(shape, dtype=bool), coins[0, 1], q)[0].p
                if first is not None:
                    assert np.array_equal(first, k)
                first = k
                _, _, row = next(walk(name, rule, start, state, q, sequence, (TICKS,)))
                yield age, reset, ("switch" if change else "steady"), reached, row


def reduce_row(row, reached=None):
    return {k: float(v.mean() if reached is None else v[reached].mean())
            for k, v in row.items()}


def results():
    for name, rules in [*winners(), *((f, None) for f in FLAT)]:
        for start in STARTS if rules is not None else (.5,):
            for age, reset, phase, reached, row in experiments(name, rules, start):
                info = dict(family=name, start=start, age=age, reset=reset, phase=phase)
                yield dict(**info, sample="all", reach=1., **reduce_row(row))
                if reached is not None and age and reached.any():
                    yield dict(**info, sample="kept", reach=float(reached.mean()),
                               **reduce_row(row, reached))
                if start == .5 and age == 60 and rules is not None:
                    for i, seed in enumerate(SEEDS):
                        yield dict(**info, sample=seed, reach=1.,
                                   **{k: float(v[i].mean()) for k, v in row.items()})


def main(folder):
    with (folder / "four-way.csv").open("w") as table, (folder / "four-way-pairs.csv").open("w") as pairs:
        writers = [csv.writer(f, lineterminator="\n") for f in (table, pairs)]
        for i, row in enumerate(results()):
            if i == 0:
                for writer in writers:
                    writer.writerow(row.keys())
            writers[isinstance(row["sample"], int)].writerow(
                f"{v:.10g}" if isinstance(v, float) else v for v in row.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=ROOT)
    main(parser.parse_args().folder)
