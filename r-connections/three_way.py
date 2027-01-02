"""Compare three two-slot routes over all twelve-report histories.

Run python3 three_way.py. See three-way-protocol.md for the fixed comparisons.
"""
import argparse
import csv
from math import acos, asin, cos, exp, fsum, log, log1p, pi, sin, sqrt
from pathlib import Path
from typing import NamedTuple

PRIOR = 4/5
DEPTH = 12
TURNS = (1, 2, 4, 8, 16, 32, 64)
TOL, KL_TOL = 1e-12, 1e-14
FLASHES = (
    ("first", PRIOR, 1/5, 4/5),
    ("half_strength", PRIOR, 1/10, 2/5),
    ("fair_start", 1/2, 1/5, 4/5),
    ("reverse", PRIOR, 4/5, 1/5),
)
TRACES = ("R"*6 + "B"*6, "B"*6 + "R"*6, "RB"*6, "BR"*6)


class Route(NamedTuple):
    red: float
    blue: float
    z: float
    vote: float

    @property
    def weights(self):
        return self.red, self.blue, 1 - self.z

    @classmethod
    def from_weights(cls, red, blue):
        z = red + blue
        return cls(red, blue, z, red/z)


def validate(p, a, b):
    if not (0 < p < 1 and 0 < a <= 1 and 0 < b <= 1):
        raise ValueError("Requires an interior prior and positive assents at most one")


def chevron(p, a, b):
    validate(p, a, b)
    return Route.from_weights(p*a, (1-p)*b)


def boost(p, a, b):
    validate(p, a, b)
    eta = log(a/b)/2
    scale = sqrt(a*b)
    return Route.from_weights((p * exp(eta))*scale, ((1-p) * exp(-eta))*scale)


class TargetMiss(ValueError):
    def __init__(self, turn):
        self.turn = turn
        super().__init__(f"Target outside the quadrant at turn {turn}")


def matched(p, a, b, n):
    """One report. Only the final turn issues weights. No clipping."""
    validate(p, a, b)
    if n < 1:
        raise ValueError("Need a positive turn count")
    z, ell = p*a + (1-p)*b, log(a/b)
    theta = acos(sqrt(p))
    for k in range(1, n+1):
        current = cos(theta)**2
        if not -2*sqrt(current) <= ell <= 2*sqrt(1-current):
            raise TargetMiss(k)
        target = theta + asin(-ell/2)
        if not 0 <= target <= pi/2:
            raise TargetMiss(k)
        gain = sqrt(current*(1-current))
        theta += gain * sin(target-theta) / n
    q = cos(theta)**2
    return Route(z*q, z*(1-q), z, q)


def kl(issued, reference):
    """Finite discrete KL in nats, issued first, with zero-mass conventions."""
    if any(x > 0 and y == 0 for x, y in zip(issued, reference)):
        return float("inf")
    return fsum(x*log1p((x-y)/y) for x, y in zip(issued, reference) if x > 0)


def binary_kl(x, y):
    return kl((x, 1-x), (y, 1-y))


def bound(z, a, b, n):
    return z * (abs(log(a/b))/2)**4 / (2*(2*n-1)**2)


def check_close(x, y, tol):
    if not abs(x-y) <= tol:
        raise ArithmeticError(f"{x} and {y} disagree by more than {tol}")


def check_route(issued, ref):
    """Check the KL chain rule even if both total and vote have changed."""
    cost = kl(issued.weights, ref.weights)
    admission = binary_kl(issued.z, ref.z)
    vote = issued.z * binary_kl(issued.vote, ref.vote)
    check_close(cost, admission + vote, KL_TOL)
    if cost < -KL_TOL:
        raise ArithmeticError("Negative KL")
    return cost, admission, vote


def check_local(issued, ref, a, b, n):
    check_close(issued.z, ref.z, TOL)
    cost, _, _ = check_route(issued, ref)
    cap = bound(ref.z, a, b, n)
    if cost > cap + KL_TOL:
        raise ArithmeticError(f"One-report KL {cost} exceeds {cap}")
    return cost, cap


class Node(NamedTuple):
    history: str
    mass: float
    prior: float
    a: float
    b: float
    direct: Route
    boosted: Route
    exact_gap: float


def distance(x, y):
    return max(abs(i-j) for i, j in zip(x, y))


def histories():
    """Traverse each nonempty prefix once. The two exact methods run independently."""
    def visit(path, prior, boost_prior, red_mass, blue_mass):
        for cue, ar, ab in (("R", 11, 9), ("B", 9, 11)):
            h = path + cue
            a, b = ar/20, ab/20
            ref = chevron(prior, a, b)
            exact = boost(boost_prior, a, b)
            replay = boost(prior, a, b)
            gap = max(distance(ref, exact), distance(ref, replay))
            check_close(gap, 0, TOL)
            # Independent integer masses for the two possible hidden colours.
            r, s = red_mass*ar, blue_mass*ab
            check_close(ref.vote, r/(r+s), TOL)
            check_close(ref.z, (r+s)/(20*(red_mass+blue_mass)), TOL)
            yield Node(h, (r+s)/(5*20**len(h)), prior, a, b, ref, exact, gap)
            if len(h) < DEPTH:
                yield from visit(h, ref.vote, exact.vote, r, s)
    yield from visit("", PRIOR, PRIOR, 4, 1)


def replay(nodes, n):
    """Return one summary and a small, fixed set of complete traces."""
    votes = {"": PRIOR}
    balanced, traces, metrics = [], [], []
    worst_ratio = worst_local = worst_exact = worst_vote = 0.
    for node in nodes:
        h, weight, prior, a, b, ref, exact, gap = node
        common = matched(prior, a, b, n)
        local, cap = check_local(common, ref, a, b, n)
        incoming = votes[h[:-1]]
        live = matched(incoming, a, b, n)
        votes[h] = live.vote
        # This is the local theorem at the carried prior. The comparison
        # with ref below also contains earlier errors and has no such bound.
        own, own_cap = check_local(live, chevron(incoming, a, b), a, b, n)
        cost, admission, vote = check_route(live, ref)
        worst_ratio = max(worst_ratio, local/cap, own/own_cap)
        worst_local = max(worst_local, local)
        worst_exact = max(worst_exact, gap)
        final = 0.
        if len(h) == DEPTH:
            final = abs(live.vote-ref.vote)
            worst_vote = max(worst_vote, final)
            if h.count("R")*2 == DEPTH:
                check_close(ref.vote, PRIOR, TOL)
                balanced.append(live.vote)
        metrics.append(tuple(weight*x for x in (local, cap, cost, admission, vote, final)))
        if n in (1, 8, 64):
            for path in TRACES:
                if path.startswith(h):
                    traces.append(dict(turns=n, path=path, step=len(h), report=h[-1],
                                       exact_prior=prior, chevron_z=ref.z, chevron_vote=ref.vote,
                                       boost_z=exact.z, boost_vote=exact.vote,
                                       common_vote=common.vote, common_kl=local, common_bound=cap,
                                       own_prior=incoming, own_z=live.z, own_vote=live.vote,
                                       own_kl=cost, admission_kl=admission, weighted_vote_kl=vote))
    totals = [fsum(col) for col in zip(*metrics)]
    row = dict(turns=n, prefixes=len(nodes), max_exact_gap=worst_exact,
               mean_common_kl=totals[0]/DEPTH, mean_bound=totals[1]/DEPTH,
               max_common_kl=worst_local, max_local_ratio=worst_ratio,
               mean_own_kl=totals[2]/DEPTH, mean_admission_kl=totals[3]/DEPTH,
               mean_weighted_vote_kl=totals[4]/DEPTH,
               final_mae=totals[5], final_max_error=worst_vote,
               balanced_count=len(balanced), balanced_min=min(balanced),
               balanced_mean=fsum(balanced)/len(balanced), balanced_max=max(balanced))
    return row, sorted(traces, key=lambda r: (r["path"], r["step"]))


def flashes():
    for n in TURNS:
        for name, p, a, b in FLASHES:
            ref, exact = chevron(p, a, b), boost(p, a, b)
            check_close(distance(ref, exact), 0, TOL)
            row = dict(sensor=name, turns=n, prior=p, a=a, b=b, chevron_z=ref.z,
                       chevron_vote=ref.vote, boost_z=exact.z, boost_vote=exact.vote,
                       r_z=None, r_vote=None, route_kl=None, bound=None, first_miss=None)
            try:
                approx = matched(p, a, b, n)
            except TargetMiss as miss:
                row["first_miss"] = miss.turn
            else:
                cost, cap = check_local(approx, ref, a, b, n)
                row.update(r_z=approx.z, r_vote=approx.vote, route_kl=cost, bound=cap)
            yield row


def save(path, rows):
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def study(out):
    nodes = list(histories())
    for t in range(1, DEPTH+1):
        level = [node for node in nodes if len(node.history) == t]
        if len(level) != 2**t:
            raise ArithmeticError("Incomplete enumeration")
        check_close(fsum(node.mass for node in level), 1., TOL)
    summary, traces = [], []
    for n in TURNS:
        row, paths = replay(nodes, n)
        summary.append(row)
        traces.extend(paths)
    probes = list(flashes())
    out.mkdir(exist_ok=True, parents=True)
    save(out/"three-way.csv", summary)
    save(out/"three-way-traces.csv", traces)
    save(out/"three-way-flashes.csv", probes)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    for result in study(parser.parse_args().out):
        print(result["turns"], result["mean_common_kl"], result["mean_own_kl"])
