"""Audit the paired records and report false-alarm timing and error contrasts."""
import argparse
import csv
from pathlib import Path

import numpy as np

import false_alarm as fa
import retention as rt
import switch as sw


def source(schedule):
    name = 'false-alarm' if schedule == 'main' else 'false-alarm-repeat'
    return Path(__file__).with_name(name + '.csv')


def load(schedule, path=None):
    """Each arm has shape (seed, fit, lag, measurement)."""
    seeds = fa.seeds(schedule)
    data = {arm: np.empty((len(seeds), len(rt.FITS), fa.HORIZON, 4), dtype=int)
            for arm in fa.ARMS}
    with (path or source(schedule)).open(newline='') as file:
        reader = csv.reader(file)
        assert tuple(next(reader)) == fa.FIELDS
        for i, seed in enumerate(seeds):
            for arm in fa.ARMS:
                for j, fit in enumerate(rt.FITS):
                    for lag in range(fa.HORIZON):
                        row = next(reader)
                        assert row[:5] == [str(seed), str(fit), *arm, str(lag)]
                        data[arm][i, j, lag] = list(map(int, row[5:]))
        assert next(reader, None) is None
    for panel in data.values():
        a, b, promoted, idle = np.moveaxis(panel, -1, 0)
        # Exactly half of the held-out decisions differ between orders.
        assert np.all((panel[..., :2] >= 0) & (panel[..., :2] <= sw.BEAT_COUNT))
        assert np.all(abs(a - b) <= sw.BEAT_COUNT // 2)
        assert np.all(abs(a + b - sw.BEAT_COUNT) <= sw.BEAT_COUNT // 2)
        assert np.all((promoted == 0) | (promoted == 1))
        assert np.all((idle >= 0) & (idle <= rt.CHILDREN))
        assert np.all(promoted[..., 1:] <= idle[..., :-1])
    for method in ('learned', 'hold'):
        np.testing.assert_array_equal(data[method, 'lasting'][:, :, 0],
                                      data[method, 'brief'][:, :, 0])
    assert not data['hold', 'brief'][:, :, 0, 2].any()
    return data


def distinguish(data, method):
    """Both copies must favour the actual continuation over its alternative."""
    a, b = data[method, 'lasting'], data[method, 'brief']
    return (a[..., 0] > a[..., 1]) & (b[..., 1] > b[..., 0])


def first_three(hit):
    """Start of first run of three, or the horizon if none was observed."""
    streak = hit[..., :-2] & hit[..., 1:-1] & hit[..., 2:]
    return np.where(streak.any(axis=-1), streak.argmax(axis=-1), hit.shape[-1])


def timing(hit):
    starts = first_three(hit)
    halfway = np.sort(starts, axis=None)[(starts.size - 1)//2]
    missed = (starts == hit.shape[-1]).sum()
    label = 'unreached' if halfway == hit.shape[-1] else str(halfway)
    return f'half by lag {label}, {missed}/{starts.size} without streak'


def interval(values):
    """Keep the four fits together and resample whole paired seeds."""
    per_seed = values.mean(axis=1)
    assert per_seed.ndim == 1
    draws = np.random.default_rng(1123).choice(per_seed, (20000, len(per_seed)))
    low, high = np.quantile(draws.mean(axis=1), [.025, .975])
    return f'{per_seed.mean():+.3f} [{low:+.3f}, {high:+.3f}]'


def correct(data):
    return {arm: panel[..., 0 if arm[1] == 'lasting' else 1] for arm, panel in data.items()}


def report(data):
    scores = correct(data)
    factor = 100 / sw.BEAT_COUNT
    lasting, brief = [scores['learned', f] - scores['hold', f] for f in ('lasting', 'brief')]
    main = (lasting + brief) / 2
    print('Errors avoided by learned vs hold, equal futures, by fit', rt.FITS)
    print(main.sum(axis=-1).mean(axis=0))
    for name, delta in [('equal', main), ('lasting', lasting), ('brief', brief),
                        ('steady minus brief accuracy', scores['learned', 'steady']
                         - scores['learned', 'brief'])]:
        print(name, 'errors saved', interval(delta.sum(axis=-1)))
        for period, block in [('all', delta), ('0', delta[..., :1]), ('1-23', delta[..., 1:])]:
            print(' ', period, 'percentage points', interval(factor * block.mean(axis=-1)))
    for arm, counts in scores.items():
        promoted, idle = data[arm][..., 2], data[arm][..., 3]
        print(*arm, timing(10*counts >= 9*sw.BEAT_COUNT))
        print(' accuracy % (all, 0, 1-23)', factor*counts.mean(), factor*counts[..., 0].mean(),
              factor*counts[..., 1:].mean(), 'mean errors', (sw.BEAT_COUNT-counts).sum(-1).mean())
        print(' promotions (0, 1, all)', promoted[..., 0].sum(), promoted[..., 1].sum(),
              promoted.sum(), 'of', promoted.size, 'mean active', rt.TEAMS-idle.mean(),
              'mean idle', idle.mean())
    # Exploratory cross-check. Were the same populations below threshold on steady B?
    failures = [first_three(10*scores['learned', f] >= 9*sw.BEAT_COUNT) == fa.HORIZON
                for f in ('brief', 'steady')]
    print('No 90% streak in either brief or steady B', (failures[0] & failures[1]).sum())
    for method in ('learned', 'hold'):
        hit = distinguish(data, method)
        print(method, 'both prefer correct order', timing(hit))
        print(' pairs at each lag', hit.sum(axis=(0, 1)))
        print(' pairs starting a streak at lag 1', (first_three(hit) == 1).sum())
        print(' % at lag 1', interval(100*hit[..., 1]))
    print('lag', *['/'.join(k) for k in scores])
    for i in range(fa.HORIZON):
        print(i, *(f'{factor*counts[..., i].mean():.3f}' for counts in scores.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schedule', choices=fa.SCHEDULES, default='main')
    parser.add_argument('--input', type=Path, help='audit a new CSV instead of the archive')
    args = parser.parse_args()
    report(load(args.schedule, args.input))
