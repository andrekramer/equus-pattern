"""Freeze the selected gates and integrate new cue and feedback histories."""

import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from itertools import product
from math import fsum, log, sqrt
from pathlib import Path
from statistics import mean, stdev
import sys

from learn_norm import Gate, JOBS, NEVER, Score, TICKS, evaluate, fixed


def populations():
    groups = defaultdict(dict)
    with Path(__file__).with_name("learn-norm-rules.csv").open() as source:
        for row in csv.DictReader(source):
            name = row["access"] + "_" + row["stage"]
            groups[name][int(row["seed"])] = Gate(*(int(row[k]) for k in Gate._fields))
    assert all(len(g) == 64 for g in groups.values())
    return groups


@lru_cache(maxsize=None)
def basic(gate, random_miss=None):
    results = {label: evaluate(gate, start, q, random_miss=random_miss)[1]
               for label, start, q, _ in JOBS}
    mixed = average([(w, results[label]) for label, _, _, w in JOBS])
    return {"mix": mixed, **results}


def average(weighted):
    mass = fsum(w for w, _ in weighted)
    return Score(*(fsum(w*s[i] for w, s in weighted)/mass for i in range(len(Score._fields))))


@lru_cache(maxsize=None)
def probes(gate, random_miss=None):
    return {
        "BBB_fair": evaluate(gate, .5, .5, ticks=3, prefix="BBB", random_miss=random_miss),
        "BBB_blue": evaluate(gate, .5, .01, ticks=3, prefix="BBB", random_miss=random_miss),
        "later_fair": evaluate(gate, .5, .5, warm=6, random_miss=random_miss),
        "later_blue": evaluate(gate, .5, .01, warm=6, random_miss=random_miss),
    }


def mixture(gates, random_miss=None):
    """Weight the continuation of each rule by its chance of reaching the fork."""
    terms = defaultdict(list)
    for rule, count in Counter(gates).items():
        for name, score in basic(rule, random_miss).items():
            terms[name].append((count, score))
        for name, (survival, score) in probes(rule, random_miss).items():
            if survival:
                terms[name].append((count*survival, score))
    for name, parts in terms.items():
        yield name, fsum(w for w, _ in parts)/len(gates), average(parts)


def best_fixed():
    candidates = (fixed(a, b) for a, b in product(range(1, NEVER+1), repeat=2))
    return min(candidates, key=lambda g: basic(g)["mix"].cost)


def pooled_miss_rate(gates):
    # Extra control after the main test. Match the original cohort's overall
    # frequency of misses while disconnecting them from every actual choice.
    return .05 + .90*mean(basic(g)["mix"].cost for g in gates)/(TICKS*log(100))


def table(groups):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("group", "job", "reach", *Score._fields, "charged"))
    conditions = {name: list(g.values()) for name, g in groups.items()}
    conditions["passes_only"] = [g.without_bills() for g in conditions["feedback_winner"]]
    conditions["random_bills"] = conditions["feedback_winner"]
    for g in (fixed(3, 3), fixed(6, 6), fixed(NEVER, NEVER), best_fixed()):
        conditions["fixed_"+g.label()] = [g]
    for name, gs in conditions.items():
        random_miss = pooled_miss_rate(gs) if name == "random_bills" else None
        for job, reach, s in mixture(gs, random_miss):
            # Directional measures have no common interpretation across jobs.
            fields = (reach, *s, s.charged)
            row = [f"{x:.12g}" for x in fields]
            if job == "mix":
                row[5:9] = [""]*4
            writer.writerow((name, job, *row))


def pairs(groups):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("seed", "cue_gate", "feedback_gate", "cue_cost", "feedback_cost",
                     "saving", "cue_kept", "feedback_kept", "cue_delay", "feedback_delay"))
    for seed, a in groups["cue_winner"].items():
        b = groups["feedback_winner"][seed]
        x, y = basic(a), basic(b)
        numbers = (x["mix"].cost, y["mix"].cost, x["mix"].cost-y["mix"].cost,
                   x["fair"].kept, y["fair"].kept, x["leave"].delay, y["leave"].delay)
        writer.writerow((seed, a.label(), b.label(), *(f"{v:.12g}" for v in numbers)))


def describe(groups):
    cue, feedback = groups["cue_winner"], groups["feedback_winner"]
    print("Random miss rate", pooled_miss_rate(feedback.values()))
    optimum = best_fixed()
    print("Best cue-only pair", optimum.label(), basic(optimum)["mix"].cost)
    for name, rules in groups.items():
        values = [basic(g)["mix"].cost for g in rules.values()]
        print(name, "mean and SD", mean(values), stdev(values))
    differences = [basic(cue[s])["mix"].cost-basic(g)["mix"].cost
                   for s, g in feedback.items()]
    print("Saved, SD, paired SE, min, max, wins",
          mean(differences), stdev(differences), stdev(differences)/sqrt(len(differences)),
          min(differences), max(differences), sum(d > 0 for d in differences))
    print("Wins over best cue-only pair",
          sum(basic(g)["mix"].cost < basic(optimum)["mix"].cost for g in feedback.values()))
    for name, rules in (("cue", cue), ("feedback", feedback)):
        print(name)
        for field in Gate._fields:
            print(field, sorted(Counter(getattr(g, field) for g in rules.values()).items()))
        for i in (0, 2):
            print("Shorter after a miss", sum(g[i+1] < g[i] for g in rules.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pairs", action="store_true")
    mode.add_argument("--describe", action="store_true")
    args = parser.parse_args()
    action = pairs if args.pairs else describe if args.describe else table
    action(populations())
