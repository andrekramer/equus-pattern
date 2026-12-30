"""Score changes in practice, probe the discount and replay the original forks."""

import argparse
import csv
from pathlib import Path

import numpy as np

from evaluate_four_way import (AGES, RUNS, STARTS, branch, draws, initial, quiet,
                               reduce_row, tick, walk)
from discount_exact import exact
from four_way import ROOT, play
from learn_norm import cost
from train_discount import FAST, LAWS, SEEDS, batch, family, winners
from train_norm import FINAL, TARGETS, TICKS, tables


def tie(rules):
    """Apply the pass cap on a miss too. Keep the live bill and all thresholds."""
    other = rules.copy()
    other[:, 7] = rules[:, 6]
    return other


def probe(fast, rules):
    """Reachable reaction to RBRB, three passes then a miss, then another blue."""
    name = family(fast, "separate")
    outcomes = []
    for population in (rules, tie(rules)):
        rule = population.T
        shape = (len(rules),)
        state = initial(.5, shape)
        reached = np.ones(shape, dtype=bool)
        for cue, miss in zip("RBRB", (False, False, False, True)):
            blue = np.full(shape, cue == "B")
            state, _, hold, _ = tick(name, rule, state, blue, 0. if miss else 1., .5)
            reached &= hold
        threshold = np.clip(rule[1] + state.slow * rule[4], 1, 9)
        release = tick(name, rule, state, np.ones(shape, dtype=bool), 1., .5)[3]
        outcomes.append((reached, threshold, release))
    (reach, h, release), (other, h_tied, release_tied) = outcomes
    assert np.array_equal(reach, other)
    return dict(reach=reach, lower=reach & (h < h_tied), higher=reach & (h > h_tied),
                extra=reach & release & ~release_tied, fewer=reach & ~release & release_tied)


def variants(groups):
    for (fast, method, law), rules in groups:
        yield (fast, method, law), rules
        if method == "separate":
            yield (fast, "tied", law), tie(rules)


def fresh(groups):
    """Mean 12-tick KL by seed. Every test law has the same fresh random tape."""
    charges = np.array([[cost(p, q) for q in TARGETS] for p in tables()[2]])
    scores = {}
    # Additional control. Restore the original retention in the common winners,
    # leaving all thresholds and gains intact. This is not a retrained family.
    groups = list(groups)
    groups += [((fast, "restored", law), rules[:, :6])
               for (fast, method, law), rules in groups if method == "common"]
    for law in LAWS:
        data = batch([np.random.default_rng([s, 200]) for s in SEEDS], FINAL, law)
        for key, rules in groups:
            fast, method, _ = key
            losses = play(family(fast, method), rules[:, None, :], data, charges=charges)
            scores.setdefault(key, {})["test_" + law] = losses[:, 0] / FINAL
    for key, columns in scores.items():
        for i, seed in enumerate(SEEDS):
            yield dict(fast=key[0], method=key[1], practice=key[2], seed=seed,
                       **{k: v[i] for k, v in columns.items()})


def separate_effect(fast, rules, law):
    """On matched practice-law tests, how often does tying change a real issue?"""
    data = batch([np.random.default_rng([s, 200]) for s in SEEDS], FINAL, law)
    trace = []
    play(family(fast, "separate"), np.stack((rules, tie(rules)), axis=1), data, trace)
    different = np.zeros((len(SEEDS), FINAL), dtype=bool)
    for p, _, _, _ in trace:
        different |= p[:, 0] != p[:, 1]
    return different.mean(axis=1)


def probes(groups):
    for (fast, method, law), rules in groups:
        if method != "separate":
            continue
        result = probe(fast, rules)
        different = separate_effect(fast, rules, law)
        for i, seed in enumerate(SEEDS):
            yield dict(fast=fast, practice=law, seed=seed, pass_cap=rules[i, 6],
                       miss_cap=rules[i, 7], half_gain=rules[i, 4],
                       **{k: int(v[i]) for k, v in result.items()}, changed=different[i])


def fork(name, rules, start, ages=AGES, runs=RUNS):
    """Fresh training seed i uses original held-out test stream i."""
    rule = rules.T[:, :, None]
    base = initial(start, (len(SEEDS), runs))
    states = {0: (base, None)}
    prior = quiet(start, draws(start, 0, max(ages), runs))
    for age, state, row in walk(name, rule, start, base, *prior, ages):
        states[age] = (state, row)
    for age in ages:
        state, prior_row = states[age]
        stream = draws(start, age + 1, TICKS, runs)
        results = {}
        for changed in (False, True):
            q, steps = branch(start, stream, changed)
            _, _, row = next(walk(name, rule, start, state, q, steps, (TICKS,)))
            results["switch" if changed else "steady"] = row
        yield age, prior_row, results


def benchmark(groups, folder):
    def pairs():
        for (fast, method, law), rules in groups:
            name = family(fast, method)
            for start in STARTS:
                for age, prior, branches in fork(name, rules, start):
                    prefix = dict(fast=fast, method=method, practice=law, start=start, age=age)
                    if prior is not None:
                        yield dict(**prefix, phase="quiet", sample="all", reach=1., **reduce_row(prior))
                    for phase, row in branches.items():
                        yield dict(**prefix, phase=phase, sample="all", reach=1., **reduce_row(row))
                        if prior is not None and prior["kept"].any():
                            reached = prior["kept"]
                            yield dict(**prefix, phase=phase, sample="kept", reach=reached.mean(),
                                       **reduce_row(row, reached))
                    if start == .5 and age == 60:
                        for i, seed in enumerate(SEEDS):
                            stats = dict(survival=prior["kept"][i].mean(), quiet=prior["cost"][i].mean(),
                                         steady=branches["steady"]["cost"][i].mean(),
                                         kept=branches["steady"]["kept"][i].mean(),
                                         switch=branches["switch"]["cost"][i].mean(),
                                         delay=branches["switch"]["delay"][i].mean())
                            yield dict(fast=fast, method=method, practice=law, seed=seed, **stats)
    table_path, pairs_path = folder / "discount-forks.csv", folder / "discount-pairs.csv"
    with table_path.open("w") as table, pairs_path.open("w") as pairs_file:
        writers = {}
        for row in pairs():
            f = pairs_file if "seed" in row else table
            if f not in writers:
                writers[f] = csv.writer(f, lineterminator="\n")
                writers[f].writerow(row)
            writers[f].writerow(format_row(row))


def common(groups):
    """Count shared survivors in simulation, then price even very rare pairs."""
    saved = dict(groups)
    counts = {}
    for fast in FAST:
        survivors = []
        for law in ("0", "75"):
            key = fast, "separate", law
            rule = saved[key].T[:, :, None]
            prior = quiet(.5, draws(.5, 0, 60))
            base = initial(.5, (len(SEEDS), RUNS))
            _, _, report = next(walk(family(fast, "separate"), rule, .5, base, *prior, (60,)))
            survivors.append(report["kept"])
        hits = (survivors[0] & survivors[1]).sum(axis=1)
        counts.update({(fast, s): n for s, n in zip(SEEDS, hits)})
    for row in exact(saved.items()):
        yield dict(**row, observed=counts[row["fast"], row["seed"]])


def format_row(row):
    return [f"{x:.10g}" if isinstance(x, (float, np.floating)) else x for x in row.values()]


def save(path, rows):
    with path.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        for i, row in enumerate(rows):
            if i == 0:
                writer.writerow(row)
            writer.writerow(format_row(row))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=ROOT)
    parser.add_argument("--rules", type=Path, default=ROOT / "discount-rules.csv")
    parser.add_argument("--only", choices=("practice", "forks"))
    args = parser.parse_args()
    groups = list(variants(winners(args.rules)))
    if args.only != "forks":
        save(args.folder / "discount-transfer.csv", fresh(groups))
        save(args.folder / "discount-probes.csv", probes(groups))
    if args.only != "practice":
        save(args.folder / "discount-common.csv", common(groups))
        benchmark(groups, args.folder)


if __name__ == "__main__":
    main()
