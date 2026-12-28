"""Can two exchangeable hands learn different jobs? See roles-protocol.md."""

import csv
import sys
from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import fsum, isclose
from typing import NamedTuple

from discovery import LAST, Rule, offspring, red
from escape import TICKS, excess

MID = LAST // 2
CHECKPOINT = 2 * TICKS
POLICIES = ("compete", "share", "assigned", "immediate", "pause")
RED = tuple(red(1.0, j) for j in range(LAST + 1))


class Pair(NamedTuple):
    angles: tuple
    active: int
    pending: bool = False
    signs: tuple = (0, 0)


def initial(index):
    return {Pair((index, index), active): 0.5 for active in (0, 1)}


def select(pair, cue, policy):
    """Vote using the pre-mutation predictions. Ties clear a pending vote."""
    a = pair.active
    if policy == "assigned":
        vote = a != int(cue == "B")
    else:
        # The larger angle predicts blue more strongly.
        gap = pair.angles[1 - a] - pair.angles[a]
        vote = gap > 0 if cue == "B" else gap < 0
    switch = vote and (pair.pending or policy == "immediate")
    return pair._replace(active=1 - a if switch else a, pending=vote and not switch)


@lru_cache(None)
def children(index, sign, cue, trials, motion):
    if not trials:
        return (((index, sign), 1.0),)
    law = offspring(index, sign, cue, Rule(trials, inertia=motion))
    # With motion off, all directions have identical futures.
    return tuple(((j, d if motion else 0), p) for (j, d), p in law)


@lru_cache(None)
def transition(pair, cue, policy, motion):
    chosen = select(pair, cue, policy)
    if policy == "pause" and chosen.pending:
        return ((chosen, 1.0),)
    if policy == "share":
        budgets = (1, 1)
    else:
        # In the one-trial control, block the idle trial instead of reallocating it.
        n = 1 if policy == "one" else 2
        budgets = (n, 0) if chosen.active == 0 else (0, n)
    variants = [children(j, d, cue, m, motion)
                for j, d, m in zip(pair.angles, pair.signs, budgets)]
    return tuple((Pair((i, j), chosen.active, chosen.pending, (u, v)), p * q)
                 for ((i, u), p), ((j, v), q) in product(*variants))


def orientation(pair):
    """+1 for a blue slot 0 and red slot 1, -1 for the reverse, 0 otherwise."""
    i, j = pair.angles
    return int(i > MID > j) - int(j > MID > i)


def correct(pair, blue):
    j = pair.angles[pair.active]
    return j > MID if blue else j < MID


class Scores(NamedTuple):
    cost: float
    correct: float
    split: float
    blue0: float
    blue1: float
    strong: float
    exact: float
    continuous: float


def scores(law, survivors, blue):
    q = 0.01 if blue else 0.99
    costs = [excess(k, q) for k in RED]
    left = fsum(w for p, w in law.items() if orientation(p) == 1)
    right = fsum(w for p, w in law.items() if orientation(p) == -1)
    return Scores(
        fsum(w * costs[p.angles[p.active]] for p, w in law.items()),
        fsum(w for p, w in law.items() if correct(p, blue)), left + right, left, right,
        fsum(w for p, w in law.items()
             if RED[min(p.angles)] >= 0.9 and RED[max(p.angles)] <= 0.1),
        fsum(w for p, w in law.items() if min(p.angles) == 0 and max(p.angles) == LAST),
        fsum(survivors.values()))


def advance(law, survivors, policy, motion, blue, accuracy):
    """The second distribution tracks uninterrupted retention for the scorer."""
    b = accuracy if blue else 1 - accuracy
    nxt, kept = defaultdict(float), defaultdict(float)
    for pair, mass in law.items():
        tagged = survivors.get(pair, 0.0)
        for cue, weight in (("B", b), ("R", 1 - b)):
            if not weight:
                continue
            for child, prob in transition(pair, cue, policy, motion):
                nxt[child] += mass * weight * prob
                if tagged and orientation(child) == orientation(pair):
                    kept[child] += tagged * weight * prob
    assert isclose(fsum(nxt.values()), 1, rel_tol=0, abs_tol=1e-12)
    return dict(nxt), dict(kept)


def train(index, policy, motion, accuracy, regimes, first=None):
    """Yield the law and one-tick scores after each decision. Never reset at a switch."""
    law = initial(index) if first is None else {Pair((index, index), first): 1.0}
    survivors = {}
    for tick, blue in enumerate(regimes, 1):
        law, survivors = advance(law, survivors, policy, motion, blue, accuracy)
        if tick == CHECKPOINT:
            survivors = {p: w for p, w in law.items() if orientation(p)}
        yield law, scores(law, survivors, blue)


class Probe(NamedTuple):
    blue_cost: float
    red_cost: float
    mean_cost: float
    erased_cost: float
    blue_correct: float
    red_correct: float
    both_correct: float


@lru_cache(None)
def frozen(pair, policy, accuracy, blue, ticks):
    """Conditional cost and final success probability. Only the selector can change."""
    if ticks == 0:
        return 0.0, float(correct(pair, blue))
    b = accuracy if blue else 1 - accuracy
    q = 0.01 if blue else 0.99
    cost = success = 0.0
    for cue, weight in (("B", b), ("R", 1 - b)):
        chosen = select(pair, cue, policy)
        rest, hit = frozen(chosen, policy, accuracy, blue, ticks - 1)
        cost += weight * (excess(RED[chosen.angles[chosen.active]], q) + rest)
        success += weight * hit
    return cost, success


def probe(law, policy, accuracy, ticks=TICKS):
    """Two independent futures share the same trained pair, including selector bits."""
    terms = []
    for pair, mass in law.items():
        bc, bp = frozen(pair, policy, accuracy, True, ticks)
        rc, rp = frozen(pair, policy, accuracy, False, ticks)
        # Duplicating the incumbent gives the same readout under either selection.
        k = RED[pair.angles[pair.active]]
        erased = ticks * (excess(k, 0.01) + excess(k, 0.99)) / 2
        terms.append([mass * v for v in (bc, rc, (bc + rc) / 2, erased, bp, rp, bp * rp)])
    return Probe(*(fsum(col) for col in zip(*terms)))


def schedule(blocks, steady=False):
    return [steady or i % 2 == 0 for i in range(blocks) for _ in range(TICKS)]


def designs():
    for index in (MID, 0):
        for policy in POLICIES:
            yield index, policy, False, 0.90
        for policy in ("compete", "pause"):
            yield index, policy, True, 0.90
    yield MID, "one", False, 0.90
    for policy, accuracy in product(("compete", "share", "pause"), (0.75, 0.95)):
        yield MID, policy, False, accuracy


def schedules(index, policy, motion, accuracy):
    main = index == MID and not motion and accuracy == 0.9
    long_run = main and policy in ("compete", "pause")
    yield "alternating", schedule(20 if long_run else 4), None
    yield "steady", schedule(2, steady=True), None
    if main and policy == "compete":
        # Keep the initial active slot fixed and exchange the order of colours.
        yield "slot0_BR", schedule(2), 0
        yield "slot0_RB", [not b for b in schedule(2)], 0


def rows():
    for index, policy, motion, accuracy in designs():
        for name, regimes, first in schedules(index, policy, motion, accuracy):
            cost = 0.0
            run = train(index, policy, motion, accuracy, regimes, first)
            for t, (law, s) in enumerate(run, 1):
                cost += s.cost
                if t % TICKS:
                    continue
                values = [cost, *s[1:-1], s.continuous if t >= CHECKPOINT else None]
                if t == CHECKPOINT:
                    values.extend(probe(law, policy, accuracy))
                else:
                    values.extend([None] * len(Probe._fields))
                yield (RED[index], policy, int(motion), accuracy, name, t,
                       "B" if regimes[t - 1] else "R", *values)
                cost = 0.0
        frozen.cache_clear()


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("start_red", "policy", "motion", "accuracy", "schedule", "tick",
                     "regime", "block_cost", *Scores._fields[1:], *Probe._fields))
    for row in rows():
        writer.writerow((*row[:7], *("" if x is None else f"{x:.9f}" for x in row[7:])))


if __name__ == "__main__":
    main()
