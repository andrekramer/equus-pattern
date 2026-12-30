"""Price the first bill at the second blue for each frozen Norm winner."""

import argparse
import csv
from collections import defaultdict
from functools import lru_cache
from math import exp, fsum, isclose, log
from statistics import mean
import sys
from typing import NamedTuple

from evaluate_norm import populations
from learn_norm import NEVER, TICKS, choose, cost, miss_chance, possible_moves, start_at, transition
from one_hand import probability

# (target red, prior given a half start, chance of blue). After observing BB
# we can no longer fold the two coloured jobs together by symmetry.
JOBS = ((.5, 3/4, .5), (.01, 1/8, .9), (.99, 1/8, .1))
BB = tuple(prior * blue**2 for q, prior, blue in JOBS)
MISS = tuple(w * miss_chance(.5, q) for w, (q, _, _) in zip(BB, JOBS))
PASS = tuple(w - m for w, m in zip(BB, MISS))
P_PASS = fsum(PASS) / fsum(BB)


def expected(weights, values):
    return fsum(w * v for w, v in zip(weights, values)) / fsum(weights)


def unrestricted(weights):
    """Best one-tick red probability under expected KL(issued || target)."""
    odds = expected(weights, (log(q/(1-q)) for q, _, _ in JOBS))
    k = 1 / (1 + exp(-odds))
    return k, expected(weights, (cost(k, q) for q, _, _ in JOBS))


def fork(gate):
    """Force either decision on the second B. Keep its actual resulting state."""
    first = choose(gate, start_at(.5), "B", False)
    if first.event != "hold" or first.red != .5:
        raise ValueError("The first decision must hold half for this conditioning")
    moves = (transition(first.state, "B", NEVER), transition(first.state, "B", 1))
    actual = tuple(choose(gate, first.state, "B", miss) for miss in (False, True))
    return moves, tuple(moves.index(m) for m in actual)


@lru_cache(maxsize=None)
def charges(gate, move, q, blue, ticks):
    """Cumulative charges from tick 2 up to each stopping time.

    After the forced move integrate each new report under the hand that
    produced it. The first bill has been used up and never enters again.
    """
    law = {move.state: 1.}
    losses = [cost(move.red, q)]
    for _ in range(3, ticks+1):
        nxt = defaultdict(float)
        for state, mass in law.items():
            for cue, chance in (("B", blue), ("R", 1-blue)):
                for action, weight in possible_moves(gate, state, cue, q, None):
                    nxt[action.state] += mass * chance * weight
        assert isclose(fsum(nxt.values()), 1., rel_tol=0, abs_tol=1e-12)
        law = nxt
        step = fsum(w * cost(probability(s.value), q) for s, w in law.items())
        losses.append(losses[-1] + step)
    return tuple(losses)


class Comparison(NamedTuple):
    last_tick: int
    hold_pass: float
    reopen_pass: float
    hold_miss: float
    reopen_miss: float
    common_action: str
    learned_pass: str
    learned_miss: str
    erased: float
    informed: float
    learned: float
    price: float
    saved: float


def compare(tick, passed, missed, actual):
    """Optimise at the fork separately for each gate, before averaging seeds."""
    hp, rp = passed
    hm, rm = missed
    p = P_PASS
    hold = p*hp + (1-p)*hm
    reopen = p*rp + (1-p)*rm
    erased = min(hold, reopen)
    informed = p*min(passed) + (1-p)*min(missed)
    learned = p*passed[actual[0]] + (1-p)*missed[actual[1]]
    price = erased - informed
    # The absolute-difference formula from Equus.GatePrice.price_formula.
    gap = p*abs(hp-rp) + (1-p)*abs(hm-rm) - abs(hold-reopen)
    assert isclose(2*price, gap, rel_tol=0, abs_tol=1e-12)
    names = ("hold", "reopen")
    common = "tie" if hold == reopen else ("hold" if hold < reopen else "reopen")
    return Comparison(tick, hp, rp, hm, rm, common, names[actual[0]], names[actual[1]],
                      erased, informed, learned, price, erased-learned)


@lru_cache(maxsize=None)
def study(gate, ticks=TICKS):
    moves, actual = fork(gate)
    traces = [charges(gate, move, q, blue, ticks)
              for move in moves for q, _, blue in JOBS]
    rows = []
    for tick, values in enumerate(zip(*traces), start=2):
        hold, reopen = values[:len(JOBS)], values[len(JOBS):]
        passed, missed = [(expected(w, hold), expected(w, reopen)) for w in (PASS, MISS)]
        rows.append(compare(tick, passed, missed, actual))
    return rows


def table(gates):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("seed", "gate", *Comparison._fields))
    for seed, gate in sorted(gates.items()):
        for row in study(gate):
            writer.writerow((seed, gate.label(),
                             *(f"{v:.12g}" if isinstance(v, float) else v for v in row)))


def describe(gates):
    print("P(BB | half)", fsum(BB), "P(pass | BB, half)", P_PASS)
    best_pass, best_miss, pooled = map(unrestricted, (PASS, MISS, BB))
    print("Unrestricted one-step (red, cost) after pass, miss and erasure")
    print(best_pass, best_miss, pooled)
    print("Unrestricted price", pooled[1] - (P_PASS*best_pass[1] + (1-P_PASS)*best_miss[1]))
    for i, (q, _, blue) in enumerate(JOBS):
        print("Target", q, "posterior after pass / miss", PASS[i]/fsum(PASS), MISS[i]/fsum(MISS))
        for action, name in enumerate(("hold", "reopen")):
            traces = [charges(g, fork(g)[0][action], q, blue, TICKS) for g in gates.values()]
            print("  ", name, "tick 2 / through tick 12", mean(t[0] for t in traces),
                  mean(t[-1] for t in traces))
    print("Last tick | prefer hold after pass / miss / erased | learned optimal | price | saved")
    for rows in zip(*(study(gate) for gate in gates.values())):
        tick = rows[0].last_tick
        print(f"{tick:9} | {sum(r.hold_pass < r.reopen_pass for r in rows):2} / "
              f"{sum(r.hold_miss < r.reopen_miss for r in rows):2} / "
              f"{sum(r.common_action == 'hold' for r in rows):2} | "
              f"{sum(r.learned == r.informed for r in rows):2} | "
              f"{mean(r.price for r in rows):.8f} | {mean(r.saved for r in rows):.8f}")
        if tick in (2, TICKS):
            for field, values in zip(Comparison._fields, zip(*rows)):
                if isinstance(values[0], float):
                    print("  ", field, "mean", mean(values), "range", min(values), max(values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true", help="show cohort means and checks")
    args = parser.parse_args()
    winners = populations()["feedback_winner"]
    (describe if args.summary else table)(winners)
