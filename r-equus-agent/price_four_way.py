"""Exact fourth-decision price of the slow record, plus matched cue replays."""

import csv
from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import isclose
import sys
from typing import NamedTuple

from feedback_price import JOBS
from four_way import MOMENTUM, SEEDS, SLOW, winners
from learn_norm import cost, miss_chance, transition
from one_hand import HALF, State, probability


class Memory(NamedTuple):
    angle: float = HALF
    fast: int = 0
    slow: int = 0
    miss: bool = False


def move(name, rule, s, cue, force=None):
    """Scalar replay independent of the batch code. Force only the action at half."""
    p = probability(s.angle)
    half = p == .5
    if not half and .05 < p < .95:
        return Memory(transition(State(s.angle), cue, 1).state.value), "update"
    objection = half or (p > .5) == (cue == "B")
    sign = 1 if cue == "R" else -1
    scale = 8 if name == "fine" else 1
    if name in MOMENTUM:
        z = round(2 * s.fast / 3) + sign * 3 * scale
    elif objection:
        z = s.fast + sign if s.fast * sign > 0 else sign
    else:
        z = 0
    h = rule[(0 if half else 2) + s.miss]
    if name in SLOW:
        h = max(1, min(9, h + s.slow * rule[4 if half else 5]))
    release = objection and h != (17 if name == "long" else 9) and sign * z >= scale*h
    if force is not None:
        assert half
        release = force
    if release:
        return Memory(transition(State(HALF), cue, 1).state.value), "release"
    cap = 63 if name in ("long", "fine") else 7
    return Memory(s.angle, min(cap, max(-cap, z)), s.slow), "hold"


def report(name, moved, event, miss):
    m = 0
    if name in SLOW and event == "hold":
        inc = -1 if miss and not name.endswith("clock") else 1
        m = min(3, max(-3, round(.8 * moved.slow) + inc))
    return moved._replace(slow=m, miss=miss)


def prefixes(name, rule):
    """All reachable short and fine records with the three job masses retained."""
    for cues in product("RB", repeat=4):
        for bills in product((False, True), repeat=3):
            state = Memory()
            for cue, miss in zip(cues, bills):
                moved, event = move(name, rule, state, cue)
                if event != "hold":
                    break
                state = report(name, moved, event, miss)
            else:
                masses = []
                for q, prior, blue in JOBS:
                    b, m, r = cues.count("B"), sum(bills), miss_chance(.5, q)
                    masses.append(prior * blue**b * (1-blue)**(4-b) * r**m * (1-r)**(3-m))
                yield ("".join(cues), bills[-1]), state, masses


def continuation(name, rule, q, blue):
    """Average over future cues and actual bills, never reuse a forced bill."""
    @lru_cache(None)
    def future(s, ticks):
        return sum(w * charge(*move(name, rule, s, cue), ticks)
                   for cue, w in (("B", blue), ("R", 1-blue)))

    @lru_cache(None)
    def charge(moved, event, ticks):
        p = probability(moved.angle)
        value = cost(p, q)
        if ticks > 1:
            r = miss_chance(p, q)
            value += sum(w * future(report(name, moved, event, miss), ticks-1)
                         for miss, w in ((False, 1-r), (True, r)))
        return value
    return charge


def cell_price(cells):
    """Compare two minima, the learned gate and a one-choice readout ablation."""
    mass, hold, release, actual, masked = map(sum, zip(*cells))
    short = min(hold, release)
    fine = sum(min(h, r) for _, h, r, _, _ in cells)
    price = short - fine
    gap = sum(abs(h-r) for _, h, r, _, _ in cells) - abs(hold-release)
    assert isclose(2*price, gap, abs_tol=1e-12)
    assert actual >= fine - 1e-12
    return mass, short, fine, actual, price, short-actual, mass if price > 1e-14 else 0., masked-actual


@lru_cache(None)
def price(name, rule):
    # First pool all hidden jobs and histories within the SAME observable reading.
    observed = defaultdict(lambda: defaultdict(lambda: [0., 0., 0.]))
    for key, state, weights in prefixes(name, rule):
        row = observed[key][state]
        for i, w in enumerate(weights):
            row[i] += w
    charges = [continuation(name, rule, q, blue) for q, _, blue in JOBS]
    totals = []
    for ticks in (1, 9):
        rows = []
        for (cues, _), fine in observed.items():
            assert len({s.fast for s in fine}) == 1
            cells = []
            for s, weights in fine.items():
                options = [move(name, rule, s, cues[-1], action) for action in (False, True)]
                costs = [sum(w * fn(*option, ticks) for fn, w in zip(charges, weights))
                         for option in options]
                actual = options.index(move(name, rule, s, cues[-1]))
                # Additional diagnostic. Hide the field only from the threshold
                # for this choice. Do not erase it from the subsequent state.
                masked = move(name, rule, s._replace(slow=0), cues[-1])[1] == "release"
                cells.append((sum(weights), *costs, costs[actual], costs[masked]))
            rows.append(cell_price(cells))
        # Unnormalised. Sum over seeds first when conditioning on reaching tick four.
        totals.append(tuple(map(sum, zip(*rows))) if rows else (0.,)*8)
    return totals


def matches(name, rule, cues, other):
    """Same recent report and readings. Both copies must actually reach the choice."""
    for passed in (True, False):
        pair = []
        for earlier in ((False, False), other):
            s = Memory()
            for cue, miss in zip(cues, (*earlier, not passed)):
                moved, event = move(name, rule, s, cue)
                if event != "hold":
                    break
                s = report(name, moved, event, miss)
            else:
                pair.append(move(name, rule, s, cues[-1])[1] == "release")
        yield tuple(pair) if len(pair) == 2 else ()


def main():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("family", "seed", "through", "reach", "short", "fine", "actual",
                  "price", "saved", "reversal_mass", "readout_saving"))
    for name, group in winners():
        if name in SLOW:
            for seed, rule in zip(SEEDS, group):
                for tick, row in zip((4, 12), price(name, tuple(map(int, rule)))):
                    out.writerow((name, seed, tick, *(f"{x:.12g}" for x in row)))


if __name__ == "__main__":
    main()
