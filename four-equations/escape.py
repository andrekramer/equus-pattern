"""Two-colour control test. See escape-protocol.md for the fixed comparisons."""

import argparse
import csv
from itertools import product
from math import acos, cos, fsum, isclose, log, pi, sin, sqrt
import sys
from typing import NamedTuple


TICKS = 12
ROTORS = ("original", "softened", "bit", "latch")
SELECTORS = ("duplicate", "latest", "confirm")
RULES = ROTORS + ("average",) + SELECTORS


class State(NamedTuple):
    # Angle for a rotor, red probability for the average or a fixed hand.
    value: float
    other: float = 0.0
    active: int = 0
    pending: bool = False


def initial(rule, start):
    if rule in ROTORS:
        return State(acos(sqrt(start)))
    return State(start, start if rule == "duplicate" else 0.0)


def forecast(angle):
    # Respect exact certainty at both ends despite floating-point cos(pi/2).
    return 0.0 if angle == pi / 2 else cos(angle) ** 2


def step(rule, state, cue):
    """Only the present state and a single sensor reading reach the policy."""
    if rule in ROTORS:
        theta = state.value
        target = 0.0 if cue == "R" else pi / 2
        epsilon = 0.01 if rule == "softened" else 0.0
        p = (forecast(theta) + epsilon) / (1 + 2 * epsilon)
        theta += sqrt(p * (1 - p)) * sin(target - theta)
        k = forecast(theta)
        if rule in ("bit", "latch"):
            k = float(theta <= pi / 4)
            if rule == "latch":
                theta = 0.0 if k else pi / 2
        return State(theta), k

    if rule == "average":
        k = (3 * state.value + (cue == "R")) / 4
        return State(k), k

    if rule not in SELECTORS:
        raise ValueError(rule)
    desired = int(cue == "B")
    pending = rule != "latest" and desired != state.active and not state.pending
    active = state.active if pending else desired
    new = state._replace(active=active, pending=pending)
    return new, new.other if active else new.value


def excess(k, q):
    """Control KL, omitting terms whose policy weight is zero."""
    return sum(x * log(x / y) for x, y in ((k, q), (1 - k, 1 - q)) if x)


class Tick(NamedTuple):
    cue: str
    active: int
    moved: bool
    switched: bool
    pending: bool
    red: float


def trace(rule, start, cues):
    state = initial(rule, start)
    for cue in cues:
        nxt, k = step(rule, state, cue)
        yield Tick(cue, nxt.active, state.value != nxt.value,
                   state.active != nxt.active, nxt.pending, k)
        state = nxt


class Summary(NamedTuple):
    cost: float
    any_blue: float
    wait: float
    last_blue: float
    moves: float
    switches: float
    other_uses: float


def evaluate(rule, start, accuracy, switched, first_blue, ticks=TICKS):
    """Average over a binary tree of observation prefixes, sharing early steps."""
    q = 0.01 if switched else 0.99
    blue = accuracy if switched else 1 - accuracy
    terms = [[] for _ in Summary._fields]
    mass = []

    def visit(state, prob, seen_blue, t):
        b = 1.0 if first_blue and t == 1 else blue
        for cue, weight in (("B", prob * b), ("R", prob * (1 - b))):
            if not weight:
                continue
            nxt, k = step(rule, state, cue)
            hit = k < 0.5
            seen = seen_blue or hit
            # Each still-red prefix contributes one decision to the capped wait.
            contributions = (excess(k, q), hit and not seen_blue, not seen,
                             hit and t == ticks, state.value != nxt.value,
                             state.active != nxt.active, nxt.active)
            for column, value in zip(terms, contributions):
                column.append(weight * value)
            if t == ticks:
                mass.append(weight)
            else:
                visit(nxt, weight, seen, t + 1)

    visit(initial(rule, start), 1.0, False, 1)
    assert isclose(fsum(mass), 1.0)
    return Summary(*(fsum(column) for column in terms))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", metavar="CUES", help="show each action for e.g. BBRR")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if args.trace is not None:
        if not args.trace or set(args.trace) - set("RB"):
            parser.error("use a nonempty string of R and B")
        writer.writerow(("start", "rule", "tick", *Tick._fields))
        for start, rule in product((0.99, 1.0), RULES):
            for t, event in enumerate(trace(rule, start, args.trace), 1):
                writer.writerow((start, rule, t, *event))
        return

    writer.writerow(("accuracy", "start", "rule", "regime", "first", *Summary._fields))
    for start, rule in product((0.99, 1.0), RULES):
        for accuracy, switched, first_blue in product(
                (0.90, 0.75, 0.95), (False, True), (False, True)):
            row = evaluate(rule, start, accuracy, switched, first_blue)
            writer.writerow((accuracy, start, rule, "switch" if switched else "steady",
                             "B" if first_blue else "any", *(f"{x:.9f}" for x in row)))


if __name__ == "__main__":
    main()
