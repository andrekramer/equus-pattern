"""Test the decision to shorten memory on fresh lives. See adaptive-confidence-protocol.md."""

import argparse
import csv
from pathlib import Path
from typing import NamedTuple

import numpy as np

from evaluate_credit import TOTAL, player, score
from evaluate_lifetime import (BLOCK, FIXED, LIVES, ORDERS, ROOT, history_player,
                               regimes, summarize)
from train_confidence import LONG, SHORT, load_tables, observations, reading
from train_discount import FAST
from train_lifetime import SEEDS, environments, load_rules

SELECTORS = ("live", "long", "short", "single", "ten", "two")
PLAYERS = (*SELECTORS, "pooled", "shared", "history", *FIXED)


class Run(NamedTuple):
    chosen: np.ndarray
    preferred: np.ndarray
    long: np.ndarray
    short: np.ndarray
    worse: np.ndarray


def lottery(kind, usual, recent, prefer, u):
    """Return both the draw and its full probability vector before the job."""
    dispute = usual != recent
    other = np.where(dispute, usual + recent - prefer, (prefer+1) % 3)
    third = 3 - prefer - other
    if kind == "ten":
        first, second = .9, .95
    elif kind == "two":
        first, second = .98, .99
    else:
        first, second = np.where(dispute, .89, .98), .99
    choice = np.where(u < first, prefer, np.where(u < second, other, third))
    p = np.empty((len(choice), 3))
    index = np.arange(len(choice))
    p[index, prefer] = first
    p[index, other] = second - first
    p[index, third] = 1 - second
    return choice, p


def run(kind, tables, obs, u):
    """Six running comparisons, with no initial preference for shortening."""
    if kind not in SELECTORS:
        raise ValueError(kind)
    n, jobs = u.shape
    index = np.arange(n)
    history = np.zeros((LONG, n), dtype=np.int16)
    recent_sum = np.zeros(n, dtype=np.int16)
    full_sum = recent_sum.copy()
    delta = np.zeros((n, 6))
    result = Run(*(np.empty((n, jobs), dtype=np.int16) for _ in range(4)),
                 np.empty((n, jobs), dtype=bool))
    for t in range(jobs):
        long_bin = reading(full_sum, min(t, LONG))
        short_bin = reading(recent_sum, min(t, SHORT))
        usual = tables[index, long_bin]
        recent = tables[index, short_bin]
        # Enumerate the six off-diagonal cells. Agreement adds zero.
        cell = np.where(usual != recent, 2*long_bin + short_bin - (short_bin > long_bin), 0)
        if kind == "single":
            cell.fill(0)
        if kind == "long":
            prefer = usual
        elif kind == "short":
            prefer = recent
        else:
            prefer = np.where(delta[index, cell] < -1e-9, recent, usual)
        chosen, p = lottery(kind, usual, recent, prefer, u[:, t])
        result.chosen[:, t] = chosen
        result.preferred[:, t] = prefer
        result.long[:, t] = usual
        result.short[:, t] = recent
        result.worse[:, t] = short_bin > long_bin

        # This is the only read from the simulated job. Use the actual
        # lottery even when the third cap supplied the report.
        seen = obs[index, t, chosen]
        if kind not in ("long", "short"):
            s = score("shared", p, chosen, seen)
            delta[index, cell] += s[index, recent] - s[index, usual]
        bill = seen[:, TOTAL]
        recent_sum += bill - history[(t-SHORT) % LONG]
        full_sum += bill - history[t % LONG]
        history[t % LONG] = bill
    return result


def panel(fast, gates, order, law):
    high = regimes(LIVES, order)
    stream = 600 + 10*ORDERS.index(order) + int(law == "balanced")
    rows = []
    for i, seed in enumerate(SEEDS):
        rng = np.random.default_rng([seed, stream])
        data = environments(rng, high, law)
        b, k, obs = observations(fast, gates["history"][i], gates["fixed"][i], data)
        u = rng.random((*high.shape, 4))
        perm = rng.permuted(np.broadcast_to(np.arange(high.shape[1]), high.shape), axis=1)
        rows.append((b, k, obs, u, perm))
    return tuple(np.concatenate(col) for col in zip(*rows))


def runs(tables, gates, obs, u):
    for kind in SELECTORS:
        result = run(kind, tables, obs, u[:, :, 3])
        yield kind, result.chosen, result
    yield "pooled", np.broadcast_to(tables[:, 3:4], obs.shape[:2]), None
    yield "shared", player("shared", obs, u), None
    yield "history", history_player(np.repeat(gates["history"], LIVES, axis=0),
                                    obs[..., TOTAL]), None
    for c, label in enumerate(FIXED):
        yield label, np.full(obs.shape[:2], c, dtype=np.int16), None


def selected(k, caps):
    return np.take_along_axis(k, caps[..., None], axis=2)[..., 0]


def placed_cost(result, losses):
    """Uniform placement of the same number of overrides within disputed jobs."""
    disputes = result.short != result.long
    count = disputes.sum(axis=1)
    changed = (result.preferred != result.long).sum(axis=1)
    rate = changed / np.maximum(1, count)
    long = selected(losses, result.long).mean(axis=1)
    short = selected(losses, result.short).mean(axis=1)
    return long + rate*(short-long)


def by_seed(x):
    return x.reshape(len(SEEDS), -1).mean(axis=1)


def diagnostics(key, r, k):
    dispute = r.short != r.long
    override = r.preferred != r.long
    trial = r.chosen != r.preferred
    fields = dict(dispute=by_seed(dispute), override=by_seed(override), trial=by_seed(trial),
                  worse_dispute=by_seed(dispute & r.worse), worse_override=by_seed(override & r.worse),
                  trial_dispute=by_seed(trial & dispute),
                  preferred_kl=by_seed(selected(k, r.preferred)), placed_kl=by_seed(placed_cost(r, k)))
    for i, s in enumerate(SEEDS):
        yield dict(**key, player="live", seed=s, **{f: v[i] for f, v in fields.items()})


def phases(order):
    rise = 1 if order == "quiet-first" else 2
    for name, j in (("rise", rise), ("fall", 3-rise)):
        start = j*BLOCK
        yield name + "_first", slice(start, start+LONG)
        yield name + "_last", slice(start+LONG, start+BLOCK)


def scores(key, label, choices, b, k, high, fixed):
    old_key = key["fast"], key["scenario"], key["order"], label
    paid = selected(k, choices)
    parts = {name+"_kl": by_seed(paid[:, sl]) for name, sl in phases(key["order"])}
    for i, row in enumerate(summarize(old_key, choices, b, k, high, fixed)):
        if "seed" in row:
            yield {**{f: row[f] for f in ("fast", "scenario", "order", "player", "seed", "kl",
                                          "misses", "quiet_kl", "changeable_kl", "both", "rise",
                                          "fall", "late1", "late2", "late3")},
                   **{f: v[i] for f, v in parts.items()}}


def paths(key, r):
    for t in range(0, r.chosen.shape[1], 8):
        chunk = np.s_[:, t:t+8]
        yield dict(**key, first=t+1, last=t+8, cap=r.chosen[chunk].mean(),
                   long=r.long[chunk].mean(), short=r.short[chunk].mean(),
                   preferred=r.preferred[chunk].mean(),
                   dispute=(r.long[chunk] != r.short[chunk]).mean(),
                   override=(r.preferred[chunk] != r.long[chunk]).mean())


def evaluate(rules, learned):
    for fast in FAST:
        gates = {kind: rules[fast, kind] for kind in ("history", "fixed")}
        tables = np.repeat(learned[fast], LIVES, axis=0)
        for order in ORDERS:
            for law in ("75", "balanced"):
                b, k, obs, u, perm = panel(fast, gates, order, law)
                high = regimes(len(tables), order)
                for scenario in (("ordered", "shuffled") if law == "75" else ("balanced",)):
                    if scenario == "shuffled":
                        b = np.take_along_axis(b, perm[..., None], axis=1)
                        k = np.take_along_axis(k, perm[..., None], axis=1)
                        obs = np.take_along_axis(obs, perm[..., None, None], axis=1)
                        high = np.take_along_axis(high, perm, axis=1)
                    key = dict(fast=fast, scenario=scenario, order=order)
                    for label, choices, r in runs(tables, gates, obs, u):
                        if label == "live":
                            for row in diagnostics(key, r, k):
                                yield "doubts", row
                            for row in paths(key, r):
                                yield "paths", row
                        for row in scores(key, label, choices, b, k, high, gates["fixed"][:, 6]):
                            yield "scores", row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=ROOT)
    parser.add_argument("--tables", type=Path, default=ROOT / "confidence-tables.csv")
    args = parser.parse_args()
    with (args.folder / "confidence-scores.csv").open("w") as scores_file, \
         (args.folder / "confidence-doubts.csv").open("w") as doubts, \
         (args.folder / "confidence-paths.csv").open("w") as curves:
        files = dict(scores=scores_file, doubts=doubts, paths=curves)
        writers = {}
        for name, row in evaluate(load_rules(), load_tables(args.tables)):
            if name not in writers:
                writers[name] = csv.DictWriter(files[name], fieldnames=list(row), lineterminator="\n")
                writers[name].writeheader()
            writers[name].writerow({k: f"{v:.11g}" if isinstance(v, (float, np.floating)) else v
                                    for k, v in row.items()})


if __name__ == "__main__":
    main()
