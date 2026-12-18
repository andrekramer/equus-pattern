"""Summarise broad agreement, private requests and timing controls across held-out duets."""
import argparse
import csv
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import audit_reciprocal as duet
import explore as learn
import evaluate_explore as test
import repeat_explore as repeat
from verify_explore import masks


def trajectory(row):
    a, b = tuple(map(int, row['alice'])), tuple(map(int, row['bob']))
    assert len(a) == len(b) == 4 and set(a+b) <= set(range(4))
    rules = a, a, b, b
    end = tuple(map(int, row['end']))
    _, cycle, correct = duet.continuation(rules, end)
    moving = len(cycle) >= 3 and all(len(set(p)) >= 2 for p in zip(*cycle))
    # Enumerate all starting pairs, independently check the table-equality shortcut.
    won = sum(x == y for x, y in (duet.play(rules, pair) for pair in duet.STATES))
    assert won == sum(x == y for x, y in zip(a, b))**2
    assert (won == 16) == (a == b)
    ask = masks(row)
    changes = np.array([int(row[k]) for k in ('a_changed', 'b_changed')])
    assert ask.shape == (2, learn.B)
    assert np.all((changes >= 0) & (changes <= ask.sum(axis=1)))
    return dict(request=ask.mean(), changed=changes.mean()/learn.B,
                firstask=ask[:, :32].mean(), lastask=ask[:, -32:].mean(),
                covered=int(row['covered']), practice=int(row['correct'])/learn.B,
                late=int(row['last'])/32, panel=won/16, full=won == 16,
                responsive=won == 16 and len(set(a)) > 1, exact=all(correct),
                still=len(cycle) == 1, success=moving and all(correct), strong=moving and won == 16)


def expected(follow):
    fits = repeat.FITS if follow else learn.FITS
    controls = ('never', 'eighth') if follow else tuple(test.RATES)
    by_fit = ('equal', 'equal_shuffle') if follow else (
        'initial', 'live', 'live_shuffle', 'live_other', 'equal', 'equal_shuffle', 'equal_other')
    return {m: fits if m in by_fit else (0,) for m in controls+by_fit}


def load(follow):
    seeds = repeat.SEEDS if follow else test.SEEDS
    groups = expected(follow)
    rows = defaultdict(dict)
    with (repeat.CSV if follow else test.CSV).open(newline='') as f:
        for r in csv.DictReader(f):
            key = r['method'], int(r['fit'])
            seed = int(r['seed'])
            assert seed not in rows[key]
            rows[key][seed] = r
    assert set(rows) == {(m, k) for m, fits in groups.items() for k in fits}
    results = {}
    for m, fits in groups.items():
        all_runs = []
        for k in fits:
            assert sorted(rows[m, k]) == list(seeds)
            run = []
            for s in seeds:
                row = rows[m, k][s]
                if m.endswith('_shuffle'):
                    base = masks(rows[m.split('_')[0], k][s])
                    assert np.array_equal(masks(row), test.shuffle(s, base))
                    assert np.array_equal(masks(row).sum(1), base.sum(1))
                elif m.endswith('_other'):
                    assert np.array_equal(masks(row), masks(rows[m.split('_')[0], k][s ^ 1]))
                elif k == 0:
                    assert np.array_equal(masks(row), test.fixed(s, test.RATES[m]))
                run.append(trajectory(row))
            # Swap partners only within the same two fixed exploration rules.
            tables = np.array([[list(r['alice']), list(r['bob'])] for r in rows[m, k].values()])
            same = (tables[:, None, 0] == tables[None, :, 1]).mean(axis=2)**2
            for i, record in enumerate(run):
                record['swap'] = (same[i].sum()-same[i, i])/(len(run)-1)
            all_runs.append(run)
        results[m] = {key: np.array([[r[key] for r in fit] for fit in all_runs], float)
                      for key in run[0]}
    return results


def contrast(a, b, adjacent=False):
    """Seeds are the resampling units, or two-seed blocks for a transplanted schedule."""
    d = 100*(a.mean(axis=0)-b.mean(axis=0))
    if adjacent:
        d = d.reshape(-1, 2).mean(axis=1)
    idx = np.random.default_rng(812).integers(len(d), size=(10000, len(d)))
    bounds = np.quantile(d[idx].mean(axis=1), [.025, .975])
    return d.mean(), *bounds


def report(follow):
    g = load(follow)
    print('Repeat' if follow else 'Initial experiment', 'percentages')
    print('method'.ljust(16), *[f'{k:>10}' for k in g['equal']])
    for name, m in g.items():
        print(name.ljust(16), *(f'{100*v.mean():10.3f}' for v in m.values()))
    for key in (('equal',) if follow else ('live', 'equal')):
        print(key, 'fit, request %, all 16, matched shuffle, gap in pp')
        a, b = g[key], g[key+'_shuffle']
        for i, k in enumerate(expected(follow)[key]):
            x, y = a['full'][i], b['full'][i]
            print(k, round(100*a['request'][i].mean(), 3), int(x.sum()), int(y.sum()),
                  round(100*(x-y).mean(), 3))
        for alt in ('never', 'eighth', key+'_shuffle', key+'_other'):
            if alt in g:
                print(key, 'minus', alt,
                      np.round(contrast(a['full'], g[alt]['full'], alt.endswith('_other')), 3))


def decisions(job):
    seed, weights = job
    notes, forecasts, ask, _, _ = learn.duet(seed, weights)
    wrong = forecasts[:, :, :-1] != notes[::-1, :, 1:-1]
    counts = np.stack([((ask[:, :, 1:] == action) & (wrong == miss)).sum(axis=2)
                       for miss in (False, True) for action in (False, True)], axis=-1)
    return counts.reshape(*wrong.shape[:2], 2, 2)


def habits(follow, workers):
    fits = repeat.load() if follow else learn.load()
    policies = np.stack([r['weights'] for r in fits if r['objective'] == 'equal'], axis=1)
    seeds = repeat.SEEDS if follow else test.SEEDS
    with Pool(workers) as pool:
        counts = sum(pool.imap(decisions, ((seed, policies) for seed in seeds)))
    totals = counts.sum(axis=(0, 1))
    print('Equal-note requests after correct / after miss, %:',
          np.round(100*totals[:, 1]/totals.sum(axis=1), 3))
    print('Negative weight on miss:', (policies[:, :, 3] < 0).sum(), 'of', policies.shape[1]*2)


def across_fits():
    """Descriptive resampling of the 16 searches conditional on the two seed panels."""
    results = [load(False), load(True)]
    draws = np.random.default_rng(73).integers(16, size=(10000, 16))
    for control in ('eighth', 'equal_shuffle'):
        differences = np.concatenate([100*(g['equal']['full']-g[control]['full']).mean(axis=1)
                                      for g in results])
        print('Across fits vs', control, 'wins', int((differences > 0).sum()), 'of', len(differences),
              'mean pp', differences.mean(),
              '95% interval', np.quantile(differences[draws].mean(axis=1), [.025, .975]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--habits', action='store_true', help='replay to measure requests after errors')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    for follow in (False, True):
        report(follow)
        if args.habits:
            habits(follow, args.workers)
    across_fits()
