"""Summaries of the frozen four-way runs. No search or selection on test data."""

import csv
from collections import Counter
from math import sqrt
from statistics import mean, stdev

from evaluate_four_way import (FLAT, ROOT, SEEDS, SLOW, TICKS, branch, draws,
                               initial, quiet, walk, winners)
from match_one_hand import Point, frontier, match
from price_four_way import matches


def rows(file="four-way.csv"):
    with (ROOT / file).open() as source:
        yield from csv.DictReader(source)


def main_rows():
    return {(r["family"], int(r["age"]), r["phase"]): r for r in rows()
            if r["sample"] == "all" and r["start"] == "0.5" and r["reset"] == "intact"}


def differences():
    data = {(r["family"], r["reset"], r["phase"], int(r["sample"])): r
            for r in rows("four-way-pairs.csv")}
    for a, b in (("balance", "run"), ("both", "momentum"), ("momentum", "run"),
                 ("both", "balance"), ("balance", "clock"), ("both", "momentum-clock"),
                 ("balance", "clear-slow"), ("both", "clear-slow")):
        print(a, "minus", b, "  mean, interval, positive pairs")
        for phase, field in (("quiet", "kept"), ("steady", "kept"), ("steady", "cost"),
                             ("switch", "delay"), ("switch", "cost")):
            if b == "clear-slow" and phase == "quiet":
                continue
            other = (a, b) if b == "clear-slow" else (b, "intact")
            delta = [float(data[a, "intact", phase, s][field]) -
                     float(data[(*other, phase, s)][field]) for s in SEEDS]
            m, e = mean(delta), 2 * stdev(delta) / sqrt(len(delta))
            print(f"  {phase} {field}: {m:.5f} [{m-e:.5f}, {m+e:.5f}]",
                  sum(x > 0 for x in delta))


def comparisons(include_clocks=False):
    table = main_rows()

    def point(n):
        a, b = table[n, 60, "steady"], table[n, 60, "switch"]
        return Point(n, 1-float(a["kept"]), float(b["delay"]),
                     float(b["cost"]), float(a["cost"]))

    # A lottery draws ONE of the simpler rules before the quiet spell begins.
    candidates = [point(n) for n in ["run", "momentum", "old", "long", "fine", *FLAT]]
    if include_clocks:
        candidates.extend(point(n) for n in ("clock", "momentum-clock"))
    for x in ("alarm", "steady_cost"):
        for y in ("delay", "switch_cost"):
            hull = frontier(candidates, x, y)
            for name in ("balance", "both"):
                gate = point(name)
                budget = getattr(gate, x)
                a, b, w = match(hull, x, budget)
                assert (1-w)*getattr(a, x) + w*getattr(b, x) <= budget + 1e-10
                limit = (1-w)*getattr(a, y) + w*getattr(b, y)
                yield name, x, budget, y, getattr(gate, y), limit, a.rule, b.rule, w


def common_histories():
    """Additional diagnostic. Keep only paired histories that BOTH rules held."""
    rules = dict(winners())
    prior, stream = draws(.5, 0, 60), draws(.5, 61, TICKS)
    shape = prior[0, 0].shape
    for a, b in (("run", "balance"), ("momentum", "both")):
        samples = {}
        for name in (a, b):
            gen = (name, rules[name].T[:, :, None], .5)
            _, state, before = next(walk(*gen, initial(.5, shape), *quiet(.5, prior), (60,)))
            steady, switched = (next(walk(*gen, state, *branch(.5, stream, change),
                                          (TICKS,)))[2] for change in (False, True))
            samples[name] = before["kept"], steady["kept"], switched["delay"], switched["cost"]
        kept = samples[a][0] & samples[b][0]
        print("Common histories", int(kept.sum()), "of", kept.size)
        for name in (a, b):
            print(name, "kept, delay, KL", *(round(float(v[kept].mean()), 6)
                                             for v in samples[name][1:]))


def fourth_choice():
    prices = list(rows("four-way-price.csv"))
    for name, group in winners():
        if name not in SLOW:
            continue
        print(name, "half gain counts", Counter(group[:, 4].tolist()))
        for cues in ("RBRB", "RBRR"):
            # PP-miss vs P-miss-miss, then PP-miss vs three misses.
            for early in ((False, True), (True, True)):
                pairs = [list(matches(name, tuple(map(int, rule)), cues, early))[1]
                         for rule in group]
                print(cues, early, Counter(pairs))
        for tick in ("4", "12"):
            part = [r for r in prices if r["family"] == name and r["through"] == tick]
            mass = sum(float(r["reach"]) for r in part)
            print("Through", tick, "reach", round(mass/len(part), 6))
            for key in ("short", "fine", "actual", "price", "saved", "reversal_mass", "readout_saving"):
                print(key, round(sum(float(r[key]) for r in part)/mass, 6))


if __name__ == "__main__":
    differences()
    for clocks in (False, True):
        print("Reference includes clocks:", clocks)
        for row in comparisons(clocks):
            print(*(round(x, 6) if isinstance(x, float) else x for x in row))
    common_histories()
    fourth_choice()
