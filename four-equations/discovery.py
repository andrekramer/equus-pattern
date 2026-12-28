"""Finite two-hand search. See discovery-protocol.md for the comparisons."""

import csv
import sys
from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import acos, fsum, isclose, pi, sqrt
from typing import NamedTuple

from escape import TICKS, State, excess, forecast, step

LAST = 8


class Rule(NamedTuple):
    trials: int = 2
    protect: bool = True
    fresh: bool = False
    inertia: bool = False
    blind: bool = False
    hold_pending: bool = False  # Exploratory check after the main comparison.


class Population(NamedTuple):
    # The fixed first hand is a run parameter. Only the second can vary.
    index: int = 0
    sign: int = 0
    active: int = 0
    pending: bool = False


@lru_cache(None)
def red(start, index):
    if index == 0:
        return start
    if index == LAST:
        return 0.0
    if start == 1 and 2 * index == LAST:
        return 0.5  # An exact tie on the grid.
    theta = acos(sqrt(start))
    return forecast(theta + (pi / 2 - theta) * index / LAST)


def proposals(index, sign, rule):
    """Propose without seeing the cue. Return angle index, new sign and weight."""
    fresh = 0.2 if rule.fresh else 0.0
    if fresh:
        for j in range(LAST + 1):
            yield j, 0, fresh / (LAST + 1)
    up = 0.5 + (0.25 * sign if rule.inertia else 0)
    yield min(index + 1, LAST), 1, (1 - fresh) * up
    yield max(index - 1, 0), -1, (1 - fresh) * (1 - up)


@lru_cache(None)
def offspring(index, sign, cue, rule):
    """Conditional distribution of the survivor after all trials on one cue."""
    current = {(index, sign): 1.0}
    for _ in range(rule.trials):
        nxt = defaultdict(float)
        for (parent, direction), mass in current.items():
            for j, d, prob in proposals(parent, direction, rule):
                # Red probability strictly decreases with the angle index.
                better = j > parent if cue == "B" else j < parent
                accept = 0.5 if rule.blind and j != parent else float(better)
                if accept:
                    nxt[j, d] += mass * prob * accept
                if accept < 1:
                    nxt[parent, direction] += mass * prob * (1 - accept)
        current = nxt
    return tuple(current.items())


@lru_cache(None)
def transition(pop, cue, rule):
    """Reuse the original selector. The hidden optimum never enters this step."""
    # Confirmation depends on the slot and pending bit alone. Ignore its readout.
    selector = State(1, 1, pop.active, pop.pending)
    selected, _ = step("confirm", selector, cue)
    chosen = pop._replace(active=selected.active, pending=selected.pending)
    # Blocked challenges all leave the same survivor. Charge the same trial budget.
    if (rule.protect and not chosen.active) or (rule.hold_pending and chosen.pending):
        return ((chosen, 1.0),)
    return tuple((chosen._replace(index=i, sign=d), w)
                 for (i, d), w in offspring(pop.index, pop.sign, cue, rule))


class Record(NamedTuple):
    """Scorer-only flags. They never pass to the selector or the challenger."""
    pop: Population
    ever_zero: bool = False
    ever_majority: bool = False
    ever_acted: bool = False
    kept_zero: bool = False
    kept_majority: bool = False


class Summary(NamedTuple):
    cost: float
    second_uses: float
    ever_zero: float
    ever_majority: float
    ever_acted: float
    wait_zero: float
    wait_majority: float
    wait_action: float
    end_zero: float
    end_majority: float
    end_action: float
    kept_zero: float
    kept_majority: float


def block(initial, start, rule, blue, accuracy, ticks=TICKS):
    """Weight every possible cue and proposal. Return the final law and scores.

    The kept columns are joint probabilities, including presence at entry.
    Divide by the previous block's end probability for conditional survival.
    """
    q = 0.01 if blue else 0.99
    b = accuracy if blue else 1 - accuracy
    law = {Record(p, kept_zero=p.index == LAST,
                  kept_majority=red(start, p.index) < 0.5): w for p, w in initial.items()}
    cost = uses = wait_zero = wait_majority = wait_action = 0.0

    for _ in range(ticks):
        nxt = defaultdict(float)
        for rec, mass in law.items():
            for cue, weight in (("B", b), ("R", 1 - b)):
                if not weight:
                    continue
                for p, prob in transition(rec.pop, cue, rule):
                    zero = p.index == LAST
                    majority = red(start, p.index) < 0.5
                    event = Record(p, rec.ever_zero or zero, rec.ever_majority or majority,
                                   rec.ever_acted or (majority and bool(p.active)),
                                   rec.kept_zero and zero, rec.kept_majority and majority)
                    nxt[event] += mass * weight * prob
        law = nxt
        assert isclose(fsum(law.values()), 1.0, abs_tol=1e-12, rel_tol=0)
        # Each prefix still missing the event adds one tick to the capped wait.
        wait_zero += fsum(w for r, w in law.items() if not r.ever_zero)
        wait_majority += fsum(w for r, w in law.items() if not r.ever_majority)
        wait_action += fsum(w for r, w in law.items() if not r.ever_acted)
        uses += fsum(w for r, w in law.items() if r.pop.active)
        cost += fsum(w * excess(red(start, r.pop.index) if r.pop.active else start, q)
                     for r, w in law.items())

    final = defaultdict(float)
    for r, w in law.items():
        final[r.pop] += w
    return dict(final), Summary(
        cost, uses,
        fsum(w for r, w in law.items() if r.ever_zero),
        fsum(w for r, w in law.items() if r.ever_majority),
        fsum(w for r, w in law.items() if r.ever_acted),
        wait_zero, wait_majority, wait_action,
        fsum(w for p, w in final.items() if p.index == LAST),
        fsum(w for p, w in final.items() if red(start, p.index) < 0.5),
        fsum(w for p, w in final.items() if p.active and red(start, p.index) < 0.5),
        fsum(w for r, w in law.items() if r.kept_zero),
        fsum(w for r, w in law.items() if r.kept_majority))


def reset_reserve(law):
    """Counterfactual at the second reversal. Preserve both selector bits."""
    fresh = defaultdict(float)
    for p, mass in law.items():
        fresh[p._replace(index=0, sign=0)] += mass
    return dict(fresh)


def experiment(start, accuracy, name, rule):
    initial = {Population(index=LAST if name == "supplied" else 0): 1.0}
    _, steady = block(initial, start, rule, False, accuracy)
    discovered, first = block(initial, start, rule, True, accuracy)
    gap_rule = rule._replace(protect=False) if name == "open_gap" else rule
    stored, gap = block(discovered, start, gap_rule, False, accuracy)
    yield "steady", steady
    yield "first", first
    yield "gap", gap
    yield "return", block(stored, start, rule, True, accuracy)[1]
    if rule.trials:
        yield "frozen", block(stored, start, Rule(0), True, accuracy)[1]
        yield "reset", block(reset_reserve(stored), start, rule, True, accuracy)[1]


def designs():
    for name in ("duplicate", "supplied"):
        yield 0.90, name, Rule(0)
    yield 0.90, "blind", Rule(blind=True)
    yield 0.90, "hold_pending", Rule(hold_pending=True)
    variants = [Rule(fresh=f, inertia=i) for f, i in product((False, True), repeat=2)]
    variants.extend([Rule(1), Rule(4)])
    for accuracy in (0.90, 0.75, 0.95):
        for rule in variants if accuracy == 0.90 else [Rule()]:
            yield accuracy, "protected", rule
            yield accuracy, "open_gap", rule
            yield accuracy, "open", rule._replace(protect=False)


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("start", "accuracy", "policy", "trials", "fresh", "inertia",
                     "block", *Summary._fields))
    for start in (1.0, 0.99):
        for accuracy, name, rule in designs():
            for label, summary in experiment(start, accuracy, name, rule):
                writer.writerow((start, accuracy, name, rule.trials, int(rule.fresh),
                                 int(rule.inertia), label, *(f"{v:.9f}" for v in summary)))


if __name__ == "__main__":
    main()
