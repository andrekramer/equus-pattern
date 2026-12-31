"""Replay frozen hands in persistent, shuffled and job-mix-controlled worlds."""

import argparse
import csv
from functools import lru_cache
from pathlib import Path

import numpy as np

from four_way import ROOT, play
from learn_norm import cost
from train_discount import FAST, family
from train_lifetime import CAPS, SEEDS, environments, load_rules, pick, update
from train_norm import TARGETS, TICKS, tables

LIVES, BLOCK, WINDOW = 64, 128, 32
ORDERS = ("quiet-first", "changeable-first")
TRIALS = {"recent48": 48, "recent144": 144, "all": None}
ADAPTIVE = ("history", *TRIALS)
FIXED = ("cap0", "cap1", "cap2", "trained")


@lru_cache(None)
def costs():
    return np.array([[cost(p, q) for q in TARGETS] for p in tables()[2]])


def regimes(lives, order, block=BLOCK):
    high = (np.arange(3*block)//block == 1) ^ (order == "changeable-first")
    return np.broadcast_to(high, (lives, 3*block))


def outcomes(fast, history, fixed, data, *, trace=None):
    """Counterfactuals for the scorer only. Every job starts with empty records."""
    shape = data[0].shape
    gate = np.array([[*history[:6], c] for c in CAPS] + [list(fixed)], dtype=np.int16)
    pool = np.broadcast_to(gate, (data[0].size, *gate.shape))
    examples = (data[0].reshape(-1, 1), *(x.reshape(-1, TICKS, 1) for x in data[1:]))
    name = family(fast, "common")
    bills = play(name, pool, examples, history=trace).reshape(*shape, 4).astype(np.int16)
    losses = play(name, pool, examples, charges=costs()).reshape(*shape, 4)
    return bills, losses


def panel(fast, rules, order, law):
    """Stack independent lives by seed. Pair both hand designs on the same tapes."""
    high = regimes(LIVES, order)
    bills, losses, lottery, shuffle = [], [], [], []
    stream = 100 + 10*ORDERS.index(order) + int(law == "balanced")
    for i, seed in enumerate(SEEDS):
        rng = np.random.default_rng([seed, stream])
        data = environments(rng, high, law)
        b, k = outcomes(fast, rules[fast, "history"][i], rules[fast, "fixed"][i], data)
        bills.append(b)
        losses.append(k)
        lottery.append(rng.random((*high.shape, 4)))
        shuffle.append(rng.permuted(np.broadcast_to(np.arange(high.shape[1]), high.shape), axis=1))
    return tuple(np.concatenate(x) for x in (bills, losses, lottery, shuffle))


def history_player(rules, bills, trace=None):
    """Consult the past before job t, then update from its chosen bill."""
    n, jobs, _ = bills.shape
    score = np.zeros(n, dtype=np.int16)
    decisions = np.empty((n, jobs), dtype=np.int16)
    index = np.arange(n)
    for t in range(jobs):
        cap = pick(rules, score)
        decisions[:, t] = cap
        if trace is not None:
            trace.append(score.copy())
        score = update(score, bills[index, t, cap])
    return decisions


def trial_player(bills, lottery, span):
    """An empty arm gets priority. The next job cannot affect today's choice."""
    n, jobs, _ = bills.shape
    count = np.zeros((n, 3), dtype=np.int32)
    total = np.zeros_like(count)
    index = np.arange(n)
    decisions = np.empty((n, jobs), dtype=np.int16)
    observed = np.empty((n, jobs), dtype=np.int16)
    for t in range(jobs):
        if span and t > span:
            old = t-span-1
            previous = decisions[:, old]
            count[index, previous] -= 1
            total[index, previous] -= observed[:, old]
        mean = np.where(count == 0, -1., total / np.maximum(count, 1))
        best = mean == mean.min(axis=1, keepdims=True)
        u = lottery[:, t]
        cap = np.argmax(np.where(best, u[:, :3], -1.), axis=1)
        explore = (u[:, 3] >= .9) & (count.min(axis=1) > 0)
        cap = (cap + explore * (1 + (u[:, 3] >= .95))) % 3
        bill = bills[index, t, cap]
        decisions[:, t], observed[:, t] = cap, bill
        count[index, cap] += 1
        total[index, cap] += bill
    return decisions


def runs(rules, bills, lottery):
    policy = np.repeat(rules["history"], LIVES, axis=0)
    yield "history", history_player(policy, bills)
    for label, span in TRIALS.items():
        yield label, trial_player(bills, lottery, span)
    for c, label in enumerate(FIXED):
        yield label, np.full(bills.shape[:2], c, dtype=np.int16)


def random_placement(choices, losses):
    """Mean cost of uniformly permuting one life's realised choices over its jobs.

    The scorer integrates the permutations exactly. This is a retrospective
    comparison, not an alternative online policy with its own updating history.
    """
    return sum((choices == c).mean(axis=1) * losses[:, :, c].mean(axis=1)
               for c in range(losses.shape[2]))


def summarize(key, choices, bills, losses, high, fixed_caps):
    """Only scoring has access to KL, alternative actions and hidden regimes."""
    fast, scenario, order, player = key
    selected = choices[..., None]
    paid = np.take_along_axis(losses, selected, axis=2)[..., 0]
    misses = np.take_along_axis(bills, selected, axis=2)[..., 0]
    caps = (choices if player != "trained" else
            np.broadcast_to(np.repeat(fixed_caps, LIVES)[:, None], choices.shape))
    ends = caps.reshape(-1, 3, BLOCK)[:, :, -WINDOW:].mean(axis=-1)
    shifts = np.diff(ends, axis=1)
    up = 0 if order == "quiet-first" else 1
    both = (shifts[:, up] < 0) & (shifts[:, 1-up] > 0)
    changed = np.any(caps[:, 1:] != caps[:, :-1], axis=1)

    def by_seed(x):
        return x.reshape(len(SEEDS), -1).mean(axis=1)

    fields = dict(kl=by_seed(paid), misses=by_seed(misses),
                  random_placement=by_seed(random_placement(choices, losses)),
                  quiet_kl=by_seed(paid[~high]), changeable_kl=by_seed(paid[high]),
                  quiet_cap=by_seed(caps[~high]), changeable_cap=by_seed(caps[high]),
                  switched=by_seed(changed), both=by_seed(both),
                  rise=by_seed(shifts[:, up]), fall=by_seed(shifts[:, 1-up]))
    for i in range(3):
        start = BLOCK*i
        fields[f"early{i+1}"] = by_seed(caps[:, start:start+WINDOW])
        fields[f"late{i+1}"] = by_seed(ends[:, i])
    prefix = dict(fast=fast, scenario=scenario, order=order, player=player)
    for i, s in enumerate(SEEDS):
        yield dict(**prefix, seed=s, **{k: v[i] for k, v in fields.items()})
    if player in ADAPTIVE:
        for t in range(0, 3*BLOCK, 8):
            part = np.s_[:, t:t+8]
            yield dict(**prefix, first=t+1, last=t+8, cap=caps[part].mean(),
                       kl=paid[part].mean(), misses=misses[part].mean(),
                       zero=(caps[part] == 0).mean(), two=(caps[part] == 2).mean())


def evaluate(rules):
    for fast in FAST:
        gates = {kind: rules[fast, kind] for kind in ("history", "fixed")}
        for order in ORDERS:
            for law in ("75", "balanced"):
                b, k, u, perm = panel(fast, rules, order, law)
                on = regimes(len(SEEDS)*LIVES, order)
                scenarios = ("ordered", "shuffled") if law == "75" else ("balanced",)
                for scenario in scenarios:
                    if scenario == "shuffled":
                        # Permute whole jobs, never the 12 decisions inside a job.
                        b = np.take_along_axis(b, perm[..., None], axis=1)
                        k = np.take_along_axis(k, perm[..., None], axis=1)
                        on = np.take_along_axis(on, perm, axis=1)
                    for label, choices in runs(gates, b, u):
                        key = fast, scenario, order, label
                        yield from summarize(key, choices, b, k, on, gates["fixed"][:, 6])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=ROOT)
    parser.add_argument("--rules", type=Path, default=ROOT / "lifetime-rules.csv")
    args = parser.parse_args()
    scores = args.folder / "lifetime-scores.csv"
    paths = args.folder / "lifetime-paths.csv"
    with scores.open("w") as s, paths.open("w") as p:
        writers = {}
        for row in evaluate(load_rules(args.rules)):
            f = s if "seed" in row else p
            if f not in writers:
                writers[f] = csv.writer(f, lineterminator="\n")
                writers[f].writerow(row.keys())
            writers[f].writerow(f"{v:.11g}" if isinstance(v, (float, np.floating)) else v
                                for v in row.values())


if __name__ == "__main__":
    main()
