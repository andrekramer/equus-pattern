"""Match the gate to the lower boundary attainable by fixed flat rules."""

import csv
from pathlib import Path
import sys
from typing import NamedTuple

from one_hand import FLAT, THRESHOLDS


class Point(NamedTuple):
    rule: str
    alarm: float
    delay: float
    switch_cost: float
    steady_cost: float


def points():
    rows = {}
    with Path(__file__).with_name("one-hand.csv").open() as source:
        for row in csv.DictReader(source):
            if row["start"] == "0.5":
                continue
            key = (row["start"], row["first"])
            pair = rows.setdefault(key, {}).setdefault(row["rule"], {})
            pair[row["regime"]] = row
    for key, rules in rows.items():
        yield key, {name: Point(name, float(pair["steady"]["any_blue"]),
                                float(pair["switch"]["delay"]),
                                float(pair["switch"]["cost"]),
                                float(pair["steady"]["cost"]))
                    for name, pair in rules.items()}


def frontier(candidates, x, y):
    """Lower convex envelope, stopping as soon as spending more stops helping."""
    def xy(p):
        return getattr(p, x), getattr(p, y)

    hull = []
    for p in sorted(candidates, key=xy):
        u, v = xy(p)
        if hull and v >= xy(hull[-1])[1]:
            continue
        while len(hull) >= 2:
            a, b = xy(hull[-2])
            c, d = xy(hull[-1])
            if (c - a) * (v - d) > (d - b) * (u - c):
                break
            hull.pop()
        hull.append(p)
    return hull


def match(hull, x, limit):
    """Return two policies and the probability of drawing the second one."""
    if not hull or getattr(hull[0], x) > limit:
        return None
    for a, b in zip(hull, hull[1:]):
        low, high = getattr(a, x), getattr(b, x)
        if low == limit:
            return a, a, 0.0
        if low < limit < high:
            return a, b, (limit - low) / (high - low)
    return hull[-1], hull[-1], 0.0


def matches(rules):
    flat = [p for name, p in rules.items() if name.split("-")[0] in FLAT]
    primary = (("alarm", "delay"), ("alarm", "switch_cost"), ("delay", "alarm"))
    # Additional check after inspecting the primary comparison.
    follow_up = (("steady_cost", "delay"), ("steady_cost", "switch_cost"))
    for x, y in primary + follow_up:
        hull = frontier(flat, x, y)
        for h in THRESHOLDS:
            gate = rules[f"gate-{h}"]
            limit = getattr(gate, x)
            pair = match(hull, x, limit)
            row = (h, x, limit, y, getattr(gate, y))
            if pair is None:
                yield (*row, "infeasible", "", "", "", "", "", "")
            else:
                a, b, w = pair
                values = [(1-w)*i + w*j for i, j in zip(a[1:], b[1:])]
                yield (*row, a.rule, b.rule, w, *values)


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("start", "first", "threshold", "budget", "limit",
                     "minimise", "gate", "rule_a", "rule_b", "weight_b",
                     *Point._fields[1:]))
    for key, rules in points():
        for row in matches(rules):
            writer.writerow((*key, *(f"{x:.12g}" if isinstance(x, float) else x for x in row)))


if __name__ == "__main__":
    main()
