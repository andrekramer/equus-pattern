"""Three useful responses, two places. See competition-protocol.md."""

import csv
import sys
from collections import defaultdict
from functools import lru_cache
from itertools import combinations_with_replacement, permutations
from math import fsum, isclose, prod
from typing import NamedTuple

from escape import TICKS, excess
from roles import LAST, MID, RED


POLE = {"B": LAST, "E": MID, "R": 0}
OPTIMUM = {"B": 0.01, "E": 0.5, "R": 0.99}
ORDERS = tuple(map("".join, permutations(POLE)))
TOL = 1e-14  # Equal distances can differ in the last bits of cos(theta)^2.


class State(NamedTuple):
    angles: tuple
    active: int = 0
    pending: int = -1


def readings(target, sensor, accuracy):
    if sensor == "original":
        blue = {"B": accuracy, "E": 0.5, "R": 1 - accuracy}[target]
        return (("B", blue), ("R", 1 - blue))
    p = {c: accuracy if c == target else (1 - accuracy) / 2 for c in POLE}
    if sensor == "colours":
        return tuple((c, p[c] + p["E"] / 2) for c in "BR")
    if sensor == "three":
        return tuple(p.items())
    raise ValueError(sensor)


def in_band(k, target):
    """Extend the same closed one-step bands to a computed probability."""
    j = POLE[target]
    return RED[min(j + 1, LAST)] - TOL <= k <= RED[max(j - 1, 0)] + TOL


@lru_cache(None)
def stored(angles):
    return frozenset(c for c, pole in POLE.items() if any(abs(j - pole) <= 1 for j in angles))


@lru_cache(None)
def outputs(angles, mode):
    values = tuple(RED[j] for j in angles)
    if mode == "mean":
        assert len(angles) == 2
        return (*values, sum(values) / 2)
    return values


def winners(state, cue, mode):
    gap = [abs(k - RED[POLE[cue]]) for k in outputs(state.angles, mode)]
    best = min(gap)
    tied = [i for i, d in enumerate(gap) if d <= best + TOL]
    for i in (state.active, state.pending):
        if i in tied:
            return [i]
    return tied


@lru_cache(None)
def transition(state, cue, mode):
    """The policy sees one cue. The target regime never enters this function."""
    choices = winners(state, cue, mode)
    law = defaultdict(float)
    for winner in choices:
        a, pending = state.active, -1
        if winner == state.pending:
            a = winner
        elif winner != a:
            pending = winner
        angles = state.angles
        if mode != "live":
            law[State(angles, a, pending)] += 1 / len(choices)
            continue
        # Two fair proposals. Only moves towards the cue survive, stopping at its pole.
        gap = POLE[cue] - angles[a]
        direction = 1 if gap > 0 else -1
        for steps, w in enumerate((0.25, 0.5, 0.25)):
            j = angles[a] + direction * min(steps, abs(gap))
            child = angles[:a] + (j,) + angles[a+1:]
            law[State(child, a, pending)] += w / len(choices)
    return tuple(law.items())


def unlabel(state):
    """Merge permutations of interchangeable hands, preserving both votes."""
    # The virtual mean is a distinguished output. Never relabel it.
    slots = [state.active]
    if state.pending != -1:
        slots.append(state.pending)
    idle = sorted(j for i, j in enumerate(state.angles) if i not in slots)
    return State(tuple(state.angles[i] for i in slots) + tuple(idle),
                 0, 1 if state.pending != -1 else -1)


@lru_cache(None)
def kernel(state, channel, mode):
    law = defaultdict(float)
    for cue, weight in channel:
        if weight:
            for child, p in transition(state, cue, mode):
                law[child if mode == "mean" else unlabel(child)] += weight * p
    assert isclose(fsum(law.values()), 1, abs_tol=1e-14, rel_tol=0)
    return tuple(law.items())


def block(law, channel, ticks=TICKS):
    """Advance even a subpopulation without renormalising its mass."""
    total = fsum(law.values())
    for _ in range(ticks):
        nxt = defaultdict(float)
        for state, w in law.items():
            for child, p in kernel(state, channel, "live"):
                nxt[child] += w * p
        law = nxt
        assert isclose(fsum(law.values()), total, abs_tol=1e-12, rel_tol=0)
    return law


class Retention(NamedTuple):
    prior_both: float
    old_only: float
    first_new: float
    second_new: float
    all_three: float
    under_two: float


def train(hands, order, sensor, accuracy):
    channels = [readings(c, sensor, accuracy) for c in order]
    # Every initial choice has the same representative after unlabelling.
    law = {State((MID,) * hands): 1.0}
    for channel in channels[:2]:
        law = block(law, channel)
    old = frozenset(order[:2])
    # In the BRR control 'new' still denotes the missing third response E.
    new = frozenset(POLE) - old
    eligible = {s: w for s, w in law.items() if old <= stored(s.angles)}
    total = fsum(eligible.values())
    counts = defaultdict(float)
    for s, w in block(eligible, channels[2]).items():
        counts[stored(s.angles)] += w / total
    retention = Retention(total, counts[old], counts[new | {order[0]}],
                          counts[new | {order[1]}], counts[frozenset(POLE)],
                          fsum(w for labels, w in counts.items() if len(labels) < 2))
    assert isclose(fsum(retention[1:]), 1, abs_tol=1e-12, rel_tol=0)
    return block(law, channels[2]), retention


def oracle(angles, target):
    return TICKS * min(excess(RED[j], OPTIMUM[target]) for j in angles)


def floor(hands):
    """Cheapest fixed grid menu with immediate perfect selection."""
    return min((fsum(oracle(a, c) for c in POLE) / len(POLE), a)
               for a in combinations_with_replacement(range(LAST + 1), hands))


@lru_cache(None)
def future(state, target, channel, mode, ticks):
    """Expected remaining cost and final success given a shared starting state."""
    if ticks == 0:
        k = outputs(state.angles, mode)[state.active]
        return 0.0, float(in_band(k, target))
    cost = hit = 0.0
    for child, w in kernel(state, channel, mode):
        k = outputs(child.angles, mode)[child.active]
        rest, good = future(child, target, channel, mode, ticks - 1)
        cost += w * (excess(k, OPTIMUM[target]) + rest)
        hit += w * good
    return cost, hit


def probe(law, sensor, accuracy, mode, ticks=TICKS):
    """Accumulate branch scores and the joint success of the three copies."""
    channels = {c: readings(c, sensor, accuracy) for c in POLE}
    costs = defaultdict(float)
    hits = defaultdict(float)
    joint = 0.0
    for s, w in law.items():
        answers = [future(s, c, channel, mode, ticks) for c, channel in channels.items()]
        joint += w * prod(hit for _, hit in answers)
        for c, (cost, hit) in zip(POLE, answers):
            costs[c] += w * cost
            hits[c] += w * hit
    return {c: (costs[c], hits[c], joint) for c in POLE}


def designs():
    yield 2, "original", 0.90
    yield 2, "colours", 0.90
    for accuracy in (0.75, 0.90, 0.95):
        yield 2, "three", accuracy
    yield 3, "three", 0.90


def rows():
    for hands, sensor, accuracy in designs():
        main = (hands, sensor, accuracy) == (2, "three", 0.90)
        for order in ORDERS + (("BRR",) if main else ()):
            law, retention = train(hands, order, sensor, accuracy)
            frozen = probe(law, sensor, accuracy, "frozen")
            live = probe(law, sensor, accuracy, "live")
            mean = probe(law, sensor, accuracy, "mean") if hands == 2 else {}
            for c in POLE:
                present = fsum(w for s, w in law.items() if c in stored(s.angles))
                best = fsum(w * oracle(s.angles, c) for s, w in law.items())
                yield (hands, sensor, accuracy, order, c, *retention, present, best,
                       *frozen[c], *live[c], *mean.get(c, (None,) * 3))
        future.cache_clear()
        kernel.cache_clear()


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("hands", "sensor", "accuracy", "order", "target", *Retention._fields,
                     "stored", "oracle_cost",
                     *(f"{mode}_{metric}" for mode in ("frozen", "live", "mean")
                       for metric in ("cost", "end", "joint"))))
    for row in rows():
        writer.writerow((*row[:5], *("" if x is None else f"{x:.9f}" for x in row[5:])))


if __name__ == "__main__":
    main()
