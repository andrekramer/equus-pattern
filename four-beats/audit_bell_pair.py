"""Score saved axes independently of the Born-rule search and optionally reproduce all runs."""
import argparse
import csv
from math import cos, pi, sqrt
from pathlib import Path

import numpy as np

import bell_pair as game


CSV = Path(__file__).with_name('bell-runs.csv')
LIMIT = (2 + sqrt(2)) / 4
TOL = 1e-4  # 0.01 percentage points


def correlators(angles, state):
    a0, a1, b0, b1 = angles
    if state == 'bell':
        return [cos(a-b) for a in (a0, a1) for b in (b0, b1)]
    if state == 'dephased':
        return [cos(a)*cos(b) for a in (a0, a1) for b in (b0, b1)]
    raise ValueError(state)


def probability(angles, state):
    p, q, r, s = correlators(angles, state)
    return .5 + (p + q + r - s) / 8


def relative(angles):
    """For display only: remove a common rotation and orient A1 positively."""
    degrees = np.rad2deg(angles)
    d = (degrees - degrees[..., :1] + 180) % 360 - 180
    return np.where(d[..., 1:2] < 0, -d, d)


def load(path=CSV):
    groups = {key: [] for key in game.ARMS}
    with path.open(newline='') as src:
        for row in csv.DictReader(src):
            groups[row['state'], int(row['shots']), row['method']].append(row)
    for rows in groups.values():
        rows.sort(key=lambda r: int(r['seed']))
        assert [int(r['seed']) for r in rows] == list(game.SEEDS)
    return groups


def replay(groups, retrain=False):
    end = f'win{game.ex.GENERATIONS}'
    curves = {}
    for key, rows in groups.items():
        state, shots, method = key
        ceiling = LIMIT if state == 'bell' else .75
        angles = np.array([[float(r[k]) for k in game.LABELS] for r in rows])
        assert np.all(np.abs(angles) <= pi)
        rates = np.array([probability(p, state) for p in angles])
        saved = np.array([[float(r[f'win{g}']) for g in game.CHECKPOINTS] for r in rows])
        np.testing.assert_allclose(rates, saved[:, -1], atol=2e-15, rtol=0)
        assert np.all((saved >= 0) & (saved <= ceiling + 2e-15))
        feedback = np.array([float(r['last_feedback']) for r in rows])
        if shots:
            np.testing.assert_array_equal(feedback * shots, np.round(feedback * shots))
        else:
            np.testing.assert_allclose(feedback, rates, atol=2e-15, rtol=0)
        if method != 'inertial':
            np.testing.assert_array_equal(saved[:, 0], curves[state, shots, 'inertial'][:, 0])
        curves[key] = saved
        if retrain:
            for r in rows:
                fresh = game.evaluate(int(r['seed']), *key)
                if {k: str(v) for k, v in fresh.items()} != r:
                    raise ValueError(f"Replay mismatch: {key}, seed {r['seed']}, stored {r[end]}")
        print(f'{state:8} {shots or "exact":>7} {method:8} '
              f'mean {100*rates.mean():.8f}% median {100*np.median(rates):.8f}% '
              f'near {sum(ceiling-rates <= TOL):3} above 75% {sum(rates > .75+2e-15):3} '
              f'feedback above cap {sum(feedback > ceiling+2e-15):3}')
        if state == 'bell' and method == 'inertial':
            # Hold the learned settings fixed in the source's own basis.
            mixed = np.array([probability(p, 'dephased') for p in angles])
            np.testing.assert_allclose(mixed, game.win_cells(angles, 'dephased').mean(axis=1),
                                       atol=2e-15, rtol=0)
            assert np.all(mixed <= .75 + 2e-15)
            print('  dephase without retraining, mean %:', round(100*mixed.mean(), 8))
            folded = relative(angles)
            errors = np.abs(folded - [0, 90, 45, -45]).max(axis=1)
            print('  first seed:', np.round(folded[0], 6), 'rate', rates[0])
            print('  median relative axes:', np.round(np.median(folded, axis=0), 6))
            print('  median / 95th percentile of largest axis error:',
                  np.round(np.quantile(errors, [.5, .95]), 6))
            print('  mean CHSH:', round(8*rates.mean()-4, 9),
                  'max win gap:', float((ceiling-rates).max()))
            print('  means by generation:', np.round(100 * saved.mean(axis=0), 8))
    # Paired resampling across independent training seeds, in percentage points.
    rng = np.random.default_rng(998)
    n = len(game.SEEDS)
    ids = rng.integers(n, size=(10000, n))
    print('Inertial minus plain at the final generation (pp, paired 95% interval)')
    for shots in game.SHOTS:
        d = 100 * (curves['bell', shots, 'inertial'][:, -1] - curves['bell', shots, 'plain'][:, -1])
        print(shots or 'exact', d.mean(), np.quantile(d[ids].mean(axis=1), [.025, .975]))
    if retrain:
        print('Reproduced', sum(map(len, groups.values())), 'searches.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--retrain', action='store_true', help='repeat every search from its seed')
    args = parser.parse_args()
    replay(load(), args.retrain)
