"""Decision credit for the frozen lifetime hands. See lifetime-credit-protocol.md."""

import argparse
import csv
from pathlib import Path

import numpy as np

from evaluate_lifetime import (BLOCK, FIXED, LIVES, ORDERS, ROOT, history_player,
                               outcomes, regimes, summarize, trial_player)
from train_discount import FAST
from train_lifetime import SEEDS, environments, load_rules
from train_norm import TICKS

SPAN = 48
WEIGHTED = ("whole", "split", "shared")
PLAYERS = (*WEIGHTED, "recent48", "tail_mean", "history", *FIXED)
BITS = np.array([1, 2, 4], dtype=np.int16)
# One record per possible draw. The selector reads only the selected record.
TOTAL, TAIL, LENGTH, PAIR, JOINT, SOLO = range(6)


def records(trace, shape):
    """Compress the scorer's three paths into possible single-hand observations.

    Each record holds total and post-split misses, post-split ticks, a pair
    mask, and two sums of 12*miss-1. An observed path can visit at most one
    two-cap class and one singleton. A mask of 7 is a placeholder if no pair.
    """
    n = np.prod(shape)
    result = np.zeros((n, 3, 6), dtype=np.int16)
    result[..., PAIR] = 7
    live = np.full((n, 3), 7, dtype=np.int16)
    for answers, _, _, reports in trace:
        p = answers[:, :3, 0]
        # Reject different answers before charging this tick. Intersecting
        # with the old mask makes every rejection permanent within this job.
        for i, bit in enumerate(BITS):
            live &= np.where(p == p[:, i:i+1], 7, 7-bit).astype(np.int16)
        miss = reports[:, :3, 0].astype(np.int16)
        split = live != 7
        alone = live == BITS
        pair = split & ~alone
        result[..., TOTAL] += miss
        result[..., TAIL] += split * miss
        result[..., LENGTH] += split
        result[..., PAIR] = np.where(pair, live, result[..., PAIR])
        result[..., JOINT] += pair * (TICKS*miss-1)
        result[..., SOLO] += alone * (TICKS*miss-1)
    return result.reshape(*shape, 3, 6)


def score(kind, p, cap, seen):
    """Return one score per cap from the draw and its observable record.

    Omit any common score. The baseline is one miss per twelve decisions.
    p may be a single lottery or a broadcastable batch of lotteries.
    """
    picked = cap[..., None] == np.arange(3)
    weight = picked / (p * picked).sum(axis=-1, keepdims=True)
    if kind == "whole":
        return weight * (seen[..., TOTAL, None]-1)
    if kind == "split":
        return weight * (seen[..., TAIL, None]-seen[..., LENGTH, None]/TICKS)
    if kind != "shared":
        raise ValueError(kind)
    pair = (seen[..., PAIR, None] & BITS) != 0
    shared = pair / (p * pair).sum(axis=-1, keepdims=True)
    return (shared * seen[..., JOINT, None] + weight * seen[..., SOLO, None])/TICKS


def draw(totals, u):
    """The old tie and exploration coins, with support for every cap from job 1."""
    # Clear roundoff in the rolling differences before breaking exact ties.
    totals = totals.round(9)
    best = totals == totals.min(axis=-1, keepdims=True)
    p = .05 + .85 * best / best.sum(axis=-1, keepdims=True)
    cap = np.argmax(np.where(best, u[:, :3], -1.), axis=1)
    cap = (cap + (u[:, 3] >= .9).astype(int) + (u[:, 3] >= .95)) % 3
    return cap, p


def player(kind, observations, lottery, span=SPAN):
    """Choose before observing, then keep two differences relative to cap 0."""
    n, jobs = observations.shape[:2]
    totals = np.zeros((n, 3))
    buffer = np.zeros((span, n, 2))
    index = np.arange(n)
    choices = np.empty((n, jobs), dtype=np.int16)
    for t in range(jobs):
        cap, p = draw(totals, lottery[:, t])
        choices[:, t] = cap
        s = score(kind, p, cap, observations[index, t, cap])
        slot = buffer[t % span]
        totals[:, 1:] -= slot
        slot[:] = s[:, 1:]-s[:, :1]
        totals[:, 1:] += slot
    return choices


def runs(gates, obs, lottery):
    for kind in WEIGHTED:
        yield kind, player(kind, obs, lottery)
    bills = obs[..., TOTAL]
    yield "recent48", trial_player(bills, lottery, SPAN)
    yield "tail_mean", trial_player(obs[..., TAIL], lottery, SPAN)
    yield "history", history_player(np.repeat(gates["history"], LIVES, axis=0), bills)
    for c, label in enumerate(FIXED):
        yield label, np.full(bills.shape[:2], c, dtype=np.int16)


def probe(obs, losses, lottery):
    """Diagnostic only. Start afresh at each known boundary with uniform draws."""
    # Axes are life, spell, job, cap and (for obs) field.
    x = obs.reshape(len(obs), 3, BLOCK, 3, -1)[:, :, :SPAN]
    u = lottery.reshape(len(obs), 3, BLOCK, 4)[:, :, :SPAN]
    cap = u[..., :3].argmax(axis=-1)
    seen = np.take_along_axis(x, cap[..., None, None], axis=3)[..., 0, :]
    actual = x[..., TOTAL].mean(axis=2)
    future = losses[..., :3].reshape(len(obs), 3, BLOCK, 3)[:, :, SPAN:].mean(axis=2)
    for kind in WEIGHTED:
        estimate = score(kind, np.full(3, 1/3), cap, seen).mean(axis=2)
        err = estimate-actual
        mse = ((err - np.roll(err, 1, axis=-1))**2).mean()
        best = estimate <= estimate.min(axis=-1, keepdims=True) + 1e-10
        paid = (best * future).sum(axis=-1) / best.sum(axis=-1)
        yield kind, mse, future.mean()-paid.mean()


def sample(fast, gates, order, law, i, seed):
    high = regimes(LIVES, order)
    stream = 300 + 10*ORDERS.index(order) + int(law == "balanced")
    rng = np.random.default_rng([seed, stream])
    data = environments(rng, high, law)
    trace = []
    b, k = outcomes(fast, gates["history"][i], gates["fixed"][i], data, trace=trace)
    obs = records(trace, high.shape)
    assert np.array_equal(obs[..., TOTAL], b[..., :3])
    assert np.all(obs[..., LENGTH] == obs[..., :1, LENGTH])
    lottery = rng.random((*high.shape, 4))
    shuffle = rng.permuted(np.broadcast_to(np.arange(high.shape[1]), high.shape), axis=1)
    return b, k, obs, lottery, shuffle


def evaluate(rules):
    for fast in FAST:
        gates = {kind: rules[fast, kind] for kind in ("history", "fixed")}
        for order in ORDERS:
            for law in ("75", "balanced"):
                samples = [sample(fast, gates, order, law, i, s) for i, s in enumerate(SEEDS)]
                b, k, obs, u, perm = map(np.concatenate, zip(*samples))
                del samples
                high = regimes(len(SEEDS)*LIVES, order)
                scenarios = ("ordered", "shuffled") if law == "75" else ("balanced",)
                for scenario in scenarios:
                    if scenario == "shuffled":
                        b = np.take_along_axis(b, perm[..., None], axis=1)
                        k = np.take_along_axis(k, perm[..., None], axis=1)
                        obs = np.take_along_axis(obs, perm[..., None, None], axis=1)
                        high = np.take_along_axis(high, perm, axis=1)
                    for i, seed in enumerate(SEEDS):
                        part = slice(i*LIVES, (i+1)*LIVES)
                        length = obs[part, :, 0, LENGTH]
                        on = high[part]
                        for label, mse, saving in probe(obs[part], k[part], u[part]):
                            yield "probe", dict(fast=fast, scenario=scenario, order=order,
                                player=label, seed=seed, split_jobs=(length > 0).mean(),
                                quiet_split=(length[~on] > 0).mean(),
                                changeable_split=(length[on] > 0).mean(),
                                counted_ticks=length.mean()/TICKS, mse=mse, saving=saving)
                    for label, choices in runs(gates, obs, u):
                        key = fast, scenario, order, label
                        for row in summarize(key, choices, b, k, high, gates["fixed"][:, 6]):
                            if "seed" in row:
                                yield "scores", row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=ROOT)
    args = parser.parse_args()
    with (args.folder / "lifetime-credit-scores.csv").open("w") as s, \
         (args.folder / "lifetime-credit-probe.csv").open("w") as p:
        writers = {}
        for table, row in evaluate(load_rules()):
            if table not in writers:
                writers[table] = csv.writer(s if table == "scores" else p, lineterminator="\n")
                writers[table].writerow(row.keys())
            writers[table].writerow(f"{v:.11g}" if isinstance(v, (float, np.floating)) else v
                                    for v in row.values())


if __name__ == "__main__":
    main()
