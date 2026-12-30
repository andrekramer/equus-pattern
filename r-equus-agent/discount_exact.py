"""Exact paired comparisons for rare quiet survivors of the two practice laws."""

from collections import defaultdict
from functools import lru_cache
from math import fsum

from learn_norm import miss_chance
from one_hand import probability, TICKS
from price_four_way import Memory, move
from train_discount import FAST, SEEDS, family


def bill(rule, moved, event, miss):
    """Independent scalar implementation for a separate-cap winner."""
    score = 0
    if event == "hold":
        prior = min(round(.8 * moved.slow), rule[6 + int(miss)])
        score = min(3, max(-3, prior + (-1 if miss else 1)))
    return moved._replace(slow=score, miss=miss)


def joint(name, a, b, ticks):
    """Retain the subdistribution on which both learners held throughout."""
    law = {(Memory(), Memory()): 1.}

    @lru_cache(None)
    def edges(left, right):
        out = []
        for cue in "RB":
            l, act = move(name, a, left, cue)
            r, other = move(name, b, right, cue)
            if act == other == "hold":
                # Both issued half. A shared bill coin therefore yields the same report.
                for miss, prob in ((False, .95), (True, .05)):
                    out.append(((bill(a, l, act, miss), bill(b, r, other, miss)), .5 * prob))
        return out

    for _ in range(ticks):
        nxt = defaultdict(float)
        for pair, mass in law.items():
            for new, chance in edges(*pair):
                nxt[new] += mass * chance
        law = nxt
    return law


def continuation(name, rule, q, ticks=TICKS):
    """Expected protection or sustained delay from a given surviving state."""
    blue = .5 if q == .5 else .9

    @lru_cache(None)
    def after(state, left, tail):
        if not left:
            if q == .5:
                return 1.
            return ticks-tail if tail >= 3 else float(ticks)
        options = (("B", 1.),) if left == ticks else (("R", 1-blue), ("B", blue))
        total = 0.
        for cue, chance in options:
            moved, event = move(name, rule, state, cue)
            if q == .5 and event != "hold":
                continue  # Once away, continuous protection is lost.
            p = probability(moved.angle)
            miss = miss_chance(p, q)
            n = tail+1 if p < .5 else 0
            for failure, weight in ((False, 1-miss), (True, miss)):
                new = bill(rule, moved, event, failure)
                total += chance * weight * after(new, left-1, n)
        return total

    return after


def exact(groups):
    """Integrate over histories missed by simulation. Pool by probability mass."""
    saved = dict(groups)
    for fast in FAST:
        name = family(fast, "separate")
        for i, seed in enumerate(SEEDS):
            rules = [tuple(map(int, saved[fast, "separate", p][i])) for p in ("0", "75")]
            shared = joint(name, *rules, 60)
            for j, (label, rule) in enumerate(zip(("0", "75"), rules)):
                single = joint(name, rule, rule, 60)
                row = dict(fast=fast, practice=label, seed=seed,
                           survival=fsum(single.values()), common=fsum(shared.values()))
                for key, q in (("kept_mass", .5), ("delay_mass", .01)):
                    fn = continuation(name, rule, q)
                    row[key] = fsum(mass * fn(pair[j], TICKS, 0) for pair, mass in shared.items())
                    fn.cache_clear()
                yield row
