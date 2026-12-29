"""Audit memory length, forecast errors and the cost of acting on each history."""
import argparse
from pathlib import Path

import numpy as np

import audit_readiness as ar
import memory_span as ms


def aligned(values, boundary, offsets):
    """Collect offsets relative to each replay's hidden change or matched date."""
    return values[boundary + np.asarray(offsets)[:, None], np.arange(len(boundary))]


def short(result):
    return result.lengths >= ms.LENGTHS.index(48)


def behaviour(result, boundary, end):
    use = short(result)
    before = aligned(use, boundary, range(-32, 0)).mean(axis=0)
    early = aligned(use, boundary, range(32, 64)).mean(axis=0)
    late = aligned(use, end, range(-32, 0)).mean(axis=0)
    # Require all three majorities in the same listener. Ties do not qualify.
    reversal = (before < .5) & (early > .5) & (late < .5)
    return np.stack((before, early, late, reversal))


def prefix(results, world):
    """Until evidence differs, identical histories must make identical choices."""
    t = np.arange(len(world.order))[:, None]
    for i in (0, 1):
        for left, right, boundary in [(i, i+2, world.first), (i+2, i+4, world.second)]:
            a, b = (results[ms.CASES[j]] for j in (left, right))
            mask = t <= boundary  # includes choice just before first differing bill
            np.testing.assert_array_equal(a.lengths[mask], b.lengths[mask])
            np.testing.assert_array_equal(a.allow[mask], b.allow[mask])


def describe(delta):
    """Average fits first. The spread is across paired randomisations."""
    per_replay = delta.mean(axis=-1)
    lo, hi = np.percentile(per_replay, [10, 90])
    return f'{per_replay.mean():+.4f} (10th to 90th {lo:+.4f}, {hi:+.4f})'


def omit_first(data, world, case, result):
    """Post hoc one-choice comparison. Keep the actual past, omit the first spell
    only from the all-history action means, and never feed the result back.
    """
    since = ar.Memory(world.action.shape[1:], None)
    future = world.lasting(case)
    used = flipped = saved = 0
    for t, indices in enumerate(world.order):
        reset = world.first == t
        since.count[:, reset] = 0
        since.total[:, reset] = 0
        act = result.allow[t]
        alternative = since.choose(world.action[t])
        lag = t - world.second
        mask = ((lag >= 32) & (lag < 64))[:, None] & (result.lengths[t] == 0)
        used += mask.sum()
        flipped += (mask & (act != alternative)).sum()
        hold, ordinary = np.moveaxis(data[indices, :, :, future[t]], 2, 0)
        delta = (alternative.astype(int) - act) * (ordinary[..., 2] - hold[..., 2])
        saved += delta[mask].sum()
        since.observe(act, np.where(act, ordinary[..., 0], hold[..., 0]))
    total = 32 * world.action.shape[1] * world.action.shape[2]
    return 100*used/total, 100*flipped/total, 100*saved/(total*ms.rd.TEST)


def report(results, world, data):
    prefix(results, world)
    end = np.full_like(world.second, len(world.order))
    for label, boundary, stop, cases in [
            ('First', world.first, world.second, ('LLL', 'LHH', 'HHH', 'HLL')),
            ('Return', world.second, end, ('LHH', 'LHL', 'HLL', 'HLH'))]:
        print(label, 'short % before, 33–64, late, and % long-short-long')
        measures = {c: behaviour(results[c], boundary, stop) for c in cases}
        for c, x in measures.items():
            print(c, (100*x.mean(axis=(1, 2))).round(2))
        for control, changed in zip(cases[::2], cases[1::2]):
            a, b = measures[control], measures[changed]
            print(changed, 'early minus matched control (points)', describe(100*(b[1]-a[1])))
            print(changed, 'early minus late (points)', describe(100*(b[1]-b[2])))
            print(changed, 'early minus late by fit', (100*(b[1]-b[2]).mean(axis=0)).round(2))

    print('First change, last 32 of second spell, % all, 144, 48, 16')
    for case in ('LHH', 'HLL'):
        late = aligned(results[case].lengths, world.second, range(-32, 0))
        print(case, (100*np.bincount(late.ravel(), minlength=4)/late.size).round(3))
    print('Exploratory omission of first spell, all %, flipped %, saving per 100')
    for case in ('LHH', 'LHL', 'HLL', 'HLH'):
        print(case, np.round(omit_first(data, world, case, results[case]), 4))

    policies = tuple(results['LLL'].costs)
    costs = np.stack([[v.costs[name] for name in policies] for v in results.values()])
    print('Test errors per 100 beats', *policies)
    for c, x in zip(ms.CASES, costs):
        print(c, x.mean(axis=(1, 2)).round(4))
    pooled = costs.mean(axis=0)
    print('Equal mean', pooled.mean(axis=(1, 2)).round(4))
    for i, name in enumerate(policies[1:], 1):
        delta = pooled[i] - pooled[0]
        print('Adaptive saving vs', name, describe(delta), 'by fit', delta.mean(axis=0).round(4))
    mse = np.stack([r.mse for r in results.values()])
    print('RMSE on the same chosen practice actions, per 100 beats', *policies[:-1])
    print('Equal mean squared loss, then root', np.sqrt(mse.mean(axis=(0, 2, 3))).round(5))
    for c, x in zip(ms.CASES, mse):
        print(c, np.sqrt(x.mean(axis=(1, 2))).round(5))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ms.ARCHIVE)
    banks = ar.load(parser.parse_args().input, ranges=ms.RANGES)
    for schedule, data in banks.items():
        print(schedule, len(data), 'fresh histories,', ms.REPLAYS, 'replays')
        draws = ms.draws(schedule)
        report(ms.compare(data, draws), draws, data)
