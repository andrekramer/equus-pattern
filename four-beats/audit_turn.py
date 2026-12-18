"""Check and summarise the paired runs. With --retrain verify every trajectory."""
import argparse
import csv
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import turn
from audit_bell_pair import LIMIT


CSV = Path(__file__).with_name('turn-runs.csv')
FIELDS = ('win', 'fit', 'error', 'lag', 'frozen', 'first', 'outward', 'back', 'after_turn')
WEIGHTS = np.array([1, 1, 1, -1])


def load(path=CSV):
    groups = {key: [] for key in turn.CONDITIONS}
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            key = int(row['shots']), row['floor'], float(row['speed']), row['method']
            assert int(row['seed']) == turn.SEEDS[len(groups[key])]
            groups[key].append(tuple(float(row[k]) for k in FIELDS))
    for key, records in groups.items():
        assert len(records) == len(turn.SEEDS)
        groups[key] = np.array(records, dtype=[(k, float) for k in FIELDS])
    for (shots, scale, speed, method), data in groups.items():
        assert np.all((data['error'] >= 0) & (data['error'] <= 180))
        assert np.all(np.abs(data['lag']) <= data['error']+1e-12)
        assert np.all(data['fit'] >= data['win']-1e-15)
        for name in set(FIELDS)-{'error', 'lag'}:
            assert np.all((data[name] >= 1-LIMIT-1e-15) & (data[name] <= LIMIT+1e-15))
        np.testing.assert_allclose(data['win'], (data['outward']+data['back'])/2, rtol=0, atol=1e-15)
        if not speed:
            np.testing.assert_allclose(data['first'], data['frozen'], rtol=0, atol=1e-15)
        if method != 'sign':
            still = groups[shots, scale, 0, method]
            # The two paths start with the same team. Its win rate can change by
            # at most (2 sqrt(2)/8) times the size of the first rotation in radians.
            assert np.all(abs(data['first']-still['first']) <= (LIMIT-.5)*np.deg2rad(speed))
    return groups


def check_seed(seed):
    """Recompute all measures from explicit pairwise correlations."""
    result = []
    starts = {}
    for shots, floor, speed, method in turn.CONDITIONS:
        phi = turn.path(seed, speed)
        axes = turn.train(seed, shots, floor, method, phi)
        start = starts.setdefault((shots, floor, method), axes[0])
        np.testing.assert_array_equal(axes[0], start)
        delta = axes[:, [2, 3, 2, 3]] - axes[:, [0, 0, 1, 1]]
        def scores(d):
            return .5 + np.cos(d - phi[:, None]) @ WEIGHTS / 8
        win = scores(delta)
        # Check the original settings against direct Born probabilities too.
        adjusted = axes.copy()
        adjusted[:, 2:] -= phi[:, None]
        born = turn.bell.win_cells(adjusted, 'bell').mean(axis=1)
        np.testing.assert_allclose(win, born, rtol=0, atol=2e-15)
        real, imag = np.cos(delta) @ WEIGHTS, np.sin(delta) @ WEIGHTS
        phase = np.arctan2(imag, real)
        fit = .5 + np.hypot(real, imag)/8
        offset = (np.rad2deg(phi-phase)+180) % 360 - 180
        leg = turn.LEG
        motion = np.sign(phi[0]) * np.repeat([1, -1], leg)
        result.append([win.mean(), fit.mean(), abs(offset).mean(), (motion*offset).mean(),
                       scores(delta[0]).mean(), win[0], win[:leg].mean(), win[leg:].mean(),
                       win[leg:leg+10].mean()])
    return result


def verify(groups, workers):
    with Pool(workers) as pool:
        for i, fresh in enumerate(pool.imap(check_seed, turn.SEEDS)):
            recorded = [list(data[i]) for data in groups.values()]
            np.testing.assert_allclose(fresh, recorded, atol=1e-11, rtol=0)
            if (i+1) % 32 == 0:
                print('Verified', i+1, 'seeds', flush=True)
    print('Reproduced', len(turn.SEEDS)*len(groups), 'trajectories')


def report(g):
    ids = np.random.default_rng(500).integers(len(turn.SEEDS), size=(10000, len(turn.SEEDS)))

    def interval(v):
        lo, hi = np.quantile(v[ids].mean(axis=1), [.025, .975])
        return f'{v.mean():+.6f} [{lo:+.6f}, {hi:+.6f}]'

    print('Means per team, measured before current feedback')
    print('shots     floor    speed   method    win%     error°    lag°      fit%   frozen%')
    for (shots, scale, speed, method), data in g.items():
        print(f'{shots or "exact":>6}  {scale:>8}  {speed:5.2f} {method:>9} '
              f'{100*data["win"].mean():9.5f} {data["error"].mean():8.3f} '
              f'{data["lag"].mean():8.3f} {100*data["fit"].mean():9.5f} '
              f'{100*data["frozen"].mean():9.5f}')
    print('Paired mean differences with 95% intervals in percentage points or degrees')
    for shots in turn.bell.SHOTS:
        print('Shots:', shots or 'exact')
        for speed in turn.SPEEDS:
            a, b = (g[shots, 'middle', speed, m] for m in ('inertial', 'plain'))
            print(f'{speed:4}° inertial minus plain', interval(100*(a['win']-b['win'])),
                  'angle error', interval(a['error']-b['error']))
        a, b, c = (g[shots, 'middle', 1, m] for m in ('inertial', 'plain', 'sign'))
        still = [g[shots, 'middle', 0, m]['win'] for m in ('inertial', 'plain')]
        print('1° relative to stationary advantage', interval(100*(a['win']-b['win']-still[0]+still[1])))
        print('1° inertial minus sign', interval(100*(a['win']-c['win'])))
        print('1° seeds with inertial ahead of plain', int(sum(a['win'] > b['win'])))
        for k in ('outward', 'after_turn', 'back'):
            print(k, *(round(100*x[k].mean(), 6) for x in (a, b)), interval(100*(a[k]-b[k])))
    print('1° inertial minus plain, matched step sizes (small, middle, large)')
    for shots in turn.bell.SHOTS:
        for floor in turn.FLOORS:
            a, b = [g[shots, floor, 1, m]['win'] for m in ('inertial', 'plain')]
            print(shots or 'exact', floor, interval(100*(a-b)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--retrain', action='store_true')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    groups = load()
    report(groups)
    if args.retrain:
        verify(groups, args.workers)
