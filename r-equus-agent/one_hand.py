"""Exact one-hand control experiment. See one-hand-protocol.md."""

import argparse
from collections import defaultdict
import csv
from math import acos, cos, exp, fsum, isclose, log, pi, sin, sqrt
import sys
from typing import NamedTuple

TICKS = 12
HALF = pi / 4
SOFT = {"original": 0, "soft001": 0.001, "soft01": 0.01, "soft1": 0.1}
FLAT = (*SOFT, "average", "hold")
CONTROLS = ("no_reset", "free_half", "commit", "flip")
THRESHOLDS = range(2, 7)


class Policy(NamedTuple):
    rule: str
    rate: float = 1.0
    threshold: int = 3

    @property
    def label(self):
        if self.rule == "gate":
            return f"gate-{self.threshold}"
        if self.rule in SOFT or self.rule == "average":
            return f"{self.rule}-{self.rate:.2f}"
        return self.rule


class State(NamedTuple):
    # Angle, average, or signed Bayes evidence count, plus pending votes.
    value: float
    run: int = 0


class Move(NamedTuple):
    state: State
    red: float
    event: str
    committed: bool = False


def initial(policy, start):
    if policy.rule == "bayes":
        return State(0)
    if policy.rule in ("average", "hold"):
        return State(start)
    angle = HALF if start == 0.5 else acos(sqrt(start))
    if policy.rule == "commit":
        angle = commit(angle)
    return State(angle)


def probability(angle):
    if angle == HALF:
        return 0.5
    return 0.0 if angle == pi / 2 else cos(angle)**2


def commit(angle):
    p = probability(angle)
    if p >= 0.95:
        return 0.0
    if p <= 0.05:
        return pi / 2
    return angle


def step(policy, state, cue):
    """Read only the current cue and the learner's retained state."""
    rule = policy.rule
    x = state.value
    if rule == "hold":
        return Move(state, x, "idle")
    if rule == "average":
        k = x + policy.rate * (int(cue == "R") - x)
        return Move(State(k), k, "update")
    if rule == "bayes":
        count = x + (1 if cue == "B" else -1)
        odds = 9.0**count / 99
        logit = (1 - odds) / (1 + odds) * log(99)
        return Move(State(count), 1 / (1 + exp(-logit)), "update")

    p = probability(x)
    event = "update"
    if rule not in SOFT:
        at_half = p == 0.5 and rule != "free_half"
        if at_half or p >= 0.95 or p <= 0.05:
            sign = 1 if cue == "R" else -1
            if not at_half and (p > 0.5) == (cue == "R"):
                run = 0
            else:
                run = state.run + sign if state.run * sign > 0 else sign
            if abs(run) < policy.threshold:
                return Move(State(x, run), p, "hold")
            if rule == "flip":
                return Move(State(pi / 2 - x), 1 - p, "flip")
            event = "release"
            if not at_half and rule != "no_reset":
                x, p, event = HALF, 0.5, "reset"

    epsilon = SOFT.get(rule, 0)
    gain_p = (p + epsilon) / (1 + 2 * epsilon)
    target = 0 if cue == "R" else pi / 2
    angle = x + policy.rate * sqrt(gain_p * (1 - gain_p)) * sin(target - x)
    saved = commit(angle) if rule == "commit" else angle
    return Move(State(saved), probability(saved), event, saved != angle)


def trace(policy, start, cues):
    state = initial(policy, start)
    for cue in cues:
        move = step(policy, state, cue)
        yield move
        state = move.state


class Score(NamedTuple):
    cost: float
    any_blue: float
    wait: float
    last_blue: float
    sustained: float
    delay: float
    kept_half: float
    holds: float
    releases: float
    resets: float
    commits: float
    flips: float
    updates: float

    def charged(self, price=0.01):
        return self.cost + price * (self.holds + self.releases + self.commits + self.flips)


def evaluate(policy, start, ticks=TICKS):
    """Visit every prefix once. Group leaves by first cue and blue count.

    Within a group all strings have equal probability under every sensor law.
    The extra state in visit belongs entirely to the scorer.
    """
    init = initial(policy, start)
    snapped = policy.rule == "commit" and start not in (0, 1) and init.value in (0, pi / 2)
    groups = defaultdict(list)
    rare, common, fair = -log(0.01), -log(0.99), log(2)

    def visit(state, t, first, blues, red_cost, blue_cost, even_cost,
              wait, tail, kept, holds, releases, resets, commits, flips):
        for cue in "RB":
            move = step(policy, state, cue)
            k, event = move.red, move.event
            neg_entropy = k * log(k) + (1 - k) * log(1 - k) if 0 < k < 1 else 0.0
            r = red_cost + (neg_entropy + k * common + (1 - k) * rare)
            b = blue_cost + (neg_entropy + k * rare + (1 - k) * common)
            e = even_cost + (neg_entropy + fair)
            n = blues + (cue == "B")
            w = min(wait, t) if k < 0.5 else wait
            length = tail + 1 if k < 0.5 else 0
            same = kept and k == 0.5
            h = holds + (event == "hold")
            a = releases + (event in ("reset", "release"))
            z = resets + (event == "reset")
            c = commits + move.committed
            f = flips + (event == "flip")
            if t + 1 < ticks:
                visit(move.state, t+1, first or cue, n, r, b, e, w, length, same, h, a, z, c, f)
            else:
                sustained = length >= 3
                delay = ticks - length if sustained else ticks
                updates = 0 if policy.rule == "hold" else ticks - h - f
                groups[first or cue, n].append((
                    r, b, e, w < ticks, w, length > 0, sustained, delay,
                    same, h, a, z, c, f, updates))

    visit(init, 0, "", 0, 0, 0, 0, ticks, 0, True, 0, 0, 0, int(snapped), 0)
    totals = [(cue, n, len(rows), tuple(map(fsum, zip(*rows))))
              for (cue, n), rows in groups.items()]
    scores = {}
    for i, (regime, blue) in enumerate((("steady", .1), ("switch", .9), ("even", .5))):
        if regime == "even" and start != .5:
            continue
        for first in ("any", "B"):
            terms = []
            for cue, n, count, sums in totals:
                if first == "B" and cue != first:
                    continue
                weight = blue**(n - (first == "B")) * (1 - blue)**(ticks - n)
                terms.append([count * weight, sums[i] * weight,
                              *(s * weight for s in sums[3:])])
            mass, *values = map(fsum, zip(*terms))
            assert isclose(mass, 1.0, abs_tol=1e-12)
            scores[regime, first] = Score(*values)
    return scores


def policies(start):
    yield Policy("hold")
    for rule in (*SOFT, "average"):
        rates = range(1, 101) if start != .5 else (25, 50, 100)
        for rate in rates:
            yield Policy(rule, rate/100)
    for h in THRESHOLDS:
        yield Policy("gate", threshold=h)
    for rule in CONTROLS:
        yield Policy(rule)
    if start != .5:
        yield Policy("bayes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", metavar="CUES", help="show actions for a cue string")
    parser.add_argument("--start", type=float, default=.99, choices=(.5, .99, 1.0))
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if args.trace is not None:
        if not args.trace or set(args.trace) - set("RB"):
            parser.error("use a nonempty string of R and B")
        writer.writerow(("rule", "tick", "cue", "pending", "event", "committed", "red"))
        for policy in policies(args.start):
            if policy.rule in FLAT and policy.label not in (
                    "original-1.00", "soft01-1.00", "average-0.25"):
                continue
            for i, m in enumerate(trace(policy, args.start, args.trace)):
                writer.writerow((policy.label, i+1, args.trace[i], m.state.run,
                                 m.event, m.committed, f"{m.red:.9f}"))
        return
    writer.writerow(("start", "rule", "regime", "first", *Score._fields, "charged"))
    for start in (.99, 1.0, .5):
        for policy in policies(start):
            for (regime, first), s in evaluate(policy, start).items():
                writer.writerow((start, policy.label, regime, first,
                                 *(f"{x:.12g}" for x in (*s, s.charged()))))


if __name__ == "__main__":
    main()
